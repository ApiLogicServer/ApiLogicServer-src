# The three sample prompts

Paste the text below into a new AI assistant session at the Manager root (`build_and_test/genai-logic`).

```text
You are testing a GenAI-Logic Manager workspace as if you were a user's AI assistant. Work from the Manager root:
build_and_test/genai-logic (venv at ./venv; activate it with `source venv/bin/activate`).

Read the Manager guidance FROM DISK now: .github/copilot-instructions.md. Any copy of guidance you remember from
session start is stale: the file on disk wins. After each project is created, read that project's
.github/copilot-instructions.md from disk, and the docs/context files it tells you to.

CONTEXT BUDGET: read large files in parts (offset/limit, or grep for the section you need); the project guidance is
several thousand lines. Never print a large file, log or JSON response whole: keep command output short.

Run these three prompts, ONE AFTER ANOTHER (they all use port 5656). For each, behave exactly as if the user had
pasted the prompt file's contents into the chat, and follow the Manager guidance (the From Requirements route) end to
end, including STEP 5 (project_creation_prompt.md; the creation report's Build section filled in place, with the chart
path highlighted; the CE/Context Files Read list with full paths and versions) and STEP 6 (start the server yourself,
check through the API, stop it):
1. samples/prompts/basic_demo_existing_db.prompt
2. samples/prompts/basic_demo_new_db.prompt
3. samples/prompts/basic_demo_rfi.prompt  (it asks for an interview on one clause. No person is available: choose
   the answer you would recommend for each question, and record in the transcript and the creation report that the
   answers are your recommendations, not a person's.)

Rules:
- Do not read other samples/ projects (reference implementations): stay blind.
- Edit only files inside the project you are building. Never install software. Never run build_load_and_test.py.
- Stop any server you start (by its pid), and confirm port 5656 is free before the next prompt.
- If a step fails, do the minimum to continue and record it as a deviation.

When all three are done, reply with a short report, per project: route taken and database created from; minutes
taken (`date` at start and end); rules written and API checks passed/failed; what the creation report's "Add the
derived columns", "Load sample data" and "Smoke-test the rules" sections say, and whether the chart's class lines match
the step texts; deviations; and where the guidance was unclear, contradictory or missing (file and line). Be factual:
do not claim a check passed unless you ran it.
```

**Pass:** each project built from the right database (`basic_demo.sqlite` for existing_db, `starter.sqlite` for the
other two), every requirement built and smoke-tested, every report section filled in, chart and text agree.
