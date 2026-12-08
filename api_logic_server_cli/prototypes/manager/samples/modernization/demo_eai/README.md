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

**Code size** (code lines: no blank lines, comments or docstrings; from `../projects/demo_eai_modernized/docs/requirements/Modernization Report.md`):

| | Legacy | Modernized |
|---|---|---|
| Application code | 442 | 255 (rule files 52, API 56, integration 124, security 22, models 1) |
| Tests | 193 (5 scenarios) | 499 (36 scenarios, one per change path of each rule) |

About 40% less application code, but the two sides do not do the same amount.  The legacy `app/api.py` is a minimal
CRUD layer: equality filters, limit and offset, a fixed sort.  The modernized API is generated, so it costs no lines,
and does more: filter operators, sorting, pagination with counts, related rows (`include=`), optimistic locking,
OpenAPI (Swagger), JSON:API, and MCP discovery.  Matching that by hand would add several hundred lines to the legacy
side.  So the comparison understates the difference: less code, for a more capable system.  Integration code (Kafka,
the B2B mapper) is about the same size on both sides: it is customization either way.

Unlike `../erp`, the whole extraction is here, not only the scripts: the legacy system is included, so nothing needs
protecting.

See the [Modernization Overview](https://apilogicserver.github.io/Docs/Modernization-Overview/) for the method.
