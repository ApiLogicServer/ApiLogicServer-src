---
title: Tuning requirements without reading code - design proposal
status: proposal, not implemented; for comments
created: 2026-12-21
---

# Tuning requirements without reading code: design proposal

A business user (BU) can build a system in the agent window: write requirements, let the AI build, look at the
**behavior** (Admin App, tests, traceability report), and tune the requirements. They never open the project explorer.

The developer stays in the picture: the rules are there, a few readable lines traced to the requirements, whenever
the enterprise wants to review them. The BU does not need to read them; IT can.

**Why this matters: governance on demand.** This balance is our differentiator, and the usual "code vs. models" frame
has no slot for it:

- In **AI code generators**, the code exists but nobody can review it: too much, too procedural.
- In **low-code and process platforms**, the model can be reviewed, but only inside the vendor's tool.
- **With us**, the BU never needs to look, and IT can look whenever it wants: the rules are a few readable lines,
  already traced to the requirements.

That is the untapped upside: governance available on demand, with no rework. In short: **BUs work on behavior; the
rules are there when IT wants to look.**

The rest of this proposal is what makes that safe: when the BU does not read code, something else must confirm the code
still matches the requirements.

**The risk this addresses:** iteration. Each round of tuning has to update the rules **and** the tests. If one round
leaves a stale rule behind, the BU cannot see it, because they do not read code. The behavior is then quietly wrong.

**The approach in one line:** the **requirements list is the BU's project explorer**. They see it ("show me the
reqs"), change it by number ("on #4, I meant blue, not green"), and after every change a **mechanical check** confirms
that the rules and tests match the requirements, with nothing left over.

&nbsp;

## 1. The conversation

```text
BU:  show me the reqs

AI:  #1  Customer balance is the sum of unshipped order totals.            ✅ implemented, 2 tests pass
     #2  Balance may not exceed the credit limit.                          ✅ implemented, 2 tests pass
     #3  Item amount is quantity times unit price.                         ✅ implemented, 1 test passes
     #4  Orders over $1,000 are flagged green for review.                  ✅ implemented, 1 test passes
           assumption a: "over" means strictly greater than $1,000
     #5  Email the sales rep when an order ships.                          ⚠ implemented, not tested

BU:  on #4, I meant blue, not green. And over means $1,000 or more.

AI:  #4 was: Orders over $1,000 are flagged green for review.
     #4 now: Orders of $1,000 or more are flagged blue for review.
     Changed: 1 rule, 1 test (plus a new test at exactly $1,000).
     Check: every requirement has rules and tests; no rule or test is left from the old #4.
     All 7 tests pass.
```

What the BU sees is requirements, status, assumptions and results. No file names, no code.

&nbsp;

## 2. What it needs

### 2.1 Stable IDs

"#4" must mean the same requirement next week.

- IDs are **never reused or renumbered**. Deleting #3 does not make #4 into #3.
- A new requirement takes the next free number.
- A split requirement keeps its number for one part and gets suffixes for the rest (#4, #4a), so earlier references
  still land.

The traceability report already reads requirement IDs (`R3`, `IID-04`) from the comment lines above a rule. This
proposal makes those IDs the user's handle, not just a report convention.

### 2.2 One living requirements list

Today the requirements are spread out:

- `docs/requirements/project_creation_prompt.md`: the verbatim original. **Frozen provenance; it stays as it is.**
- `docs/requirements/<use_case>/requirements.md`: per-use-case excerpts.

Tuning needs **one current list** the AI reads and edits, plus a **history** of changes:

```text
#4  2026-12-21  was: Orders over $1,000 are flagged green for review.
                now: Orders of $1,000 or more are flagged blue for review.
                by:  the BU, in conversation ("on #4, I meant blue, not green ...")
```

The history is the audit trail: what the BU asked for, when, and what it replaced.

### 2.3 "Show me the reqs" shows status and assumptions

For each requirement:

- the text;
- **status**: implemented, tested, passing (or what is missing);
- the **assumptions** the AI made for it (from ad-libs.md), so the BU can tune those too: "on #4, assumption a is
  wrong."

Assumptions are where the AI guessed; showing them next to the requirement is what makes the guesses reviewable by
someone who does not read code.

### 2.4 The mechanical check (the core of this proposal)

Every rule and every test is tagged with its requirement ID. After every change, the AI runs a check and reports its
result:

1. **Every requirement has its rules and its tests** (or says why not: e.g. "display only, no rule").
2. **No rule or test cites a requirement that has changed without the rule being re-derived, or that no longer
   exists.** That is what a stale rule is.
3. **All the tests pass**, not just the new ones: earlier requirements are the regression check.

**What exists today:** the traceability report (2.38) flags a requirement whose text changed while the logic that
implements it did not. That catches "the BU changed #4 and the AI forgot to update its rules".

**What is new:**

- **Left-over rules and tests:** a rule or test that cites a deleted requirement, or an old version of a changed one.
  This catches "the AI added the new rule for #4 but left the old one in place", which the current check does not.
- **Per-statement granularity:** the current check works per requirements file; the BU works per numbered statement.
- **Run after every change, not only when the report runs.** The BU never runs the report; the check is part of the
  AI's answer to every change.

&nbsp;

## 3. The rules for the AI

These go in the project CE, as the procedure for any change to a requirement.

1. **Change the requirement first**, in the living list, with a history entry. Then the rules, then the tests.
2. **Answer in requirement terms**: was / now, what changed (counts of rules and tests, not file names), the check
   result, the test result.
3. **A conflict is a question, not a decision.** If the change contradicts another requirement ("this conflicts with
   #2"), ask the BU which wins. Never resolve it by quietly changing the other requirement's behavior. (Same rule as
   the Manager CE's partial interview, Method 4 STEP 1b, and for the same reason: a real case where a fix to one clause
   silently broke an explicit one.)
4. **A bug fix is not a requirement change.** When the BU says "it's wrong" and the requirement is right, fix the
   implementation and say so: "#4 was implemented wrong (it compared to $100); fixed; the requirement is unchanged."
   When the requirement itself is ambiguous or wrong, ask.
5. **Never report success without the check.** "Done" means the check passed and all the tests pass.

&nbsp;

## 4. Seeing behavior

The BU tunes from behavior, so behavior has to be visible without code:

| To see | Where |
|---|---|
| The data, and what the rules did to it | The Admin App |
| What each requirement does, as examples | The tests, in Gherkin (Given / When / Then) |
| Requirement, rule, test and result, together | The traceability report |
| Why something was rejected | The constraint's message, in business terms |

"Show me the tests for #4" should give the Gherkin scenarios, not the step code.

&nbsp;

## 5. Where it breaks today

- **Install and setup.** VS Code, Python, a venv, `pip install`, and for some features Docker: each step loses a BU,
  and a failure in any of them is a developer's problem (a wrong Python version, a venv not activated, a port in
  use). A browser-based Codespace, with everything preinstalled, is the realistic setting. A local install stays a
  developer's path, or the BU's IT buddy sets it up once (section 6).
