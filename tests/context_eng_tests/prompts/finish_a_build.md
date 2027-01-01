# Finish a build that stopped

When a build agent stops partway (it ran out of context), finish that build instead of starting over. Fill in the
project name and the prompt it came from.

```text
Finish a half-done GenAI-Logic build. Manager root: build_and_test/genai-logic (venv at ./venv). Project: <name>/
(created from <prompt file>, From Requirements route). A previous assistant stopped before finishing.

Read FROM DISK (the file on disk wins): the Manager's .github/copilot-instructions.md, "From Requirements" STEPs 4-6;
and <name>/.github/copilot-instructions.md, "implement reqs" STEPs 1-8 and "Build Steps: the Shared Vocabulary".
Read large files in parts (offset/limit) and find sections with grep: never read the project guidance whole.

Without redoing what is done (check each item on disk first): check the logic against the prompt and fix only real
gaps; schema and seed as the guidance says; the implement-reqs closing checks, ad-libs.md, README TL;DR; Manager STEP 5
(project_creation_prompt.md, the creation report's Build section filled in place with the chart path highlighted, the
CE/Context Files Read list); STEP 6 (start the server, try each requirement once through the API, stop it by pid).

Edit only files in <name>/. Do not read other samples/ projects. Never install software.

Reply briefly: what was done vs what you did; rules; API checks; the report's step sections; whether the chart
classes match the step texts; guidance that was unclear, contradictory or missing (file and line).
```
