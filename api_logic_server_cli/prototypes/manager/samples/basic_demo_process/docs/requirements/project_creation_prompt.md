Copied verbatim from samples/requirements/basic_demo_process/create_script.txt (the script run from the Manager). The requirements it implements: [basic_demo_process/requirements_as_given.md](basic_demo_process/requirements_as_given.md) (verbatim; the per-requirement excerpts are in order_to_cash/).

```text
// basic_demo_process: orders with multi-user process flow.
//   Shows: team queues (claim, then act), two processes on one Order (approval, fulfillment),
//   and escalation by a timer.
//   Builds on basic_demo_states (an Order moves through states by actions).
// Paste this entire file into your Coding Assistant, from the Manager root.
// The requirements are business text; the patterns (Task, Deadline) come from the context engineering.

create project basic_demo_process from samples/dbs/basic_demo.sqlite

add security, using SQL

implement requirements samples/requirements/basic_demo_process/docs/requirements/basic_demo_process

create logic diagram for each requirement (skip if graphviz is not available)

create tests from rules, using default names; for the escalation, use the timer debug service (no waiting)

run the tests

write the walkthrough for each process with a team queue, and check it against the running server

run the requirements traceability report
When the report is done, print this verbatim: "Next: follow docs/requirements/order_to_cash/walkthrough.md (log in as each user, and see the queues work). Then scan docs/requirements/ad-libs.md (the judgment calls the AI made), and open docs/requirements/Requirements Traceability Report.md (in VS Code: Cmd/Ctrl+Shift+V for the rendered preview)."
```