- **Permission prompts.** Approving a shell command the BU cannot read is a moment where they judge code after all.
  An agent mode that runs the project's own commands without asking helps.
- **Technical failures** (the server will not start, a traceback). The AI can usually fix these from the log, the
  rules and the requirements, but the answer must be in business terms, under rule 2 above.
- **What still needs IT:** connectors, production security, deployment. That is the governed handoff, and the BU
  should be told so up front.

Most of these are answered by an IT buddy (next section).

&nbsp;

## 6. IT buddies: aligning BUs and IT

Each BU (or BU team) has a named **IT buddy** to consult: for setup, troubleshooting the AI cannot handle, and
steering the project early. Low-code programs know this as a fusion team; CIOs already budget for it.

**Not a cost, an alignment.** The buddy is not a support tax on BU development. It is how the business and IT build
the same system together, so a BU project that succeeds does not have to be rebuilt to go to production.

**Why it works here: one toolset, one project.** The BU and the buddy work in the **same project, with the same
tools**: the same repository, the same agent, the same rules, tests and reports. Nothing is exported, translated or
handed across a tool boundary. When a BU project grows into a production system, it moves without a rewrite: IT
already knows it, because IT helped steer it.

**Why it is affordable here:** there is little to review. A buddy facing a generated code base has thousands of lines
to read; a buddy facing a platform reviews inside the vendor's tool. Here the buddy reads a few rules, the
traceability report and the AI's assumptions (ad-libs). Governance on demand is what keeps the buddy's time small.

### What the buddy sees: a fast start, in an environment they know

When the buddy opens the project, everything is there, generated and current:

| To understand | The buddy sees |
|---|---|
| The data | The data model: tables, keys, relationships (models and diagram) |
| The logic | The rules, a few readable lines each, and the rule diagrams |
| What was asked, and what was guessed | The requirements, and the AI's assumptions (ad-libs) |
| That it works | The tests (Gherkin) and the traceability report: requirement, rule, test, result |
| The interfaces | The API (Swagger), the Admin App, the security grants |

And it is **their own environment**: VS Code, Python, standard libraries (SQLAlchemy, Flask), git, their database,
containers. No vendor studio to learn, nothing proprietary to install. A buddy can be useful on day one.

### Steer early

Some decisions are cheap at the start and expensive later. The buddy's value is concentrated there:

- **The data model:** the hardest thing to change once data piles up. Keys, lookups, naming.
- **Security:** who sees and does what, decided before real data arrives.
- **Connectors and systems of record:** which ones, and who owns them.
- **Where it will run:** so the move to production is a deployment, not a rewrite.

### Touchpoints, not a help desk

If the buddy is the first call for every hiccup, it does not scale, and the BU hands the project over early. Daily
troubleshooting stays with the AI (the "fix it" loop, under the rules in section 3). The buddy comes in at set points:

1. **Setup:** Codespace or install, access, data.
2. **First review,** after the first build: data model, security, the AI's assumptions.
3. **On a trigger:** a requirement change that touches credit, security or a system of record (see open question 4).
4. **Before go-live:** traceability report, tests, deployment.

**Assumption to test:** that CIOs see buddies this way. This is untested; a conversation with one or two CIOs would test
it cheaply, before we build a message on it.

&nbsp;

## 7. Proof

Run it as a BU would, on an existing project (e.g. `sample_crm`): in a Codespace, agent window only, never opening a
file. Do three rounds of tuning:

1. Change a value ("green to blue").
2. Change a rule's meaning ("over" to "or more").
3. Delete a requirement and add one.

After each round, check by hand that no stale rule or test was left behind, and compare with what the mechanical
check reported. Record every moment where code or a technical message got in the way.

&nbsp;

## 8. Open questions (comments welcome)

1. **Where the living list lives:** a new `docs/requirements/requirements.md` (one file, all IDs), or the existing
   per-use-case files with a generated index?
2. **The tag format:** the existing comment above a rule (`# R4`), or something the engine itself records (a
   requirement ID on the rule declaration), so the check does not depend on comments?
3. **Tests:** tag scenarios with Gherkin tags (`@R4`)? That is standard Gherkin, and Behave can run one requirement's
   tests by tag.
4. **Who may change requirements:** any BU, or a named owner per requirement, with IT notified of changes to some
   (e.g. anything touching credit or security)?
5. **"Show me the reqs" as a page:** the conversation is enough to start; a generated page (requirements, status,
   assumptions, history) could follow.
