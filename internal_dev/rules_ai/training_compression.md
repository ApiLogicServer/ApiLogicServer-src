# Rules training: compress it, without poorer results

*Notes, 2026-12-08. Status: deferred (the harness costs more than we want to spend now). Revisit when a cheaper way to
run builds appears, or when the size starts to show up as cost or errors.*

## The problem

The rules training was developed on a much older ChatGPT, and has a lot of repetition to get it to behave. It can
probably shrink a lot, perhaps dramatically, but we cannot risk poorer results.

## Size today (Dec 2026)

| File | Lines | Size |
|---|---:|---:|
| `prototypes/base/.github/copilot-instructions.md` (project CE) | 3,806 | 259 KB |
| `prototypes/base/docs/training/logic_bank_api.md` | 2,155 | 136 KB |
| `prototypes/base/docs/training/implement_requirements.md` | 1,412 | 70 KB |
| `prototypes/base/docs/training/testing.md` | 1,217 | 54 KB |
| `prototypes/base/docs/training/logic_bank_patterns.md` | 788 | 35 KB |
| `prototypes/base/docs/training/allocate.md` | 629 | 31 KB |

A build reads most of this: roughly 120K tokens or more before writing a line.

## Where the risk is

**The content, not the repetition.** The project CE and `logic_bank_api.md` hold 38 "REAL CASE" narratives. Most encode a
failure we actually saw: the tokenizer gotcha, a null guard with `or`, early versus late events, the streak, absence of
an event. The lesson must stay; the story can move.

**What can mostly go:**

- the emphasis older models needed (CRITICAL, ⛔, restating a rule three times);
- the same rule repeated across files (the CE, `logic_bank_api.md`, `implement_requirements.md`);
- leftovers from the ChatGPT era that now contradict the rest, for example "Do not create custom functions" beside the
  `calling=` guidance, and "Do not generate import statements".

## How to do it safely

1. **Build the harness first.** About 8 builds whose outcomes we know, each with automatic checks: greps for the
   expected rule shapes, and the tests passing. Cover the known pitfalls:
   - the CLVS reason and flag (`demo_customs_clvs`);
   - a streak, and absence of an event (`students_courses`, `students_courses_sweep`);
   - single-table subtypes (`demo_emp_types`);
   - Allocate (`allocate_dept_account_demo`);
   - `insert_parent` (`basic_demo_sales_by_month`);
   - a transition constraint;
   - a Kafka publish with `when_condition` (`basic_demo_eai`);
   - `basic_demo`.

   Most exist as samples with reference results.
2. **Measure a baseline on the current files.** Two or three runs each: results vary from run to run (three runs of
   the same prompt have each missed a different clause).
3. **Compress one file at a time,** starting with `logic_bank_api.md`. Per topic, keep the rule, one correct example
   and the one anti-pattern. Move the real-case narratives to an appendix that is not loaded by default. Remove the
   duplicates across files.
4. **Adopt a change only if the harness shows no regression;** otherwise revert that section.

## Cost

One harness pass is roughly 8 builds x 2 or 3 runs: a few hundred dollars and some hours of runtime. That is the
reason for deferring.

Once built, the harness would also be the regression check for every later CE change, which we do not have today:
now a CE fix is verified only by the next real build that happens to hit it.

## Suggested order, when this is picked up

Harness and baseline first; decide on compression after seeing the baseline's variance. If the current files already
score inconsistently, that is worth knowing before anything is cut.

## Related: model size is not the issue now

Declarative rules read one hop: a formula or constraint reads its row and its direct parent, and a sum or count reads
its direct children. The engine chains the levels. So a requirement's build only needs its own classes plus one hop,
and the extraction already slices the schema per process (an ERP's 582 tables became 24 in its project). Schema size
has not caused a wrong rule so far; the failures came from guidance gaps. If cost or errors start growing with schema
size, the fix is a one-hop slice of `models.py` per requirement.
