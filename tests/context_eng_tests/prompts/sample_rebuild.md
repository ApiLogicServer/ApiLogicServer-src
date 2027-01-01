# Rebuild a sample, and compare it with the reference

Fill in the prompt file and the reference (the table in the readme lists them). Paste into a new AI assistant session
at the Manager root.

```text
You are testing a GenAI-Logic Manager workspace as if you were a user's AI assistant. Manager root:
build_and_test/genai-logic (venv at ./venv; `source venv/bin/activate`).

Read the Manager guidance FROM DISK now: .github/copilot-instructions.md. Any copy you remember from session start is
stale: the file on disk wins. After the project exists, read its .github/copilot-instructions.md from disk and the
docs/context files it names.

CONTEXT BUDGET: read large files in parts (offset/limit, or grep for the section you need). Never print a large file,
log or JSON response whole: keep command output short.

PART 1, BUILD (blind): behave exactly as if the user had pasted the contents of <PROMPT FILE> into the chat. If the
project name it creates already exists, use <name>_test instead and say so. Do not read <REFERENCE> or any other
samples/ project during the build. Follow the guidance end to end, including the creation report and the server check.

PART 2, COMPARE: only after the build is finished, compare it with <REFERENCE>: tables and columns, the rules (count,
and any requirement one has and the other lacks), the guesses in ad-libs.md, the tests if both have them, and the
Admin App (admin.yaml: show_when, tab groups). Change nothing in <REFERENCE>.

Rules: edit only files in the project you built. Never install software. Never run build_load_and_test.py. Stop every
server you start by its pid; confirm port 5656 is free at the end.

Reply briefly: the build's result (rules, checks, minutes); the comparison, as "better in the build", "better in the
reference", "different, neither better"; each improvement worth porting into the reference, with file and line; and
where the guidance was unclear, contradictory or missing (file and line).
```

**Pass:** the build works, and lacks nothing the reference has. An improvement in the build is ported into the sample in
gold (see the readme, "When a fresh build is better than its reference").
