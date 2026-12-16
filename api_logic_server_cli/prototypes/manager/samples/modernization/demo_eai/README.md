# demo_eai: hello world, modernization

A small legacy system, recovered and rebuilt as rules in two commands.  Unlike `../erp`, this one runs: the legacy
system is included, in `../projects/demo_eai_legacy` (orders with a credit check, shipping messages to Kafka, B2B
order intake and row-level security, in procedural Python).

## What you type, and what it produces

**`sequence.txt` is what you type:** two commands, each in a fresh AI session in the Manager.

| Line | Produces |
|---|---|
| `extract requirements from ... demo_eai_legacy ... process order_entry` | `demo_eai_modernized_modernization/order_entry/`: the recovered requirements (each cited to the legacy source), message formats, schema additions, sample data, and a generated `create_script.txt` |
| `run demo_eai_modernized_modernization/order_entry/create_script.txt` | The project `../projects/demo_eai_modernized`: rules, tests, logic diagrams, the Requirements Traceability Report, and the ad-libs report of decisions for review |

You never write `create_script.txt`; it is here so you can see what the rebuild does.

Both commands write to the Manager root, never into `samples/`.  The folders here are the results of our run, for
reading.  To build without extracting, copy our extraction to the Manager root, then type only the second command:

```
cp -r samples/modernization/demo_eai/demo_eai_modernized_modernization .
```

## Compare

`../projects/demo_eai_legacy/requirements_from_antigravity.md` and `requirements_from_claude.md` are the requirements
two AIs recovered from the same code without GenAI-Logic's guidance.  Compare them with
`demo_eai_modernized_modernization/order_entry/requirements.md`.

## Results

| | Extract (step 1) | Build (step 2) |
|---|---|---|
| AI time | 3 min | 9 min |
| Produced | 13 requirements, 10 findings, 5 decisions for the build | 11 rules, 6 requirements implemented and tested, 36 of 36 scenarios passing, live Kafka |

The decisions were answered with the recommended defaults; `../projects/demo_eai_modernized/docs/requirements/order_entry/ad-libs.md`
lists them, with 4 items marked for review.  Two change legacy behavior on purpose: a ship date that changes again no
longer re-publishes the order, and the positive-quantity check now applies to every path, not only B2B orders.

**Code size** (code lines: no blank lines, comments or docstrings; from `../projects/demo_eai_modernized/docs/requirements/Modernization Report.md`; the business logic row is counted by file):

| | Legacy | Modernized |
|---|---|---|
| **Business logic** | 96 (`app/logic.py`) | 28 (the rule files for credit, pricing, totals and the shipping message) |
| Logic and other application code | 269 | 254 (rule files 52, API 56, integration 124, security 22) |
| Data model | 173 (models, schema) | 2: the models are generated |
| Tests | 193 (5 scenarios) | 499 (36 scenarios, one per change path of each rule) |

**The business logic is about a third the size, and the legacy got that small by taking a shortcut.** On every
change, `app/logic.py` recomputes each total from scratch: `amount_total = SELECT SUM(amount) FROM item ...` and
`balance = SELECT SUM(amount_total) FROM order ...`, then expires the cached values its raw SQL went around. That
keeps it short, but each change re-reads all of a customer's orders and all of an order's items, which slows down as
the data grows. The rules adjust by the difference instead: the old and new amount, an item moved to another order,
an order shipped or deleted, touching only the changed row and its parents. Written by hand, that would make the
legacy much longer than 96 lines.

**The rest is about the same size, but not the same amount of work.** The legacy `app/api.py` is a minimal CRUD
layer: equality filters, limit and offset, a fixed sort. The modernized API is generated, so it costs no lines, and
does more: filter operators, sorting, pagination with counts, related rows (`include=`), optimistic locking, OpenAPI
(Swagger), JSON:API, and MCP discovery. Integration code (Kafka, the B2B mapper) is customization on both sides.

Unlike `../erp`, the whole extraction is here, not only the scripts: the legacy system is included, so nothing needs
protecting.

See the [Modernization Overview](https://apilogicserver.github.io/Docs/Modernization-Overview/) for the method.
