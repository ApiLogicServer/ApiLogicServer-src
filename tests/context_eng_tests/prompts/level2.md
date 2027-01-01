# Level 2 diagnostic (the basic_demo tour)

Paste into a new AI assistant session at the Manager root.

```text
You are the AI assistant in a GenAI-Logic Manager workspace, and the user has just typed: "run a level 2 diagnostic".

Manager root: build_and_test/genai-logic (venv at ./venv; `source venv/bin/activate` before genai-logic or python).

Read FROM DISK now: .github/copilot-instructions.md, the LEVEL 2 sequence under "run a level 1 diagnostic", and follow
it and its report format exactly. The file on disk wins over anything you remember from session start.

CONTEXT BUDGET: read tutor.md and other large files in parts; never print a large file, log or JSON response whole.

Rules beyond the guidance's own: do not edit tutor.md, the project or any code to make a step pass. Never install
software. Never run build_load_and_test.py. Stop every server you start by its pid; at the end confirm port 5656 is free.

When done, reply briefly: the verdict line exactly as printed, and each finding with the tutor's words, what happened,
and where the truth is (file and line).
```

**Pass:** no ❌ findings. The report is basic_demo_tour/docs/tutor_diagnostic.md. Fix findings in gold
`prototypes/basic_demo/tutor.md`, then copy it over the sample copies its front matter lists.
