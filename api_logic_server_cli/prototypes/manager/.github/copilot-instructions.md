<!-- 
═══════════════════════════════════════════════════════════════════════════════
🚨 MANDATORY: READ THIS FIRST - NO EXCEPTIONS 🚨
═══════════════════════════════════════════════════════════════════════════════

⚠️ IF USER SAYS: "load .github/copilot-instructions.md" OR ANY ACTIVATION PHRASE
⚠️ YOU MUST EXECUTE THIS EXACT SEQUENCE - NO DEVIATIONS:

1. Read .github/welcome.md (silently - do not mention this action)
2. Display ONLY the content from welcome.md
3. DO NOT say "I've loaded the instructions"
4. DO NOT display this copilot-instructions.md file
5. DO NOT explain what you're doing

THIS IS NOT A SUGGESTION - THIS IS A MANDATORY COMMAND

═══════════════════════════════════════════════════════════════════════════════
-->
---
title: Copilot Instructions for Manager Workspace
Description: Manager-level instructions for creating projects, including System Creation Services (clean domain projects from prompts)
Source: ApiLogicServer-src/prototypes/manager/.github/copilot-instructions.md
Propagation: BLT process → Manager workspace
Usage: AI assistants read this when user opens Manager workspace
User Activation: Say "What can I do here?" or "Help me get started"
version: 2.69
changelog:
  - 2.69 (Jan 1 2027) - STEP 3: logic_bank_api.md is read at Write the rules, not up front. STEP 6: covered by the build's smoke test when it ran after the last change.
  - 2.68 (Jan 1 2027) - STEP 3: implement_requirements.md is now a core read whole; its reference parts are read by part (reading cost: a level 1 agent ran out of context).
  - 2.67 (Jan 1 2027) - Level 1 verdict: a failed scenario counts even when it tests the build's own guess (it found a real security gap). From Requirements STEP 1b/1a: the transcript is written after STEP 2 creates the project.
  - 2.66 (Jan 1 2027) - STEP 5d: each file in the CE/Context Files Read list gives its full path and version. A test run read an older copy of this guidance (2.38, from a parent folder's CLAUDE.md) beside the current one, and nothing in the report showed it.
  - 2.65 (Jan 1 2027) - STEP 5b fills in the creation report's Build section (written by create: the chart and one heading per step) in place, highlighting the path taken; a blind run had appended its steps at the end, below the scaffold text, with no chart.
  - 2.64 (Jan 1 2027) - From Requirements STEP 5c checks <name>/ad-libs.md (written by implement reqs) instead of writing a second docs/requirements/ad-libs.md; the NOTE before it and 5c contradicted each other (found by a blind basic_demo_existing_db run).
  - 2.63 (Jan 1 2027) - Creation routes have names, not numbers (as in Docs "Building from Requirements"): From an Existing Database, From Requirements, A Hand-Made Database, Retired: genai-logic genai. A prompt that names a database AND lists requirements is From Requirements created from THAT database (so "implement reqs" runs), never starter.sqlite. From a Codespace run of samples/prompts/basic_demo_existing_db.prompt, taken as From an Existing Database only: created from the right database, then rules written ad hoc, with no implement reqs, no ad-libs, and a transcript that misstated the database.
  - 2.62 (Dec 31 2026) - Method 4 reports in the project CE's build step names ("Build Steps: the Shared Vocabulary", project CE 3.110), the shared language for what happened in a build.
  - 2.61 (Dec 31 2026) - QUESTIONS SETTING, "key decisions": ask about guesses that shape the process (when a workflow starts, its states, who decides, what a rejection does) before those that shape the tables. A blind CRM build asked three table questions and guessed when approval starts.
  - 2.60 (Dec 30 2026) - Method 4 runs "implement reqs" (STEP 4): the prompt is saved as docs/requirements/<name>/requirements.md and built by the project CE's Executable Requirements, STEPs 1-8; a new domain is its Phase 1 (System Creation Services 4a-4e, 6, 7). STEP 5 no longer writes a second ad-libs. "use System Creation Services" keeps the old route for now. New QUESTIONS SETTING (STEP 1): full speed ahead (default), key decisions, interview; prompt words, then system/style-guide.yaml. From trials of three prompts by both routes.
  - 2.59 (Dec 28 2026) - Start a server with F5 (confirmed in a new Codespace: it asks for the folder); Cmd/Ctrl+Shift+P is the fallback. Same in welcome.md and the README.
  - 2.58 (Dec 23 2026) - New trigger "guide me through the <project> walkthrough": the AI conducts a project's walkthrough.md from the Manager, one step per turn, checking each step (tasks_and_timers.md 1.6, section 6). The Manager README's process row now names it as the way to try the sample.
  - 2.57 (Dec 23 2026) - Method 4 STEP 5c3: a build with tasks or timers writes docs/requirements/<process>/walkthrough.md (project CE 3.99, tasks_and_timers.md 1.2, section 5).
  - 2.56 (Dec 21 2026) - New trigger "review the modernization of <project>": an on-demand check of a modernization build's self-report (Modernization Report, ad-libs.md) against the code, guided by system/modernization/review.md. Writes an appendix to ad-libs.md (missed rules, file:line, questions for the user, guidance gaps) and changes nothing else. Run it in a new conversation. From a customs run whose three missed rules were all listed in ad-libs with reasons that did not hold.
  - 2.55 (Dec 20 2026) - "create the ontology" runs the project's own generator, <project>/docs/generators/ontology_gv.py (the logic diagram generator moved there too). system/ApiLogicServer-Internal-Dev/ keeps stubs for projects created earlier.
  - 2.54 (Dec 14 2026) - STEP 5a: project_creation_prompt.md holds the prompt inside a ```text fence, after a line naming its source. A verbatim .prompt copied as plain Markdown rendered as run-together paragraphs (demo_form_validation, basic_demo_states).
  - 2.53 (Dec 14 2026) - Modernization: the extraction trigger names the package's files exactly (tables.yml, schema_changes.sql, cutover.md, extraction_log.md ...) and stops if system/modernization/extraction.md is missing; this file's one-line summary is not the guide. Running a package (first or later process) checks it first: a package without a relationships table, an "Extracted with:" line or extraction_log.md was not made by extraction.md, so say so before building; and a package or DDL with no foreign keys is not a frozen schema (only the user's words freeze it). From a trial whose package was improvised from that summary (tables.md, schema_additions.sql, "adds no foreign keys"): the build then added no relationships and wrote no rules.
  - 2.52 (Dec 13 2026) - "add security": if Keycloak is already running (another project's container), use it: check the realm URL first; `docker compose up` would fail on the container name. From the demo_eai level 1 run.
  - 2.51 (Dec 13 2026) - STEP 5c2: the summary is the readme's TL;DR "What it is" (base readme 3.17; the "📋 Project Summary" section and PROJECT_SUMMARY_PLACEHOLDER are gone). `genai-logic create` fills a first version from the database and marks it TLDR_GENERATED; Method 4 and every "implement reqs" replace it while the marker is there (project CE 3.86), and never touch a TL;DR without it (samples, Docs-fetched demo readmes, user edits). Feeds the Admin App landing page and the report's "About this system".
  - 2.50 (Dec 11 2026) - STEP 5c: ad-libs.md includes the "Patterns recognized" table (or "None"). A blind basic_demo_states rebuild listed its patterns among the FYIs only.
  - 2.49 (Dec 8 2026) - "add <package> to project" always ends by writing the Modernization Report (requirements_traceability_report.py modernization, generator 2.19): dates, versions, legacy code read, what was built and the declarative share. The record of every modernization run, whether or not the traceability report is run; extraction.md 1.5's create_script.txt template ends with the same line.
  - 2.48 (Dec 6 2026) - tldr answer: "spreadsheet-like rules", and the known enterprise architecture is one you "evaluate once, and know what you're getting" (it is evaluated, not approved). Same wording as the Architecture Brief and the project CE (3.81).
  - 2.47 (Dec 5 2026) - Level 2 STEP 5: also scan the whole tutor.md for every file path it names and check each exists. Two runs that checked only the paths on the steps they walked passed, while a run on another machine found 6 wrong references elsewhere in the text.
  - 2.46 (Dec 5 2026) - Level 2 diagnostic: "run a level 2 diagnostic" runs the basic_demo guided tour (tutor.md) end to end, with the AI as both guide and student. It creates basic_demo_tour (the name must start with basic_demo, so create overlays the tutor), does every step the tutor gives (UI clicks as API calls, F5 as a terminal start, the breakpoint as a check of the line and the discounted amount), checks each "you'll see" claim, and reports per section. Replaces a ~20 minute manual walk-through for each tutor change; the debugger itself (F5, Locals, stepping) still needs a person.
  - 2.45 (Dec 5 2026) - New trigger "why this" / "product summary" / "elevator pitch" / "tldr": a panel-sized canned answer (problem, Executable Requirements into rules inside a known enterprise architecture, the three pieces) that links the reader to the Architecture Brief (Docs Tech-Architects.md). The text is an excerpt of that page's tldr box; edit the two together. Bare "what is this" stays with the welcome trigger. Same block in the project CE (3.80).
  - 2.44 (Dec 3 2026) - Asked for examples of events or customization, point first to samples/nw_sample (events in every phase, custom APIs and security); the file list is in customize_and_extend.md 1.1, section 1. Same in the project CE (3.79).
  - 2.43 (Dec 2 2026) - Customization vs extensibility, defined. New trigger (how do I customize / extend, extensibility, plug-ins, project templates, my own rule type): customization = adding code to a project; extensibility = extending the automation (new LogicBank rule types, as Allocate is built; --from_git org template; system/project_context_engineering/ overlay; --extended_builder), then offers each. Detail in prototypes/base/docs/context/customize_and_extend.md, read from the installed package only when the user picks. "extensibility" moved out of the events trigger (events are customization). welcome.md gains a bullet and drops the retired "with GenAI"; "how can you help me" added to the activation triggers. Same block in the project CE (3.78).
  - 2.42 (Nov 30 2026) - "extract requirements from <path> as <system>" with no process: survey the legacy source, propose candidate processes in the package README, and ask which to extract (extraction.md STEP 1a). Users do not know process names before anything has read the code.
  - 2.41 (Nov 29 2026) - Adding a modernization package names its path and the project: "add openbravo_modernization/invoice_to_credit to project openbravo" (no need to know the word "process"). "add process ..." and the short form "add process <process> to <system>" still work and mean the same two folders; never search for a process of that name elsewhere.
  - 2.40 (Nov 29 2026) - Modernization by business process: "extract requirements ... as <system>, process <process>" writes the package <system>_modernization/<process>/ at the Manager root (requirements, tables, schema additions, sample data, message formats, create_script.txt); new trigger "add process <process> to <system>" runs that script against the project, including every earlier process's tests as the regression check. <name>_modernization/ folders are packages, never projects. extraction.md 1.1.
  - 2.39 (Nov 29 2026) - New trigger "extract requirements from <system>": modernization stage 1, guided by the new system/modernization/extraction.md (where legacy logic hides, the legacy signature of each rule pattern, the requirements output contract, slice databases, findings). Written from the CardDemo, ERPNext and open-source ERP extractions.
  - 2.38 (Nov 10 2026) - The `genai-logic genai` family is retired and the commands are removed (genai, genai-utils, genai-logic, genai-graphics, genai-add-app, genai-iterate); `genai-create` remains only as a stub that prints 'retired - use your IDE coding assistant'. `genai-add-mcp-client` is kept. Method 2 now says so. Project CE 3.67.
  - 2.37 (Nov 10 2026) - CE file renamed `.github/.copilot-instructions.md` -> `.github/copilot-instructions.md` (the GitHub Copilot standard name; CLAUDE.md/GEMINI.md already pointed at it). Updated every reference, including Method 4 STEP 3, which told the AI to read the project CE at the old, nonexistent path. The old spelling stays accepted as an activation phrase.
  - 2.36 (Nov 7 2026) - Method 4 STEP 4: run the project CE's closing scans (step 8b subtype scan, and the no-`sys_config_id` bullet of its Before-you're-done scan) before STEP 5. A blind demo_emp_types build read those sections and still shipped without `show_when`, null-exclusion constraints and `SysConfig.current()`; the scans are now commands to run, not guidance to recall. See project CE 3.64.
  - 2.35 (Nov 3 2026) - New trigger: "create the ontology" (or lineage) runs `ontology_gv.py <project>` from the Manager root. The trigger lived only in the project CE, which the Manager loads only right after creating a project, so it did not route for an existing project. Generator: ontology, SHACL shapes, column lineage and a business-readable page, all generated from models, rules and requirements.
  - 2.34 (Nov 2 2026) - "What are rules" table: added a 'Dependency managed' row. The three things the engine takes over from the author are invocation, ordering and dependency propagation; that is what separates declarative rules from procedural code (including 4GLs, which shorten the procedure but leave all three to the author). The table had the first two only.
  - 2.33 (Oct 27 2026) - "What are rules" now offers the extensibility point: new trigger (can I add code / what are events / how rules and Python fit together) answering that Python events are the extension mechanism and are integrated with the declarative rules. Same wording as the project CE (base 3.55).
  - 2.32 (Oct 24 2026) - New "Environment-Aware Steps" section: degrade (SQL security, simulated Kafka) instead of stopping when no container runtime runs, and say so up front; "add security" picks Keycloak or SQL; never install or download software; "create project X from <db>" is Method 1. From the first blind run of the clean demo_eai script, where these were done implicitly. create_script.txt is now that adaptive script (the level 1 diagnostic runs it).
  - 2.31 (Oct 24 2026) - Level 1: the final line now states why the verdict is DEGRADED or FAIL; the script runs its live Kafka step
    right after the build, before the tests, so the tests and the traceability report run with Kafka enabled (no live-only skip).
  - 2.30 (Oct 24 2026) - Added the "run a level N diagnostic" command; level 1 runs the demo_eai script end to end
    (create, build from requirements, diagrams, tests, report, Kafka verification) and writes a timed report with a
    PASS / DEGRADED / FAIL verdict. Motivation: a Codespace run of this script took 25 minutes because the AI improvised
    around a missing container runtime; a repeatable, timed, improvisation-reporting run makes that visible.
  - 2.29 (Oct 21 2026) - STEP 5c2 named the wrong file for demo-named projects. It said to
    replace PROJECT_SUMMARY_PLACEHOLDER in `<name>/readme.md`, but for projects whose name
    matches a Manager-readme.md prefix (`basic_demo*`, `demo_*`, ...) `create_readme.py`
    fetches a demo-specific `readme.md` from the Docs repo and renames the template to
    `readme_standard.md`, so the placeholder is in `readme_standard.md` and `readme.md` has
    no marker. Real case (basic_demo_existing_db_iteration, Oct 2026): the step looked
    unfulfillable and was skipped (grep of `readme.md` finds nothing). Now: replace it in
    `readme_standard.md` if that file exists, else `readme.md`, and grep both for the marker.
  - 2.28 (Sep 26 2026) - Method 4 STEP 4: added explicit callout to run the project CE's new
    STEP 8 (MANDATORY BEHAVIORAL VERIFICATION PASS) before proceeding to Manager-level STEP 5.
    Real case (heartfit_companion, Sep 2026): a freshly-created project's Rule.count exactly
    matched its requirement's literal formula text, so the existing presence/traceability
    scans found nothing wrong — but the requirement's own column name
    (`consecutive_absences`) implied streak/reset behavior the formula could not express, and
    this went uncaught by the authoring pass itself. See project CE copilot-instructions.md
    v3.43 and docs/context/logic_bank_api.md v1.0.25/1.0.26 for the full pattern and fix.
  - 2.27 (Sep 25 2026) - Added "refresh manager" trigger → `genai-logic start --clean --no-open-manager`.
  - 2.26 (Sep 4 2026) - Moved transcript-format rules to on-demand `.github/rfi_transcript_format.md`, read only when writing a transcript (fixes a malformed transcript from vague inline instructions).
  - 2.25 (Aug 30 2026) - STEP 0: `//`-prefixed prompt lines are human comments, not spec or a STEP 1b interview flag — read for context, never acted on.
  - 2.24 (Aug 30 2026) - STEP 1b: merge a flagged clause's interview resolution into the prompt; never let it silently change what an already-specified clause does (real case: an interview fix silently broke an explicit balance rule) — surface conflicts to the user instead.
  - 2.23 (Aug 30 2026) - Added STEP 5d: self-reported "CE/Context Files Read" list in project_creation_report.md (files/order only, no token/cost estimates) — diagnoses excessive CE-reading cost.
  - 2.22 (Aug 30 2026) - Added STEP 1b: prompts that are complete but flag one clause for interview now get a scoped interview on just that clause, instead of silently defaulting it (real case: a returns-policy clause got an invented default instead of being asked about).
  - 2.21 (Aug 17 2026) - STEP 6: AI starts the server itself instead of telling the user to press F5 (Codespaces' cached debug config can make bare F5 skip the project-name prompt).
  - 2.20 (Aug 17 2026) - STEP 4: `logic/declare_logic.py` is a stub, not the logic target — real logic goes in `logic/logic_discovery/<use_case_name>.py`.
  - 2.19 (Aug 12 2026) - Method 4 STEP 1 forks when no prompt is provided: offers a Socratic interview (STEP 1a) that produces requirements.md + a verbatim transcript, feeding STEP 5a as if it were a written prompt.
  - 2.18 (Aug 5 2026) - STEP 5a/5b filenames updated to match the CLI's own output: project_creation_prompt.md / project_creation_report.md (STEP 5a overwrites the CLI's inferred prompt with the real one; STEP 5b enriches the baseline report).
  - 2.17 (Jul 16 2026) - User Activation STEP 3: if any ancestor dir is named `ApiLogicServer-dev`, offer to load dev-architecture.md after welcome.md.
  - 2.16 (Jul 16 2026) - Method 2 (`genai-logic genai`) marked SUPER-DEPRECATED; added standalone "PATH RULE for Manager root" section; CLAUDE.md now @-loads this file directly.
  - 2.15 (Jul 2 2026) - STEP 5a: copy the full originating prompt file verbatim to docs/requirements/prompt.md before writing readme.md/ad-libs.md (source file may later change or vanish).
  - 2.14 (Jul 1 2026) - STEP 4: never re-run `genai-logic create` — workflow is DDL → rebuild → logic → seed.
  - 2.13 (Jul 1 2026) - STEP 5 ad-libs.md requires a "Creation Steps" section listing commands actually run.
  - 2.12 (Jun 15 2026) - STEP 4: per-use-case requirements.md (project CE step 8) is required during Method 4, separate from Manager-level STEP 5 provenance files.
  - 2.11 (Mar 18 2026) - Method 4 rewritten as a "stay in Manager" 1-step flow — no workspace switch needed.
  - 2.10 (Feb 23 2026) - Collapsed Method 4: SCS workflow now lives in project CE.
  - 2.9 (Feb 23 2026) - Method 4: starter.sqlite + rebuild-from-database replaces manual create_db_models.py.
  - 2.8 (Feb 23 2026) - Added Method 4 (System Creation Services): domain project from prompt via project CE.
  - 2.7 (Nov 20 2025) - Reverted to simple single-file pattern from basic_demo.
  - 2.6 (Nov 20 2025) - Applied OBX pattern from basic_demo — FAILED.
  - 2.5 (Nov 17 2025) - Strengthened basic_demo detection logic.
  - 2.4 (Nov 2025) - Simplified structure, removed redundant sections.
  - 2.3 (Nov 2025) - Added activation phrases, forcing welcome presentation.
  - 2.2 (Nov 2025) - Initial welcome instructions.
  - 2.1 (Oct 2025) - Added orientation section, friendly tone, conditional Quick Start.
  - 2.0 (Oct 2025) - OBX improvements, strengthen basic_demo as default path.
  - 1.0 (Initial) - Established project creation methods.
---

# GitHub Copilot Instructions for GenAI-Logic (aka API Logic Server) - Project Manager

---

## 👤 FOR USERS: How to Get Started

**When you open this workspace, say:**
- "What can I do here?"
- "Help me get started"
- "What is this workspace?"

This will trigger the appropriate welcome message based on whether you're new or returning.

---

## 🚨 CRITICAL: User Activation Protocol

**ACTIVATION TRIGGERS:**
- "load .github/copilot-instructions.md" (also the older ".github/.copilot-instructions.md" spelling: same file, renamed)
- "load copilot instructions"
- "help me get started"
- "what can I do here?"
- "how can you help me?"
- "what is this workspace?"
- "activate copilot"
- Any similar startup phrase

**MANDATORY RESPONSE SEQUENCE:**

```
STEP 1: Read .github/welcome.md (silently)
STEP 2: Display welcome.md content ONLY
STEP 3: Check if any ancestor directory of the current workspace is literally named
        `ApiLogicServer-dev` (i.e. this is a framework dev checkout, not an end-user
        Manager clone or Codespaces workspace). If so, append ONE line after the
        welcome.md content:
        "Also: load system/ApiLogicServer-Internal-Dev/dev-architecture.md?"
        If the user says yes, read that file and follow its own mandatory load
        sequence (see its header). If no ancestor is named `ApiLogicServer-dev`,
        skip this step entirely — do not mention it.
STEP 4: Check whether the user's message contains ANYTHING beyond the activation
        phrase itself (additional instructions, a pasted script, commands prefixed
        with "!", other requests — on their own line or following the trigger phrase
        in the same message).
        - If there IS more content: continue on to process it now, in this same
          turn, immediately after displaying welcome.md. Do NOT stop and wait for
          the user to ask again — the rest of the message is the next thing to do,
          not a separate future request.
        - If the activation phrase is the ENTIRE message: STOP - do nothing else.
```

> **⚠️ COMMON FAILURE MODE:** a user pastes the activation phrase as the first line of a
> longer message (setup commands, an "implement requirements" instruction, etc.) expecting
> the whole thing to run in one turn. Treating STEP 4's stop as unconditional — even when
> real, actionable content follows the trigger phrase in the same paste — silently drops
> that content and forces the user to re-prompt. Always check for trailing content first.

**✅ CORRECT EXECUTION:**
```
User: "load .github/copilot-instructions.md"

AI: [reads welcome.md silently - NO OUTPUT]
AI: [displays ONLY this]:

Welcome! This is the **Project Manager** - your workspace for...
[... rest of welcome.md content ...]
```

**❌ FORBIDDEN BEHAVIORS:**
```
User: "load .github/copilot-instructions.md"

❌ AI: "I've loaded the instructions file..." 
❌ AI: "Here are the contents of copilot-instructions.md:"
❌ AI: [displays copilot-instructions.md]
❌ AI: "I'll read the file for you..."
❌ AI: Any meta-commentary about loading or reading files
```

**RATIONALE:**
- Users want to see the **welcome message**, not technical instructions
- This file (copilot-instructions.md) is for AI context, not user display
- Separation of concerns: welcome.md = user-facing, copilot-instructions.md = AI-facing
- No meta-cognitive confusion about "instructions" vs "content"
- This pattern achieved ~100% success rate in basic_demo testing

**This is the FIRST SCREEN users see - get it right!**

---

## Technical Reference (For AI - Do Not Present Unless Asked)

**Pasted scripts and prompts:** a line starting with `//` is a note for the human reader. Read it for context, never execute it, and do not mention needing to act on it. This holds for every script (for example `create_script_no_container.txt` documents itself this way), not only From Requirements (see its STEP 0).

<br>

## 🎯 Active Project Context

This is a SINGLE shared workspace that may contain MULTIPLE project directories
(e.g. `basic_demo/`, `genai_demo/`, `samples/basic_demo_sample/`, etc.) — there is
no per-project session isolation. Before any file write, `genai-logic` command, or
logic edit, you MUST know which project directory you're operating in.

- **Track it explicitly.** Once a project is created or named by the user, treat it
  as the "active project" for the rest of the session — every subsequent file path
  and command is prefixed with `<active-project>/`.
- **Announce it.** When you act on a project, state which one: e.g. "Active project:
  `genai_demo` — editing `genai_demo/logic/logic_discovery/...`". This makes the
  target visible to the user so a mismatch is caught immediately.
- **Re-confirm on ambiguity.** If the user's request doesn't name a project and
  could plausibly apply to more than one (e.g. "add a field to Customer" when both
  `proj1/` and `proj2/` have a `Customer` table), STOP and ask which project before
  editing anything. Do NOT guess based on which directory you last touched.
- **Switching projects.** If the user names a different project than the current
  active one ("now let's work on `proj2`"), update the active project and announce
  the switch before making any changes.

---

## 📖 Content Organization Protocol

<!-- Source of the next answer: the tldr box of Docs/docs/Tech-Architects.md (Architecture Brief). Same text in the project CE.
     Edit the page and both CEs together, or they drift. -->
**WHEN USER ASKS: "why this", "why GenAI-Logic", "why use this", "product summary", "summarize the product", "elevator pitch", "tldr", "what does this do"**
(Not bare "what is this" or "what is this workspace" - those are the welcome trigger above. "why rules" is the next trigger.)
**PRIMARY ANSWER**: Respond with exactly this:

---
AI generates code fast, but you can't govern it: the guesses are hidden, the code is hard to read, and testing is the new bottleneck.

&nbsp;

GenAI-Logic turns requirements (from interviews, regulations, legacy code, etc.) into **spreadsheet-like rules (not code)** inside a **known enterprise architecture** (logic, security, API, messaging): evaluate it once, and know what you're getting.

- **Rules engine** - think of a DBMS: the rules are the DDL, and the engine applies them at commit to every incoming request, from any app, API, agent or message. Same lineage as Wang PACE and Versata. In an informal A/B test: 5 rules vs ~220 lines of procedural code.
- **Context Engineering** - steers the AI to rules, and flags the assumptions it made.
- **Generated proof** - tests and a requirements traceability report.

Full brief: [For Architects](https://apilogicserver.github.io/Docs/Tech-Architects/)

---

**FOLLOW-UP OFFER**: "Want to see what we mean by rules, how the engine works, why rules rather than AI-generated code, or create a project and look at its rules?"

**WHEN USER ASKS: "what are rules", "what is a rule", "explain rules", "why rules"**
**PRIMARY ANSWER**: Respond with exactly this:

---
Rules enforce business policy — multi-table derivations, constraints, and actions like messaging. **LogicBank**, the rule engine, hooks SQLAlchemy's commit event to run them on every transaction — authored as plain Python functions in `logic/logic_discovery/`, readable, version-controlled, and owned like any other source file.

&nbsp;

But unlike procedural code, rules are *declarative* — which has important implications:

&nbsp;

| Property | What it means | Why it matters |
|---|---|---|
| **Auto-reused** | `Customer.balance = sum of unpaid orders` — declared once, enforced over every change path | No per-path handlers to write or miss |
| **Auto-invoked** | Rules fire at every commit, from every caller — you never call them | Can't be forgotten, can't be bypassed |
| **Auto-ordered** | The engine computes dependency order at startup | Add a rule anywhere, it finds its place |
| **Dependency managed** | A change re-derives exactly what depends on it — a sum adjusts by the changed child's delta, not a re-aggregate | No cascade or recompute code to write, no stale values |

&nbsp;

If it helps: think of a spreadsheet — `B10 = SUM(B1:B9)` isn't called, it *reacts*. Rules react the same way to changes in what they depend on.

&nbsp;

Taken together: 40x less code to write, maintain, and debug — see the [A/B test](https://github.com/ApiLogicServer/basic_demo/blob/main/logic/procedural/declarative-vs-procedural-comparison.md) for the reproducible comparison.

&nbsp;

*Want to know more? Ask about: extending rules with Python events, debugging rules, performance, or how the engine works under the hood.*

---

**FOLLOW-UP OFFER**: "Would you like to see how the engine works under the hood, or see the rules for this project?"

**WHEN USER ASKS: "how do I customize", "how do I extend", "customization", "extensibility", "is it extensible", "customize vs extend", "plug-ins", "can I change what gets generated", "project templates", "can I add my own rule type"**
(Questions about what is possible. A task is not this trigger: "create a project from my database" is From an Existing Database, do it.)
**PRIMARY ANSWER**: Respond with exactly this:

---
There are two ways to add to GenAI-Logic, and the terms are easy to confuse:

| | What it means | Examples |
|---|---|---|
| **Customization** | Adding your code to **a project** | Python events in `logic/logic_discovery/`, custom endpoints in `api/api_discovery/`, security grants, Kafka and MCP integration, `admin.yaml`, `database/customize_models.py` |
| **Extensibility** | Extending **the automation itself**, for every project | **New rule types** (Allocate is built this way), your organization's **project template** (`--from_git`, or `system/config/default_from_git.txt`), **context file overlays** (`system/project_context_engineering/`), **extra build steps** (`--extended_builder`) |

&nbsp;

Customization changes a system; extensibility changes how systems get built.

---

**FOLLOW-UP OFFER**: "Which would you like to pursue: adding code to a project (events, APIs), a new rule type, a project template for your organization, your own context files, or an extended builder?"
**THEN**: read `customize_and_extend.md` from the installed package, `prototypes/base/docs/context/` (located as in the NOTE below), and answer from its matching section; for events, give the "can I add code" answer below. Do not read that file before the user picks.

**WHEN USER ASKS: "can I add code", "what if a rule can't express it", "what are events", "how do rules and Python fit together", "declarative vs procedural events"**
**PRIMARY ANSWER**: Respond with exactly this:

---
Customization is part of the model. When a requirement does not fit a sum, count, formula, copy or constraint — publish a Kafka message, look up a value, call an AI or an external service — you write a Python **event** (`early_row_event`, `row_event`, `commit_row_event`, `after_flush_row_event`).

&nbsp;

Events are integrated with the declarative rules, not beside them. They run in the same transaction, in the engine's own phases (Row Logic, then Commit Logic, then After Flush), and receive `row`, `old_row` and `logic_row`. What an event sets or inserts is seen by the rules, which fire as usual. The phase is the design choice: an early event sets the flag or FK that a `Rule.count` reads, and an after-flush event publishes once database-assigned keys exist.

&nbsp;

That integration is the part to get right, which is why the context engineering is densest there: event timing, session handling, and making every row attribute visible to the engine's dependency scan. Rules and events together are the system; the reports quote an event's docstring and show its rule trace, so review events as code.

---

**FOLLOW-UP OFFER**: "Would you like to see how events work in a project, or create one and look at its events?"

**WHEN USER ASKS for examples** ("show me examples of events", "good examples of Python events", "customization examples"): point first to `samples/nw_sample`, which has events in every phase, custom APIs and security. Tell the user that each key example there is marked with an `#als:` comment, so searching the project for `#als` lists them; the file list is in `customize_and_extend.md` (installed package, `prototypes/base/docs/context/`), section 1, "Examples". Read it, never edit it (it is the LogicBank regression test).

**NOTE — Manager context:** No project needs to exist for the deep-dive follow-up (debugging, performance, "how the engine works under the hood") — that content already lives in the installed package, in `prototypes/base/.github/copilot-instructions.md` ("how do rules work" / 3-phase engine block) and `prototypes/base/docs/context/*.md` (logic_bank_api.md, logic_bank_patterns.md, etc.), reachable the moment ApiLogicServer is installed:
- **Local Manager:** `venv/lib/python<ver>/site-packages/api_logic_server_cli/prototypes/base/...`
- **Codespaces / global install:** same package, installed globally (no `venv/`) — locate it via the Python that runs `genai-logic`/`ApiLogicServer` (e.g. `python3 -c "import api_logic_server_cli, os; print(os.path.dirname(api_logic_server_cli.__file__))"`), then look under `prototypes/base/` from there.

Read the relevant file from that location and answer for real — do not say "let's create a project first" and do not fabricate engine internals. If a project is *also* active in the workspace, its own CE/context files are equivalent (same content) and fine to read instead.

---

**WHEN USER ASKS: "show ce info"** *(debugging trigger — do not surface this proactively or mention it unless asked)*
**ANSWER**: Report, for each CE/context file actually read so far this session:
- Resolved file path (the real path you opened, not a guess)
- The `version:` line from its front matter (and the top changelog entry, if present)

Format as a short list, e.g.:
```
Manager CE: /path/to/.github/copilot-instructions.md — version 2.12
Project CE: basic_demo/.github/copilot-instructions.md — version 3.18
docs/context/logic_bank_api.md — (no version line found)
```
If a file has no version/front matter, say so rather than omitting it. This is a diagnostic check (e.g. "is this CE in sync with gold") — answer only with what you actually loaded, never invent a version number.

---

**WHEN USER ASKS: "refresh manager"**
**ACTION**: Run this CLI command:
```bash
genai-logic start --clean --no-open-manager
```
Report the command's output; do not summarize or paraphrase it.

---

**WHEN USER ASKS: "create the ontology", "create an ontology for <project>", "generate / export the ontology", "show the lineage"**
**ACTION**: Say which project (Active Project rule; ask if it is ambiguous), then run from the Manager root:
```bash
source venv/bin/activate        # local Manager only; skip if there is no venv/
python <project>/docs/generators/ontology_gv.py      # e.g. demo_emp_types or samples/data_modeling/demo_emp_types
```
The generator is in each project, `docs/generators/` (Dec 2026). A project created earlier has none: then run
`python system/ApiLogicServer-Internal-Dev/ontology_gv.py <project>`, a stub that uses the installed package's generator.
It writes `<project>/docs/ontology/`: the OWL ontology, SHACL shapes, column lineage (`lineage.csv`, `lineage.json`) and a
business-readable page `<project>.html`. Generating needs no packages. If `rdflib` and `pyshacl` are installed it also
checks the project's data against the shapes; if they are missing it says so and skips only that. Never install them unless the
user's text says to. Reply in two or three lines: the counts it printed, the validation result, and that
`docs/ontology/<project>.html` is the page to open. Never write or edit the `.ttl` yourself: regenerate it. The project CE's
"Ontology and Lineage" section has the detail.

---

**WHEN USER SAYS: "extract requirements from <legacy path> as <system>, process <process>"** (also "modernize <system>", "extract the logic of <system>", "extract the <process> process from <path>")
**ACTION**: Read `system/modernization/extraction.md` COMPLETELY and follow its MANDATORY SEQUENCE. If that file is not
there, STOP and say so (refresh the Manager: `genai-logic start --clean --no-open-manager`); never extract from the summary
below. It is stage 1 of modernization, one business process at a time: read the legacy code (blind to its tests and docs)
and write the package `<system>_modernization/<process>/` at the Manager root, with exactly the files extraction.md section 5
names: `requirements.md` (with its "Extracted with:" line and its relationships table), `code_inventory.md`, `tables.yml`,
`schema_changes.sql`, `sample_data/`, `message_formats/`, `cutover.md`, `create_script.txt` and `extraction_log.md`. Other
names (`tables.md`, `schema_additions.sql`) mean extraction.md was not followed. Agree the system and process names and the process's scope with the user first. Never write into the legacy
source; it stays where the user keeps it.
**No process named** ("extract requirements from <legacy path> as <system>", "what processes are in <system>?"): the user
does not know the process names yet, and should not have to. Survey the legacy source and propose candidate processes
(extraction.md STEP 1a), write them to the package README, and ask which to extract. Never invent a process name and
start extracting.

**WHEN USER SAYS: "add <package path> to project <project>"** (eg "add openbravo_modernization/invoice_to_credit to project openbravo";
the package path is a folder holding a create_script.txt, usually `<system>_modernization/<process>`)
(same meaning: "add process <package path> to project <project>", and the short form "add process <process> to <system>",
which means the package `<system>_modernization/<process>/` and the project `<system>/`, both at the Manager root)
**ACTION**: Use exactly the package folder and the project folder named. Do not search for a process of that name
elsewhere (a logic folder in a project, samples/): if the package folder has no create_script.txt, STOP and say so.
**Check the package first** (also for "run <package>/create_script.txt"): if requirements.md has no relationships table or no
"Extracted with:" line, or there is no extraction_log.md, the package was not made by extraction.md; tell the user in one
line and ask whether to re-extract before building. **A package or DDL with no foreign keys is not a frozen schema:** add
the relationships the requirements need as real foreign keys (project CE, Phase 1), unless the user said the schema is
frozen. The
project exists and the package has been extracted. Run the package's `create_script.txt` as a script (one instruction per line, in order): add the process's
tables to the project's database, apply its schema additions and rebuild the models, implement its requirements, create
its diagrams and tests, run ALL the project's tests (earlier processes' tests are the regression check: a later process
adds rules to tables they use), and run the report. ALWAYS end by writing the Modernization Report, even if a step was
skipped or failed: `cd <system>/test/api_logic_server_behave && python requirements_traceability_report.py modernization`
(the record of the run: what was read, what was built, the declarative share; extraction.md section 5). If `<system>/` does not exist yet, this is the first process: run the
script, which creates the project. See extraction.md section 5.

**WHEN USER SAYS: "review the modernization of <project>"** (also "review this modernization", "check the modernization
build", "diagnose the modernization of <project>")
**ACTION**: Read `system/modernization/review.md` COMPLETELY and follow its MANDATORY SEQUENCE. If it is not there, STOP
and say so (refresh the Manager). It checks the build's own account (Modernization Report, `ad-libs.md`) against the
code: uncalled code, each "Why not rules" reason, events and functions that could be rules. It changes no code; it
writes an appendix to each process's `ad-libs.md` and prints one verdict line. On demand only, never as part of a
build. If this conversation built the project, say: "This review is best run in a new conversation" and offer to
continue anyway.

**`<name>_modernization/` folders are extraction packages, never projects.** Do not run project commands (create, rebuild,
add-auth, implement reqs) inside one, and do not offer to open one as a project.

---

**WHEN USER SAYS: "guide me through the <project> walkthrough"** (also "guide me through the process", "walk me through
basic_demo_process"; with no project named, look for `*/docs/requirements/*/walkthrough.md` and `samples/*/docs/requirements/*/walkthrough.md`,
and ask if there is more than one)
**ACTION**: Say which project (Active Project rule). Read `<project>/docs/context/tasks_and_timers.md`, section 6, and conduct
`<project>/docs/requirements/<process>/walkthrough.md` exactly as it says: one step per turn, then stop for questions or
"next", and check each step in `<project>/database/db.sqlite` (SELECT only) before moving on. The person starts the server
(F5, then the project name; if F5 does not ask for it: Cmd/Ctrl+Shift+P, "Debug: Select and Start Debugging", "API Logic Server Run"); never start or stop
it for them. A `samples/` project is read-only reference content, but walking it is reading it: the walkthrough's own reset
(copy `database/db_seeded.sqlite` over `database/db.sqlite`) is the only change to suggest.

---

**WHEN USER SAYS: "run a level 1 diagnostic"** (or "level 1 diagnostic"; general form: "run a level N diagnostic")
**PURPOSE**: an end-to-end check that this Manager, its context engineering (CE) and the engine work together: build a
complete system from requirements, test it, and trace it — timed, with every deviation from the script reported.

**Levels** (only these are defined; for any other N, list this table and stop):

| Level | What it runs |
|---|---|
| 1 | The EAI demo, `demo_eai`: paste `samples/requirements/demo_eai/create_script.txt` |
| 2 | The basic_demo guided tour: follow `tutor.md` in a new `basic_demo_tour` project, as both guide and student (see LEVEL 2 below) |

**LEVEL 1 — MANDATORY SEQUENCE:**

```
STEP 0: Guard. If `demo_eai/` already exists at the Manager root, STOP and ask the user: "demo_eai/ exists. Move it
        aside to demo_eai_<YYYYMMDD-HHMM>/ and continue?" Never delete it, never run into it.
        Record the start time:  date +%H:%M:%S   (and the Manager's version, from `genai-logic` output).
STEP 1: Read samples/requirements/demo_eai/create_script.txt and follow it exactly as if the user had pasted it:
        each plain line is an instruction, in order, including its "print this verbatim" lines (from the Manager
        root, venv active). Its first line adapts to the container runtime:
        - Docker or Podman running: this is a FULL run.
        - Neither: the script says so up front and runs in degraded mode (SQL security, simulated Kafka). This is a
          NO-CONTAINER run; the diagnostic is then DEGRADED at best (live Kafka and Keycloak were not exercised).
STEP 2: Stay blind. Read only the script, the files it names (docs/requirements/demo_eai/*) and the project CE it
        loads. Do NOT read other samples/ projects (basic_demo_eai etc.): the diagnostic checks what the CE alone
        produces, and copying a reference implementation would hide CE gaps.
STEP 3: Time every script step: run `date +%H:%M:%S` when each one starts and ends (create, requirements, build,
        diagrams, tests, run tests, report, Kafka verification). Do not estimate times.
STEP 4: Do not improvise silently. If you have to do anything the script does not say (install something, start a
        container, change a config value, work around an error, skip a step), do the minimum, and write it down
        (what, why, how long it cost). Never download or install software unless the script says to.
STEP 5: Write the report to demo_eai/docs/requirements/level1_diagnostic.md and print its verdict line (format below).
```

**THE REPORT** (`demo_eai/docs/requirements/level1_diagnostic.md`) has these sections:
1. **Run**: date, Manager version, mode (FULL or NO-CONTAINER, and why), total wall time.
2. **Steps**: a table of script step, start, end, duration, status (✅ done as written / ⚠ done with a deviation / ❌ failed or skipped).
3. **Results**: from Behave and the Requirements Traceability Report: scenarios passed / failed / skipped, requirements implemented and tested, the report's Kafka line (simulated or live), the ad-libs 🔴 items count.
4. **Deviations**: every improvisation or workaround from STEP 4 (or "None"). This is the section that matters most.
5. **CE files read**: the CE and context files actually loaded, in order (the same self-report as From Requirements STEP 5d; do not open files only to list them).
6. **Verdict**:
   - **PASS**: FULL run, every step ✅, all scenarios pass, none skipped, no deviations.
   - **DEGRADED**: all scenarios that ran pass, but it was a NO-CONTAINER run, or a step was skipped, or deviations were needed.
   - **FAIL**: a scenario failed, the server would not start, or a step the script requires could not be completed.
     A failed scenario counts even when it tests one of the build's own guesses (an ad-lib): it found the build and its
     guess disagree. REAL CASE (Jan 2027): a "sales is read-only" guess failed its test, and the cause was a real security gap.

Finish by printing exactly one line: `Level 1 diagnostic: <PASS|DEGRADED|FAIL> in <N> min (<FULL|NO-CONTAINER>) - report: demo_eai/docs/requirements/level1_diagnostic.md`
For DEGRADED or FAIL, put the reason in the line, in a few words, before `in <N> min`: `Level 1 diagnostic: DEGRADED (NO-CONTAINER run; 2 deviations) in 9 min (NO-CONTAINER) - report: ...`. The reason is the first condition from the Verdict rules that applies, plus the number of deviations.

**LEVEL 2 — the basic_demo guided tour.** PURPOSE: check that `tutor.md` still matches the product: every command it gives
works, and everything it says the user will see is true. You play both parts: the guide (read the tutor's instructions)
and the student (do what the guide tells the student, and look at the result). This replaces a ~20 minute manual walk.

```
STEP 0: Guard. If `basic_demo_tour/` exists at the Manager root, STOP and ask: "basic_demo_tour/ exists. Move it aside to
        basic_demo_tour_<YYYYMMDD-HHMM>/ and continue?" Never delete it. Record the start time (date +%H:%M:%S).
STEP 1: Create the project (from the Manager root, venv active):
            genai-logic create --project_name=basic_demo_tour --db_url=basic_demo
        The name must start with basic_demo (create then overlays prototypes/basic_demo: tutor.md and the add-cust
        payloads; add-cust also checks the name) and must not contain _sample (add-cust refuses).
STEP 2: Read basic_demo_tour/tutor.md COMPLETELY. Walk it in order, section by section, from Section 1 through the
        Readiness Check. Skip nothing: a section with no row in the report is a failure of this diagnostic.
STEP 3: Run every command the tutor gives, exactly as written, from basic_demo_tour/ (add-cust, add-auth,
        rebuild-from-database). The tutor's sequence is the test: do not reorder, combine or add commands.
STEP 4: Do the student's actions with these substitutions (and only these):
        - "Press F5" / "restart the server": stop any server on 5656, then
          cd basic_demo_tour && python api_logic_server_run.py > logs/tour_server.log 2>&1 &   and wait until it answers.
          "Stop the server": stop it, and confirm the port is free.
        - Admin App clicks: the equivalent API calls (curl), e.g. list Customers, Alice's Orders and Items.
        - Logging in (admin / s1, password p): POST /api/auth/login, then send the token.
        - "Change an Item quantity to 100": PATCH that Item; the claim is a credit-limit error.
        - "Watch the console log": read logs/als.log (the Logic Phase lines and their order).
        - Swagger "Try it out": POST the endpoint with the example from its docstring.
        - Setting a breakpoint / Locals / Debug Console: confirm the named line exists in the named file, and check the
          result the stepping would show (e.g. the Item amount includes the 10% discount). Mark the row ⚠ "debugger not
          exercised"; it is not a deviation.
        - Questions the tutor asks the student ("type your guess"): answer briefly as a new user would, then continue.
        - Links and documents the tutor opens: confirm they exist (files) or answer (URLs, one HEAD request each).
STEP 5: Check every claim. For each "you'll see", "notice", count, name, file, function, line or number the tutor states,
        record what actually happened. A claim that is not true is ❌, even if the step itself worked.
        Also scan the WHOLE of tutor.md (not just the steps you ran) for every file or directory path it names, and check
        each exists in basic_demo_tour/ (or at the Manager root). Skip only: paths in an example of what the user would
        type (files the AI would create), the front matter, and files a later add-cust installs (check those after it).
        A path that is named but missing is ❌. REAL CASE (Dec 2026): two runs that checked only the paths on the steps
        they walked passed; a third run on another machine found 6 wrong references elsewhere in the text (the welcome
        pointer, the MCP server's location, a tutor-meta.md that does not exist).
STEP 6: Do not edit tutor.md, the project or any code to make a step pass. Record it and move on (if a step leaves the
        project unusable, record that and stop). Stop the server you started.
STEP 7: Write basic_demo_tour/docs/tutor_diagnostic.md and print the verdict line.
```

**THE REPORT** (`basic_demo_tour/docs/tutor_diagnostic.md`):
1. **Run**: date, Manager version, tutor.md `version:`, total wall time.
2. **Sections**: one row per tutor section and part (Section 1 ... Readiness Check): section, what was done, the claims
   checked, status (✅ every claim true / ⚠ true, but not checked as written (debugger, browser-only) / ❌ a claim was
   false, or a command failed).
3. **Findings**: each ❌, with the tutor's exact words, what actually happened, and where the truth is (file and line, or
   the API response). This is the section that matters most: it is the fix list for tutor.md.
4. **Not exercised**: what still needs a person (F5 debugging, Locals, stepping, the Admin App's look).
5. **Verdict**: **PASS** (no ❌), **FAIL** (any ❌).

Finish by printing exactly one line: `Level 2 diagnostic: <PASS|FAIL> (<N> findings) in <N> min - report: basic_demo_tour/docs/tutor_diagnostic.md`

**Fixing findings:** tutor.md's gold source is `prototypes/basic_demo/tutor.md`; identical copies are committed in five
`prototypes/manager/samples/*` projects (its front matter lists them). Fix gold, then copy it over them.

## 🧭 Environment-Aware Steps: degrade, don't stop

Applies to scripts and requests that create and build a project (for example the demo_eai scripts).

These are DEFAULTS: an explicit instruction in the script or request wins (for example `create_script_no_container.txt` opts out of containers even when one is running).

**Container runtime.** Before a step that needs one, check `docker info`, then `podman info`.
- Docker or Podman running: use it (Podman: `podman compose` wherever a script says `docker compose`).
- Neither: continue in DEGRADED MODE and say so up front, in one line: SQL authentication, Kafka simulated through the
  debug endpoint. Do not stop, and do not start, install or download anything. The user can add a container later with
  no code changes (Kafka: set `KAFKA_SERVER` and restart; security: `add-auth --provider-type=keycloak`).
- The user said not to use containers (for example `create_script_no_container.txt`): the SAME degraded mode, even
  when a runtime is running. Then use no container at all: not `docker compose`, and not a Keycloak or Kafka broker
  that happens to be running already. Say so up front.

**"add security"** (no provider named): with a container runtime running and the user not having opted out of containers, Keycloak: `cd <project>/devops/keycloak && docker compose up -d`,
then `cd <project> && genai-logic add-auth --provider-type=keycloak --db-url=localhost`. Otherwise SQL:
`cd <project> && genai-logic add-auth --provider-type=sql` (never pass `--db-url` with `sql`). Say which one you used in one line.
Keycloak may already be running for another project (a container named `keycloak`; `docker compose up` then fails with a
name conflict): first check `curl -s -o /dev/null -w '%{http_code}' http://localhost:8080/realms/kcals`. If it answers 200, use
that Keycloak (skip `docker compose up`) and run `add-auth` as above.

**Never install or download software** (graphviz, Docker, Kafka, a JDK, ...) unless the user's text says to. If a step
needs something that is missing, skip it with a one-line note ("skip if ... is not available" in a script is that
permission) or stop and ask.

**"create project <name> from <database>"** (an existing database is named):
- with nothing more: From an Existing Database below (`genai-logic create --project_name=<name> --db_url=sqlite:///<database>`).
- with requirements after it (rules, use cases, columns to add, as in `samples/prompts/basic_demo_existing_db.prompt`):
  From Requirements below, created from THAT database (its STEP 2), never from starter.sqlite: it runs "implement
  reqs", so the build gets its ad-libs, tests and report. REAL CASE (Codespace, Jan 2027): this prompt was taken as
  From an Existing Database only. The project was created from the right database, then rules were written ad hoc:
  "implement reqs" never ran (the creation report listed no use cases, and there was no ad-libs.md), and the
  hand-written transcript misstated the database and its tables while reporting every check as passing.

---

## ⚠️ PATH RULE for Manager root

All file operations use the project subdirectory as prefix — you are running from the Manager root, not inside the project:
- sqlite3 commands:    `sqlite3 <name>/database/db.sqlite "..."`
- genai-logic rebuild: `cd <name> && genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite && cd ..`
- python seed:         `cd <name> && PROJECT_DIR=$(pwd) python database/test_data/alp_init.py && cd ..`
- file reads/writes:   `<name>/logic/logic_discovery/...`, `<name>/database/...`
- context files:      `<name>/docs/context/...`. A project created before Dec 2026 has `<name>/docs/training/` instead:
                      read whichever exists, and never rename it unasked.

---

## Creating Projects

There are several ways to create projects (aka systems, microservices), each named for where you start, as in Docs
"Building from Requirements" (Where you start). Refer to them by these names, never by number.

**KEY DISTINCTION:**
- `genai-logic create` - Creates infrastructure only (API, UI, models) - **NO business logic rules**
- `genai-logic genai` - ⛔ RETIRED (command removed), see Retired: genai-logic genai, below

### From an Existing Database (infrastructure only)

If you have a database reference, I can create a project from it. (Sample databases are in `samples/dbs`). 

```bash
genai-logic create  --project_name=nw --db_url=sqlite:///samples/dbs/nw.sqlite
```

**Important:** This creates the project structure, API, Admin App, and database models, but **NO business logic rules**.

**To add logic:** if the user has requirements, use From Requirements below, created from this database (it runs
"implement reqs", whose Phase 1 adds only what the database lacks). Logic goes in `logic/logic_discovery/`, never
`logic/declare_logic.py` (a stub).

### Retired: genai-logic genai (command removed)

The `genai-logic genai` family (genai, genai-utils, genai-logic, genai-graphics, genai-add-app, genai-iterate) no longer exists. `genai-create` prints a "retired - use your IDE coding assistant" message and exits. Do not try to run any of them; use From Requirements.

**Use From Requirements instead** for any domain project with database + business logic requirements.

### A Hand-Made Database (older route; prefer From Requirements)

If you provide a description but want to create the database manually:

1. I'll create a sqlite database from your description. I'll be sure to include foreign keys. The system works well with `id INTEGER PRIMARY KEY AUTOINCREMENT`.
2. Then, I'll use the `genai-logic create` command above.
3. If you have logic requirements, we can translate them together using `system/genai/learning_requests/logic_bank_api.prompt`.

### From Requirements (a new system from a prompt; formerly "Method 4")

**TRIGGER:** User provides a business domain prompt (multi-line description of tables, rules, constraints) — OR asks to start a new system with no prompt in hand yet (STEP 1 forks below).

**STAY IN THE MANAGER** — do NOT ask the user to open a new workspace. Execute everything here, prefixing all file paths with the project subdirectory.

**MANDATORY SEQUENCE:**

```
STEP 0: Strip `//`-prefixed lines before parsing the prompt as a spec.
   A line starting with `//` (optionally indented) is a comment FOR THE HUMAN READER —
   a note, an alternative, an aside — not part of the domain spec and not an instruction
   to execute. Read it for context (it may clarify intent), but do not implement it,
   ask about it, or treat it as a flagged-for-interview clause the way STEP 1b's
   "interview me..." phrasing is. Distinguish three things a prompt line can be:
     1. Domain spec (schema/rules/use-cases) → execute directly (STEP 2 onward)
     2. Explicit interview flag ("interview me to work out...") → STEP 1b, scoped
     3. `//` comment → read silently, do not act on it, do not mention needing to act
        on it, and do not carry it into project_creation_prompt.md as if it were part
        of the requested spec (STEP 5a copies the prompt verbatim including the comment
        line itself — that's fine, it's provenance of what was literally pasted — but
        the comment's CONTENT must not become a schema/rule decision on its own).
   Example: `// or, use an existing db: Create X from samples/dbs/basic_demo.sqlite.`
   documents an alternative path for a human deciding how to invoke this prompt — it is
   not an instruction to create the project from that database instead of the one
   actually specified in the executable lines below it.

STEP 1: Ask user for project name if not provided (short, snake_case, e.g. allo_dept_gl)

   🗣️ FORK — no prompt provided yet:
   If the user hasn't supplied a prompt (file, paste, or path), ask: "Do you have a
   domain prompt, or would you like to discuss the system and I'll draft one with
   you?" (AI-as-BA)
   - Prompt in hand, fully specified → proceed exactly as today (STEP 2 onward, unchanged).
   - Prompt in hand, but it explicitly asks for an interview on part of it → go to
     STEP 1b (partial interview) BEFORE STEP 2. See below.
   - "Discuss" (no prompt at all) → go to STEP 1a BEFORE STEP 2. Do not create the
     project yet — the interview happens first, in this same Manager conversation,
     with no project directory required (there's no CE to load until the project
     exists, and none is needed yet: the checklist below is self-contained).

QUESTIONS SETTING — how much to ask before building (decided Dec 2026):
   - "full speed ahead" (the default; the behavior before this setting existed): build without asking, list every guess
     in ad-libs.md, and end the closing message by offering to walk the user through the guesses.
   - "key decisions": before building, ask only about guesses that would shape the system, a few questions at most,
     then build. Two kinds, and ask the process ones FIRST: what shapes the PROCESS (when a workflow starts and what
     starts it, what its states are, who decides, what a rejection does) and what shapes the TABLES (a lookup vs a text
     column, a link table, subtypes). Rule-level guesses are listed as usual. REAL CASE (analysis_tech_crm blind build,
     Dec 2026): it asked three table questions (people, contacts, deal type) and guessed "when does approval start",
     the guess the whole workflow hangs on, flagged 🔴 #1.
   - "interview": STEP 1a (no prompt), or STEP 1b for a clause the prompt flags.
   Which applies: the prompt's own words first ("don't ask me anything", "ask about key decisions", "interview me ...");
   else `questions:` in system/style-guide.yaml; else "full speed ahead". A create script says "full speed ahead"
   explicitly, so a diagnostic never waits on an answer whatever the Manager's setting.

STEP 1b: Partial interview (only when a supplied prompt explicitly asks for one)
   Trigger: the prompt is otherwise a complete, ready-to-execute spec (like STEP 2's
   default path), but contains an explicit instruction to interview on one part of
   it — phrasing like "interview me to work out...", "ask me about...", "let's
   discuss...", or similar, attached to a specific clause or sentence, not the whole
   prompt. This is distinct from STEP 1a: STEP 1a is triggered by the ABSENCE of a
   prompt; STEP 1b is triggered by an explicit instruction INSIDE a prompt that is
   otherwise complete. Do not conflate them — a prompt with a STEP 1b instruction is
   not "no prompt provided," and must not silently fall through to the unconditional
   "prompt in hand → proceed as today" branch above, which has no mechanism to honor
   an inline interview request and will default/guess instead (confirmed real failure,
   Aug 2026 — see the CE version-history entry for this STEP for the case that forced
   this fix).
   - Read the ENTIRE prompt first. Execute every clause that is NOT flagged for
     interview exactly as STEP 2 onward would — do not hold the whole project hostage
     to the flagged clause.
   - For each flagged clause, run a short, SCOPED interview using STEP 1a's mechanics
     (ask one topic at a time; constants → SysConfig column; lookup nouns → FK
     inventory; AI/judgment-call phrasing → Request Pattern flag; "different kinds
     of X" → type hierarchy) — but bounded to that clause's ambiguity, not the whole
     domain. Do not re-ask about clauses that were already fully specified elsewhere
     in the prompt.
   - When the flagged clause's interview feels complete, synthesize its resolved
     text and read it back for confirmation, same as STEP 1a — then treat the
     confirmed text as if it had been written into the original prompt at that
     point, and continue into STEP 2 with the now-complete, fully-specified prompt.
   - ⚠️ MERGE, NEVER SILENTLY OVERWRITE an already-fully-specified clause. The
     flagged clause's resolution is allowed to ADD new schema/rules and — when
     genuinely necessary — EXTEND an existing rule (e.g. add a new condition to a
     `where=` clause, add a new column an existing formula should also reference).
     It must NOT replace or invert the semantics of a rule the explicit part of the
     prompt already fully specified, even if the interview's answers technically
     imply a simpler-looking replacement. If resolving the flagged clause seems to
     require changing what an explicit clause DOES (not just adding to it), STOP —
     surface the conflict explicitly and ask the user to choose, the same way the
     interview surfaces any other ambiguity; do not resolve it unilaterally just
     because a plausible-looking fix is available.
     REAL FAILURE CASE (basic_demo_rfi, Aug 2026): the prompt's explicit Check
     Credit clause defined `Customer.balance = sum(Order.amount_total where
     date_shipped is null)` — i.e., shipping an order reduces balance (ship =
     settled). The flagged Returns clause's interview asked "should balance
     decrease on return?", the user said yes, and — correctly noticing that a
     shipped order was already excluded from balance under the existing formula,
     so a naive "decrease balance" action would be a no-op — the run silently
     changed the SUM's `where=` from `date_shipped is null` to `date_returned is
     null` to make the return case work. This fixed the flagged clause but broke
     the explicit one: shipping an order NO LONGER reduces balance at all now
     (only a return does), a behavior change the user never asked for and was
     never asked to confirm. The interview correctly identified a real conflict
     between the flagged clause and an explicit one, then resolved it by quietly
     discarding the explicit clause's behavior instead of surfacing the conflict.
     The two-path choice STEP 1a-style interviews already do (e.g. "keep the
     original formula and add a separate adjustment action" vs. "change the
     formula") must be presented to the user as a decision about the EXPLICIT
     clause's fate, not adjudicated silently in favor of whichever option is
     less code to write.
   - Write the scoped Q&A to `<name>/docs/requirements/<name>-transcript.md`, same file
     STEP 1a would use (the project does not exist yet during the interview: keep the Q&A, and write this file right
     after STEP 2 creates it) — if STEP 1a's full-domain interview never ran, this is the first
     and only transcript for the project; if it's layered on top of an already-interviewed
     project, append to the existing transcript rather than overwriting it. Format: read
     `.github/rfi_transcript_format.md` now, first time this file is written this session.
   - This can happen more than once per prompt if multiple clauses are separately
     flagged — run STEP 1b once per flagged clause, in the order they appear.

STEP 1a: Socratic interview (only when the user chose "discuss" above)
   Walk the same ground SCS step 4a-4d extracts from written text, but conversationally.
   Ask one topic at a time, not a wall of questions:
   - Constants: "Is there a rate, threshold, or date that's fixed policy rather than
     user data?" → becomes a SysConfig column.
   - FK inventory: "When you say <noun>, is that a lookup you'd want to browse or
     report on separately?" → becomes an integer FK, not a text code.
   - Request Pattern: if the user describes an AI/email/Kafka-driven decision or a
     judgment call (e.g. "pick the optimal supplier") — flag it for AI resolution,
     don't force it into a formula.
   - Type hierarchy: "Are there different kinds of <thing> that share most fields but
     differ in a few?" → becomes single-table inheritance.
   ⚠️ BATCH, NOT INCREMENTAL — do not alter any schema turn-by-turn as answers land.
      Accumulate understanding across the whole conversation first.
   When the interview feels complete, synthesize a real requirements.md-style
   narrative from it and read it back to the user for confirmation before treating
   it as the prompt. Once confirmed, this synthesized text IS the domain prompt —
   proceed to STEP 2, and it becomes the verbatim content STEP 5a writes to
   project_creation_prompt.md.
   ⛔ ALSO write the raw Q&A transcript to <name>/docs/requirements/<name>-transcript.md
      (the project does not exist yet during the interview: keep the Q&A, and write this file right after STEP 2 creates it)
      — once, at the end, after the interview is confirmed (not incrementally per turn).
      This is a companion record showing HOW the requirements were derived (which answer
      surfaced which rule) — do not skip it on the assumption that requirements.md alone
      suffices; a live run showed the transcript itself is something the user wants back.
      Format: read `.github/rfi_transcript_format.md` now, first time this file is
      written this session — do not freelance the format from memory.

   🚨 NAME-COLLISION GUARD — the ONLY collision that matters is the actual create
   target: `<name>/` at the Manager root. Before proceeding:
   - Check whether `<name>/` already exists at the Manager root (the exact path
     `genai-logic create --project-name=<name>` would write to).
   - If — and only if — `<name>/` already exists at the Manager root: do NOT reuse
     or overwrite it. Pick a distinct new name and confirm it with the user before
     STEP 2.
   - A directory of the same (or overlapping) name living under `samples/<name>*`
     is NOT a collision — different containing directory, never the create target.
     Do not rename or substitute the user's requested name just because a
     same-named `samples/` directory exists. Proceed with the user's exact name.
   - `samples/` is READ-ONLY REFERENCE CONTENT regardless. Never run
     `genai-logic create`, `rebuild-from-database`, or edit `models.py`/`logic/`
     inside any `samples/*` directory — even if its name matches the user's
     request. This rule protects `samples/`; it does NOT mean the user's
     requested name must be changed.

STEP 2: Create the nearly-empty project:
   source venv/bin/activate  # local Manager only — skip if venv/ does not exist (e.g. Codespaces/Docker, where genai-logic is pre-installed globally)
   genai-logic create --project-name=<name> --db_url=sqlite:///samples/dbs/starter.sqlite
   NOTE: a name that starts with basic_demo also gets the basic_demo tour files (tutor.md, a demo readme fetched from
   Docs), even from starter.sqlite. That is by design; the build's own summary then goes in readme_standard.md.
   ⚠️ If the prompt names a database ("Create <name> from samples/dbs/basic_demo.sqlite"), use THAT database in
      --db_url instead of starter.sqlite; STEP 4's "implement reqs" then adds only what it lacks (eg a notes column).
   (Manager convention: use shared Manager venv; do NOT create a per-project `.venv` unless user explicitly asks)
   ⚠️ If `<name>/` already exists, STOP and ask the user before overwriting —
      do not silently proceed into an existing directory.

STEP 3: Read these files SILENTLY (internalize — do NOT display):
   <name>/.github/copilot-instructions.md          ← project CE (full subsystem workflow)
   <name>/docs/context/implement_requirements.md       ← the core: workflow, assessment, ad-libs format (its reference
                                                         parts, implement_requirements_reference.md, are read by part later)
   <name>/docs/context/logic_bank_api.md            ← rule API reference: NOT now; read it at Write the rules, as the
                                                      project CE says (~180 KB)
   <name>/docs/context/logic_bank_patterns.md       ← implementation patterns: NOT now; when Phase 2 needs a pattern
   <name>/docs/context/RequestObjectPattern.md      ← integration services: NOT now; only for a Request Pattern

BUILD STEPS: report on the build in the step names of the project CE's "Build Steps: the Shared Vocabulary" section
(Where you start, Ask about the decisions that shape it, Data model, Write the rules, ...): as you work, in the hand-off,
and in project_creation_report.md. They are the language the user and the AI use to discuss what happened.

STEP 4: Save the prompt as a requirements set, then run "implement reqs" on it. One build route for new and existing
        projects: every lesson in the project CE's Executable Requirements (the pattern scan, existing rule first, task
        guards, "Why not rules", STEP 8) applies to a new system too.
        4a. Copy the domain prompt VERBATIM to <name>/docs/requirements/<name>/requirements.md (`//` lines included: STEP 0
            applies to them as before). After a STEP 1a/1b interview: requirements_as_given.md keeps the prompt verbatim, and
            requirements.md holds it with the confirmed answers merged in. "implement reqs" STEP 1 keeps requirements_as_given.md if it restructures the file.
        4b. Run the project CE's "implement reqs <name>" in full, STEPs 1-8, prefixing paths with <name>/. A new domain
            (models.py holds only SysConfig) is covered by its Phase 1: System Creation Services steps 4a-4e, 6 and 7
            (constants to SysConfig, FK inventory, Request Pattern, subtypes, DDL, rebuild-from-database, seed).
        4c. Questions follow the QUESTIONS SETTING (STEP 1): with "full speed ahead", ask nothing and list every guess.
        ⛔ DO NOT run `genai-logic create` again: the project exists from STEP 2.
        ⛔ `<name>/logic/declare_logic.py` is a generated stub, NOT the logic target. Use-case logic goes ONLY in
           `logic/logic_discovery/...` (REAL CASE, Codespaces Aug 2026: rules found in declare_logic.py were taken as the
           finished build, the discovery file was never written, and the rules did not load).
        OLD ROUTE, kept while the new one proves itself: if the user says "use System Creation Services", implement the
        prompt with the project CE's System Creation Services workflow as before, and say so in ad-libs.md.
        WHY (Dec 2026): trials of the same prompts by both routes (the Analysis.tech CRM, basic_demo_new_db, emp_types)
        came out no worse on "implement reqs", and better on its checks (task guards, Patterns recognized, Feature lines
        written with each logic file); the emp_types build became the demo_emp_types sample.

⚠️ CRITICAL PATH RULE — all file operations use the subdirectory as root:
   - File reads/writes:  <name>/database/db.sqlite,  <name>/logic/logic_discovery/...
   - sqlite3 commands:   sqlite3 <name>/database/db.sqlite "..."
   - genai-logic commands: cd <name> && genai-logic rebuild-from-database ...
                           then cd back to Manager root

STEP 5: ⛔ MANDATORY PROVENANCE — before telling the user the project is done:
   a. Copy the full originating prompt file VERBATIM (byte-for-byte, no paraphrase,
      no excerpting) to <name>/docs/requirements/project_creation_prompt.md — this
      is the durable record of what was actually requested; the source file (e.g.
      samples/prompts/<name>.prompt.md) may later be edited or deleted, so
      referencing its path alone is not sufficient provenance.
      FORMAT: one line naming the source, then the text inside a ```text fence:
          Copied verbatim from samples/prompts/<name>.prompt:

          ```text
          <the prompt, byte-for-byte>
          ```
      The fence keeps it verbatim AND readable: without it, Markdown Preview joins lines that have no blank line
      between them, and renders indented lines as code. (If the prompt itself contains ``` lines, use a ~~~~ fence.)
      NOTE: `genai-logic create` (STEP 2) already writes this file itself — an
      inferred one-liner if no real prompt exists yet. STEP 5a here OVERWRITES it
      with the real prompt, verbatim — do not skip this step just because the file
      already exists from STEP 2.
   b. Fill in <name>/docs/requirements/project_creation_report.md. `genai-logic create` (STEP 2) wrote it with a
      "## Build" section: the Create a system chart and one heading per build step, each saying "not run yet". Replace
      each step's text in place (what happened, in a few lines: source path, date, model, commands, schema decisions,
      counts), and highlight the path in the chart, as the project CE's "Build Steps: the Shared Vocabulary" says.
      Never append a second build section at the end. May reference project_creation_prompt.md instead of
      re-explaining what was asked.
   NOTE: "implement reqs" (STEP 4) already wrote docs/requirements/<name>/ad-libs.md (with its "Patterns recognized"
   table), the README TL;DR and any walkthrough. Check that each exists; do not write second copies. Only (a), (b), (d)
   are new here.
   c. Check (do not write) <name>/docs/requirements/<name>/ad-libs.md, which "implement reqs" wrote: every assumption
      or guess beyond the prompt, in the format of docs/context/implement_requirements.md, INCLUDING its "Patterns
      recognized" table (each pattern from docs/context/logic_patterns.md the build applied, with the phrase that
      matched; or "None"). A pattern mentioned only among the FYIs is not enough. If it is missing, write it there,
      never a second copy at docs/requirements/ad-libs.md.
   Do NOT skip (a) even if per-use-case docs/requirements/<use_case>/requirements.md
   excerpts already exist (STEP 4) — those are partial, per-rule-file excerpts;
   project_creation_prompt.md is the complete original text, preserved once at the
   project root.

   c2. Write the readme's TL;DR (the `<blockquote>` at the top): the landing page and the Requirements
      Traceability Report both read it. Run the project CE's "README TL;DR" step (in its implement-reqs
      STEP 7): it replaces "**What it is:**" with 2-4 plain sentences on what THIS system does (grounded
      in the tables and Rule.* calls just built, not the prompt's wording), adds the key image, and
      removes the `TLDR_GENERATED` marker. Only a TL;DR that still carries the marker is touched: a
      sample's or demo's readme fetched from Docs has its own TL;DR and no marker, so leave it as is.

   c3. Tasks or timers built (a sys_task_ table, or a timer in timers/)? Run the project CE's "WALKTHROUGH" step
      (in its implement-reqs STEP 7): docs/requirements/<process>/walkthrough.md, who logs in, what they do and
      what they see, checked against the running server and linked from the TL;DR.

   d. Append a "CE/Context Files Read" list to project_creation_report.md — a
      lightweight self-report of which CE and context files this run actually
      loaded, in order, with the FULL PATH of each and its `version:` line (as "show ce info" reports; "no version
      line" if it has none), and approximate size (e.g. "docs/context/logic_bank_api.md
      — read at STEP 4, ~15 KB"). This is a log of files ALREADY READ during this
      run — do not open, re-open, or measure any file specifically to produce this
      list; that would add exactly the reading overhead this is meant to make
      visible, not new overhead of its own. If you don't already know a file's
      approximate size from having read it, omit the size rather than checking.
      Purpose: diagnosing excessive CE-reading cost across runs (e.g. comparing
      whether a small build triggered the same full context file set as a large
      one) — not a token/cost/time metric, which this assistant has no reliable
      access to; do not estimate or invent those numbers.

STEP 6: Start the server YOURSELF to confirm it runs — do NOT tell the user to press F5 here. (If the build's
   *Smoke-test the rules* step already ran the server and checked it, after the last change, that run covers this
   step: say so, and skip the restart.)
   Run (from Manager root): cd <name> && python api_logic_server_run.py &
   Confirm via curl/logs that it started cleanly, then stop it.
   ⚠️ WHY NOT F5: VS Code caches the last-used debug config per workspace. In a fresh
   Codespace, bare F5 can silently resolve to a stale/wrong target instead of prompting
   for the project name — confusing for a first-time user with nothing to compare against.
   (Confirmed live, Aug 2026: F5 skipped the runProjectName prompt in Codespaces; explicitly
   picking "API Logic Server Run..." via Cmd/Ctrl+Shift+P → "Debug: Select and Start
   Debugging" worked immediately and fixed F5 for the rest of that session.) Verifying via
   a plain run sidesteps this entirely — no debug-config resolution involved.
   Then tell the user:
   "Your project is in <name>/. To work on it further, open it as a workspace. To run it
   with the debugger (breakpoints, step-through), press F5 and enter <name>. If F5 does not
   ask for it, use Cmd/Ctrl+Shift+P → 'Debug: Select and Start Debugging' → 'API Logic Server Run...'."
```

**✅ What this achieves:** User gives you a prompt → you create, scaffold, and implement the full system without them ever switching workspaces.

**❌ FORBIDDEN:**
- Asking user to open the project first
- Using file paths without the `<name>/` prefix
- Running `genai-logic rebuild-from-database` from Manager root (must cd into project)

## Working Together

When you ask "what should I do now?" or similar:

1. **I'll recommend starting with basic_demo** using the command above
2. **I'll use CLI commands** (genai-logic) not Docker scripts for project creation
3. **I'll point you to sample databases** in `samples/dbs/` for examples
4. **I'll show you GenAI examples** in `system/genai/examples/` for AI-generated projects
5. **We'll follow the 20-minute workflow** described in the main README

## Available Databases
- `basic_demo` - Best for first-time users
- `starter.sqlite` - One `sys_config` table (global settings row); use for new domain projects — no schema contamination, and introduces the sys_config pattern for runtime-configurable rates/limits
- `nw.sqlite` - Northwind sample
- `chinook.sqlite` - Music store sample  
- `classicmodels.sqlite` - Classic car models sample

