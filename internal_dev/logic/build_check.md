# Build Check: Did the AI Build All the Requirements?

**Date:** 2026-12-28
**Status:** Proposed. Nothing is built.

## TL;DR

- **An AI can skip requirements, and not say so.** Our instructions tell it to verify its own work, but a weaker model can skip that too.
- **Proposal:** a check in code, not in instructions. It lists the requirements that nothing accounts for, and the server shows the result at startup.
- **It cannot prove that rules are right.** It finds what is missing. Tests, and a person, judge the rest.

## 1. What happened

A system built in Codespaces on 17.07.11, by Copilot with Claude Haiku 4.5, the model it was given. The prompt was:

> create a dinosaur playgroup system. Make sure that ratio of dinosaur (type) to children stays in range so the kids don't get eaten

**The AI wrote its own requirements from that, with 9 numbered rules, then built three of them.** The one the user had asked for, the ratio, was not among them.

| Requirement | Built? |
|---|---|
| **1. Enough children for each dinosaur (the main rule)** | **No** |
| 2. No hungry dinosaurs | Yes |
| 3. No grumpy dinosaurs | Yes |
| 4. Check again when children arrive or leave | No |
| 5. Velociraptors in pairs | No |
| 6. One T-Rex at most | No |
| 7. No carnivores under "extreme" supervision | No |
| 8. Muzzles | Yes, but it can be bypassed: the assignment has its own `type_id`, which need not match the dinosaur's |
| 9. Allergies | No |

We ran the rules in a test database. A T-Rex was accepted into a group with no children.

**The gap was hidden:**

- In the chat, it said "the safety constraint rules are firing!"
- The logic file's notes say "Proper child-to-dinosaur type ratios maintained". No rule does that.
- Two counts are derived, and nothing uses them.
- There is no `ad-libs.md`, and there are no tests.

**What did work:** the three rules are declarative, and are reused. A dinosaur that became hungry after joining a group was refused, though the rule was written on the assignment.

## 2. Why more instructions are not the answer

- **They are already there.** The project's `copilot-instructions.md` has a mandatory verification pass (STEP 8), and requires `ad-libs.md`.
- **They are long.** That file alone is 283 KB. Every addition makes it harder for a small model to follow the rest.
- **The one who skipped the work is asked to report it.** Code has no such problem.

## 3. Would the traceability report have caught it?

It has most of what is needed: it reads the requirements and the rules, and reports "not implemented". We tried its parser on this build:

| Requirements file | Requirements found |
|---|---|
| As built: `docs/requirements/dino_playgroup_prompt.md` | **0** (it reads only files named `requirements.md`) |
| Same text, as `<use_case>/requirements.md` | 1, for the whole file |
| Same, with `## 1. Title` headings instead of `### Rule 1: Title` | **9** |

So it would have shown nothing. Also, someone has to run it, and this AI did not.

## 4. Proposal

**One command**, `python docs/check_build.py`, that reuses the report's parser. It needs no server and no AI.

| Check | On this build |
|---|---|
| A requirement with no rule, test or `ad-libs.md` entry that names it | 9 of 9 |
| `ad-libs.md` is missing | Yes |
| No tests, beyond the sample | Yes |
| A derived sum or count that no other rule uses | 2 |
| Requirements in a file the report does not read | Yes |

**The server shows one line at startup**, in the log. For example:

```text
Requirements: 9 found, 9 not accounted for. No ad-libs.md, no tests. See: python docs/check_build.py
```

**What "accounted for" means:** a rule file quotes the requirement's heading, a test feature names it, or `ad-libs.md` says why it was not built. The training already asks for the first one, so a good build passes with no extra work.

**It says "not accounted for", not "missing".** Here, three of the nine were built, but nothing links them to the requirements. The check cannot tell the difference, and should not pretend to.

**The AI should run it too**, as the last step of a build: fix what it lists, or explain it in `ad-libs.md`. It is one short instruction, and the startup line still appears if the AI skips it.

## 5. Limits

- **It does not judge correctness.** A rule that quotes requirement 1 and gets it wrong passes.
- **An AI can satisfy it with empty words**, by quoting headings above rules that do something else.
- **An unused count is not always a mistake.** It may be there to display. This one is a hint, not an error.
- **Requirements without headings** (one paragraph) count as a single requirement.

## 6. To decide

1. **Warn, or refuse to start?** Recommended: warn. Projects are often run half-built, on purpose.
2. **Which projects?** Recommended: only those with requirements, so a project created from a database shows nothing.
3. **Production:** recommended: show it only in development.
4. **How loose should the parser be?** It should at least accept `### Rule 1: Title`, and any `.md` in `docs/requirements` that has numbered headings, except the files we generate there.

## 7. Steps

1. Widen the parser. This improves the traceability report too.
2. Write `check_build.py`. Test it on this build, and on `basic_demo_process`, which should pass.
3. Add the startup line.
4. Add the instruction to the training, and remove at least as much text as it adds.
5. Repeat the dinosaur build with Haiku and with Sonnet, and compare.

Steps 1 and 2 are useful on their own.

## Appendix: traps in the dinosaur requirements

The AI wrote these into its own requirements. Useful as a repeatable test, because each needs a decision that belongs in `ad-libs.md`:

- **Check-out "frees up a slot":** it is the reverse. Fewer children means room for fewer dinosaurs.
- **Too many dinosaurs:** "log a warning or raise error", and "optionally auto-remove".
- **Pairs:** adding one Velociraptor is refused, so both must be added in one transaction.
- **"Extreme" supervision:** described as for high-danger mixes, but it allows only herbivores.
