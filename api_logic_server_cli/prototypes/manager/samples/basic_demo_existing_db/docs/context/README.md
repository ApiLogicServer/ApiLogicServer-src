# Context Engineering Files

These files are context for your AI assistant: what it reads, so that it builds this project the GenAI-Logic way
(rules, not procedural code; the project's conventions; how to test and report). This is **context engineering**: the AI
reads them when it works on the project. **Nothing is trained on them**, and no model is changed.

How they are used: `.github/copilot-instructions.md` (loaded by `CLAUDE.md`, `GEMINI.md` and Copilot) is the entry
point. It tells the assistant which of these files to read for each task, eg "implement reqs" reads
`implement_requirements.md`, "create tests" reads `testing.md`.

The main files:

| File | For |
|---|---|
| `implement_requirements.md` | building from requirements ("implement reqs"): assessment, schema, ad-libs report |
| `logic_bank_api.md` | the rule types and how to write them |
| `logic_bank_patterns.md`, `logic_patterns.md` | patterns: events, request objects, states, tasks, ledgers, ... |
| `tasks_and_timers.md` | processes: work queues, deadlines, walkthroughs |
| `testing.md` | creating and running tests, and the traceability report |
| `queries_dashboards.md` | queries and dashboards |
| `allocate.md`, `eai_subscribe.md`, `probabilistic_logic.md`, `security.md` | allocation, messaging, AI rules, security |

They are ordinary files in your project: read them, change them, add your own (an organization can add its own for every
new project: see `customize_and_extend.md`). Projects created before Dec 2026 have them in `docs/training/`.
