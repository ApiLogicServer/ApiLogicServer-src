from pathlib import Path
from collections import Counter, OrderedDict, defaultdict
from urllib.parse import quote
import datetime
import html
import os
import hashlib
import ast
import difflib
import re
import shutil
import subprocess
import sys
import click

"""
Requirements Traceability Report (generator: behave_logic_report.py) - a governance exhibit, generated as one markdown file.

Sections, in the order an auditor reads them (each is an H2, so each shows in a TOC):

    1. Requirements Coverage            forward (requirement -> rules/handlers/grants -> tests) and
                                        backward (implementation, tests -> requirement); coverage
                                        summary, matrix, rule coverage by tests, per-requirement detail,
                                        logic diagrams (hide/show) when generated
    2. Data Model                       db diagram (yours, or generated) + derived columns
    3. Security (RBAC)                  roles x CRUD, and row-level grants
    4. Messages and APIs                topics in/out, API endpoints, message shapes
    5. Tests and Results                Behave scenarios, pass/fail, and the logic each one exercised

Sections 1-4 are STATIC: they are derived from the project's files (AST / text), so they
work with no tests defined and no server running.  Section 6 is the original report -
test/behave/behave.log combined with the per-scenario logic logs.

Db diagram convention (you own it if you drew it):
    docs/db_diagram.png|svg|jpg      -> embedded as-is
    otherwise                        -> generated from docs/db.dbml (graphviz 'dot'),
                                        written to reports/db_diagram.generated.svg
                                        (never overwrites yours)

Tips
* use 2 spaces (at end) for newline
* for tab: & emsp;

Changelog:
  2.46 - "Rules seen": a constraint counts as seen when its table's constraint fires, and the table is read from the
         log line itself. The engine continues a long rule list under '[...]', which had been taken as the table name,
         so basic_demo_process showed 16 fulfillment-task guards as never seen although its tests fire them.
  2.45 - Model aliases in logic files are resolved: `Task = models.SysTaskOrderApproval` at the top of a file, then
         `Rule.formula(derive=Task.respond_by, ...)`, is read as SysTaskOrderApproval.respond_by. The report matched rules
         to the engine's log by the class name as written, so an aliased file showed its rules as never run (17 of 50 in
         a basic_demo_process rebuild, 49 of 50 without aliases) while the Executive Summary stayed ✅. Aliases are plain
         Python and the AI writes them, so the report understands them rather than the CE forbidding them (_logic_src).
  2.44 - Logic log rows are shortened in the report: an update shows its changed columns (old --> new), an insert its
         non-empty columns, then how many were left out; the full rows stay in logs/. A 150-column legacy table made
         a 7 MB report, almost all of it unchanged columns.
         A requirement's Feature: line must start the line: a note saying 'No `Feature:` line' was read as a feature,
         so a data section was reported as an unimplemented requirement.
  2.43 - The logic diagram how-to gives the project's own generator, run from the project root
         (python docs/generators/logic_diagram_gv.py --each); it was a Manager tool (Dec 20 2026).
  2.42 - Modernization: like-for-like code counts. Legacy code lines are split into data model (entities, mapped
         classes, DDL) and other code; code written also shows the total without tests and test data, and without
         models. Read alone, 'legacy N' next to a total that includes the tests made the new system look larger.
  2.41 - Subtitle: 'rules, not code: declarations you can read, enforced on every update' as its own sentence (Val, Dec 15 2026).
  2.40 - A requirement folder's context-free excerpt merges into the full prompt's block of the same name (no
         duplicate rows); a helper subfolder (place_order/ai_requests/) no longer makes its parent a process.
         'files changed since the last run' skips framework files (system/ folders, auto_discovery.py), which product
         upgrades refresh: a sample upgraded after its test run no longer shows ⚠ for them.
  2.39 - Subtitle: generated from the running system, so it cannot drift; each requirement traced to rules you can
         read and trust are enforced on every update, and to the tests that prove it (Val, Dec 15 2026).
  2.38 - Drift check by content, not file times: .rtr_state.json records each requirement's and its logic's hash;
         a requirement is flagged when its text changed and its logic did not (a build writes requirements.md
         after the logic, so times flagged every fresh build).
  2.38 - A requirement directly in a process folder (one that also holds use-case folders) shows Process = that
         folder, Use case = '-' (it showed the process as a use case). Requirements files may sit under docs/requirements/<process>/.
         A requirement named only by its folder is shown humanized (order_payment -> Order Payment).
  2.37 - 'transmittal' command: the report as one dated HTML file to send (<project>-RTR-<date>.html in
         docs/requirements/transmittal): images embedded, project files shown by name, formats itself in any browser.
  2.36 - The title names the report (RTR), so the outline shows it; the Traceability matrix says it is the RTM auditors expect.
  2.35 - Data Model gets '### Ontology and Lineage' (after Derived columns): links docs/ontology/ (ontology_gv.py), or says how to create it,
         then a heads-up on OpenLineage export for data catalogs (text: ontology, lineage-note).
  2.35 - At a Glance opens with an 'Executive Summary' ### heading (the verdict and its table), so the outline lists it.
  2.35 - Two-column tables have a header (Item | Status, Item | Value), not an empty first row.
  2.35 - At a Glance 'Rule coverage': N of M rules ran in tests, naming the requirements of those that did not (not
         their code). A Kafka publish (kafka_producer logs it on the row) now counts as its send_row_to_kafka event ran.
  2.34 - The subtitle says why the report cannot drift (shown above the TL;DR again). At a Glance flags a requirement
         whose requirements.md was edited after the logic files that implement it (the rules may no longer match it).
  2.33 - Exec pass on the top of the report: At a Glance names the rules not shown running and counts the AI's
         judgment calls (ad-libs 🔴 / 🟡, linked); the verdict line no longer repeats in the table; the cover text moves
         into the Background fold (and the subtitle is dropped under a TL;DR); the flow diagram leaves out topics the system
         both publishes and consumes, and names reads by purpose (Dashboard: /dashboard, /chart_graphics/…); no '(s)'.
  2.33 - the creation prompt copy may be inside a fenced block (Manager CE 2.54): About this project reads only the copy
  2.32 - Rule.required (LogicBank 1.36.00) reads "<Class>: required <columns> [any of ...] [when ...]", a declarative
         constraint, matched in the engine's log like a constraint. RuleExtension rules are listed (they were left out):
         keep_old_if_empty ("<Class>: keep old if empty: <columns>") and copy_row, declarative (extension).
  2.31 - 🚨 Uncalled logic: a logic_discovery file with no Rule.* call that nothing but tests imports never runs in the
         system (a modernization trial built a 1,100-line service only a unit test called). The verdict says so, At a
         Glance and the Modernization Report show the files, and the verdict is never ✅ while there is one. A requirement
         implemented only in such a file counts as not implemented.
  2.30 - Modernization Report diagnostics (Dec 2026, from a trial where nothing showed that extraction.md had not been
         followed): "Built" adds the logic code lines (in rule declarations, and in functions, events and services),
         since one large service counted as one item; each requirement is credited only the rules whose comment cites it (when the comments
         cite requirement ids), not every rule in the file; new rows: Package check (the files extraction.md names,
         the relationships table, extraction_log.md), Extraction log, Build log, Overlay, Why not rules.
  2.29 - project_summary.py (the Admin App home page's summary, from create) is a scaffold file, not untraced code.
         A blank line after the About block.
  2.28 - Exec-friendly (Dec 2026): the readme's TL;DR (its "What it is" and "How it's created" paragraphs and its key
         image, from the first <blockquote> in readme.md) opens the report; At a Glance adds a Mermaid diagram of what
         flows in and out (the Messages and APIs rows, drawn); detail for the team is folded: the traceability matrix,
         rule coverage, derived columns, and the scenarios with their logic logs (left open if a scenario failed).
  2.27 - Rule coverage counts Rule.state (matched on the row's {State <column>: ...} log line, which the engine writes for
         each change), and events whose function is in a module (kafka_producer.send_row_to_kafka).
  2.26 - A formula with when_condition (LogicBank >= 1.35.02) reads "<col> = <expr> set on <condition>"; an event's
         when_condition shows as [when ...] (was: only if_condition, as [if ...]). A condition named by a variable
         (approving = lambda row: ...) is shown as its lambda.
  2.25 - State diagrams read Rule.state (LogicBank >= 1.35.00): the column, and the transitions - a list in the rule, or
         the rows of its transitions table, read from the project's database (database/db.sqlite). Edges are labeled
         with the action and its routing condition; a transition with no action is a direct move. The dict convention
         of 2.24 is still read for builds without Rule.state.
  2.24 - State diagrams: a Mermaid state diagram for each state column (eg Order.fulfillment_status), under the requirement
         whose logic file defines its states. States and moves are read from the logic (a dict of state -> next states,
         and of action -> (from states, to state)); actions and their cross-state conditions from the form definitions
         (ui/admin/admin.yaml actions: show_when). A state that no requirement covers (only on a form, or in an untraced
         file) becomes an honorary requirement, named for its column.
  2.23 - Modernization Report: note that lines compare code, not capability (generated parts cost no lines and
         usually do more than the legacy code they replace)
  2.22 - Modernization Report: code written counts code lines (no blank lines, comments or docstrings), and the
         legacy read adds its code lines when the legacy source is found from the inventory's citation base
  2.21 - Modernization Report: code written leaves out files from the prototype overlays too (eg logic/procedural/,
         the A/B example a demo_eai or basic_demo project gets), not only prototypes/base
  2.20 - Modernization Report: extraction time and tokens also read from a metrics table laid out across (labels in
         the header row, values below), as the extraction writes it (showed only the labels before)
  2.19 - Modernization Report, a separate file beside this one, also written alone by the command `modernization`
         (a record of every modernization, with or without this report) (projects built from a modernization package: a docs/requirements/<process>/
         code_inventory.md). Per process: dates, versions, the legacy code read (files, lines, the share of the system
         the extraction states), requirements and the patterns named, the ad-lib decisions, what was built (rules by
         kind, the rules share), the non-scaffold code by area (files that differ from the installed scaffold), tests,
         and time and tokens. Plus a per-requirement table of rules and events. A modernization trial came out as a
         procedure with no declarative rules, and the numbers that show it were spread over six files.
  2.18 - Processes: logic folders may have three levels, logic_discovery/<process>/<use case>/<requirement>.py (project CE
        3.77, the Versata method: process > use case > requirement > rule). The first folder is the process and the second the
        use case; with two levels (logic_discovery/place_order/check_credit.py) the folder is the use case, as before. A
        Process column, a Processes line in the coverage summary and "Process:" in each requirement's detail appear only
        when some logic file is three levels deep.
  2.17 - Uses: a requirement can rely on a rule another requirement defines, by its name (LogicBank 1.34.06: a derivation
        is <Table>.<column>; a constraint or event <Table>.<name=>). 'Uses: Customer.credit_limit_check' lists that rule with
        the requirement (marked "used from §1 ...") and counts it as implemented. A name no rule has is reported, with the
        closest names. A requirement met entirely by rules other requirements define is shown as "covered by
        existing rules" (information, not a gap). Prompt headings without a keyword or colon ('On Placing Orders, Check
        Credit') are recognized; two with the same name are told apart by their context. A logic file is matched to the
        requirement whose text its docstring holds (before its file name), and its Uses: lines count too - so a
        placeholder logic file for a covered requirement links to it, not to a same-named file's requirement.
  2.16 - Framework files are not reported as "not traced to a requirement": rules in logic_discovery/system/ (e.g. the
        stamping handler, turned on by a requirement) and add-auth's api_discovery/authentication_expose_api_models.py.
  2.15 - A helper is traced to the requirement that uses it. A logic file that a requirement's implementing file imports
        (check_credit.py importing place_order/ai_requests/supplier_selection.py) belongs to that requirement: it appears under
        "Implemented by", its rules count and are listed with the requirement, and it is no longer reported as untraced.
        Read from the import statements, so nothing is guessed from folder or file names.
  2.14 - Use case level, and requirements that are not Gherkin. The hierarchy is [Process >] Use case > Requirement > Test;
        the process level is not generated and every level is optional. A requirement can be written as a block of the
        original prompt ("On Placing Orders:" then "Requirement Check Credit:" / "Requirement: App Integration:"), not only as a
        numbered section with a Feature line; before, such a file counted as one requirement named for its folder. The use case is
        the logic folder that implements the requirement (logic_discovery/place_order/check_credit.py is use case Place Order),
        else the prompt's context phrase, else none; with none specified, the report is unchanged. Added a Use case column to the
        matrix, a Use cases row to the coverage summary, and a Use case line to each requirement's detail. A prompt-format
        requirement is matched to its logic file by name ("Check Credit" = check_credit.py).
  2.13 - The Security row of At a Glance names the authentication provider ("enabled (SQL provider)" or "(Keycloak
        provider)"), read from SECURITY_PROVIDER (environment, config/default.env, else config/config.py). With the Kafka
        row, it shows at a glance whether a run used containers (Keycloak, live Kafka) or ran degraded (SQL, simulated).
  2.12 - Messages and APIs now lists custom API methods (@jsonapi_rpc, served at /api/<Class>/<method>) and the EAI debug
        endpoints (register_consume_debug / register_queue_reset in the project's thin debug file); before, only
        @app.route functions were found, so a project whose API is a jsonapi_rpc class showed "0 HTTP endpoints". A use-case
        folder's requirements.md is no longer counted as another requirement when its Feature lines are already in a numbered
        section (demo_eai reported 8 requirements; there are 5). Found by the level 1 diagnostic (Oct 24 2026).
  2.11 - Run time. behave_run.py writes "Behave run time: N s" into the log and features/environment.py records each
        scenario's seconds (logs/scenario_times.json). The report shows the run's time in At a Glance, the Coverage
        summary and the Tests and Results line, and each scenario's time next to its result.
  2.10 - Skipped scenarios are reported as skipped (they were counted as passed): results are passed / failed /
        skipped, a requirement whose scenarios all skipped is flagged, and the verdict is a warning. Messages and
        APIs: a Kafka mode note above the table (simulated through /consume_debug, or live through a broker - read from the
        per-scenario record the steps write to logs/delivery_modes.json, else from KAFKA_SERVER), the "Tests mention it" column moved next to Name and marked "simulated" for Kafka channels in
        fallback mode, and a Kafka mode line in At a Glance.
  2.9 - Provenance section at the end: date, generator version, which text the report used (and its hash), when the
        tests last ran, source commit (if the project is in git), when the project was created, and the requirement files
        it read (with hashes).
  2.8 - At a Glance: a verdict line and scorecard right under the header (requirements, tests, last run, rules,
        security, messages), with a cue on what the status means. Template markers use a gear (> ⚙ generated:) so they
        are not mistaken for fold triangles.
  2.7 - Contents and the fixed ### / #### headings are in the template too, so every heading matches (and can be renamed
        with a title comment, or given an introduction).
  2.6 - The template mirrors the report from the top: title, subtitle, opening text, the Background fold written
        out, then each section. Generated parts show as visible '> ▶ generated:' lines. The opening text moved
        from above the title to under it.
  2.5 - The template is a skeleton of the report: same order, the report's own static text (including its folds) as
        <!-- text: name --> blocks, and <!-- generated: ... --> lines where generated content goes. Table notes
        are now a visible one-line cue plus a fold with the detail.
  2.4 - The script is requirements_traceability_report.py, writing docs/requirements/Requirements Traceability Report.md (was reports/; links are
        relative to the report's folder) and
        reading reports/Requirements Traceability Report Template.md. behave_logic_report.py remains as a
        shim that runs it, and the older Template / Intro file names are still read.
  2.3 - Renamed "Requirements Traceability Report" (first section: "Requirements Coverage"). The template file
        is now laid out like the report: '#' title with subtitle, '##' section headings as the markers, and
        <!-- title: New Name --> under a heading to rename a section.
  2.2 - Customizable text. reports/Behave Logic Report Template.md holds the introduction to each ##
        section (cover, background, requirements, data-model, security, messages, tests), marked
        <!-- section: name -->. A missing section uses the built-in text; an old-style
        "Behave Logic Report Intro.md" still works (as the cover). Only prose is customizable.
  2.1 - From a review of the 2.0 report.
        * Default intro file is reports/Behave Logic Report Intro.md (the identical "Intro micro.md" is gone).
        * Header states when the tests last ran, and warns if rules or tests changed after that run.
        * "Rules seen" counts against all rules; a rule the engine log cannot name is listed, not dropped.
        * Messages and APIs: "Tests mention it" column - no test naming a topic/endpoint means a passing
          scenario says nothing about that channel.
  2.0 - Rewrite of 1.1.
        * Sections that need no tests and no running server: requirements traceability (forward and
          backward, coverage summary, matrix, rule coverage by tests), data model (your
          docs/db_diagram.* or a generated graphviz diagram, plus derived columns), security (RBAC),
          messages and APIs.
        * Test results: pass/fail per scenario, read from behave.log; a failure is shown prominently
          (banner, red X, the assertion or traceback, skipped steps marked).
        * Logic log per scenario: every transaction, Rules Used as the union across them, in one
          hide/show block; scenarios that fired no rules get no empty box; the scaffold's
          about.feature is skipped.
        * Project summary (readme Summary/Overview, else the creation prompt), table of contents,
          hide/show how-tos for logic diagrams and for creating tests.
        * Runs from any folder (it changes to its own folder, as behave_run.py does).
  1.1 - behave.log combined with the per-scenario logic logs.

"""

__version__ = "2.46"

tab = "&emsp;"
behave_debug_info = " # "
wiki_data = []
debug_scenario = "XXGood Order Custom Service"

scenario_doc_strings = {}
""" dict of scenario_name, array of strings """

PLACEHOLDER_FEATURES = {"About Sample"}
""" the scaffold's about.feature - not a real test """

SKIP_FILES = {"auto_discovery.py", "__init__.py", "use_case.py"}
API_STUB_FILES = {"auto_discovery.py", "system.py", "new_service.py", "newer_service.py",
                  "mcp_discovery.py", "__init__.py", "authentication_expose_api_models.py",
                  "project_summary.py"}
""" api_discovery scaffold files - not project APIs (authentication_expose_api_models.py is written by add-auth;
    project_summary.py serves the Admin App home page) """

C_HEADER = "#3f6792"
C_ROW = "#f2f2f2"
C_DERIVED = "#dbe6f3"
C_GROUP_TINTS = ["#fdf3e0", "#e6f3ea", "#f0e6f5", "#e6eef8"]   # one per subtype group, cycled
C_GROUP_LABEL = "#7a5c00"
C_EDGE = "#9b9ca4"
C_CANVAS = "#fbfbfb"


# ======================================================================================
#  Test evidence (original report logic)
# ======================================================================================

def remove_trailer(line: str) -> str:
    """ remove everything after the ## """
    end_here = line.find("\t\t##")
    result = line[0:end_here]
    return result


ROW_LINE = re.compile(r'^(\s*\.*\w+\[[^\]]*\] \{[^}]*\} )(.*?)(\s{2}row: 0x.*)?$')
ROW_SHORTEN_ABOVE = 12          # columns: a row with more is shortened


def shorten_row_line(line: str) -> str:
    """ an engine row line, shortened for the report (2.44): an update keeps its changed columns (NAME:  [old-->] new),
        an insert its non-empty ones, then '(+N not shown)'. Rows of up to ROW_SHORTEN_ABOVE columns are left whole;
        the full line stays in logs/. """
    m = ROW_LINE.match(line)
    if not m:
        return line
    head, body = m.group(1), m.group(2)
    parts = re.split(r', (?=[A-Za-z_][A-Za-z0-9_]*: )', body)
    if len(parts) <= ROW_SHORTEN_ABOVE:
        return line
    if '{Insert' in head or 'ins_upd_dlt: ins' in (m.group(3) or ''):
        keep = [p for p in parts if not p.rstrip().endswith(': None')]
    else:
        keep = [p for p in parts if '-->' in p]
    left_out = len(parts) - len(keep)
    return head + ", ".join(keep) + (f"  (+{left_out} not shown)" if left_out else "")


def clean_rule_line(line: str) -> str:
    """ tidy an engine rule line: drop the where-lambda repr (' - <function ... at 0x1093>'),
        the python class repr, and the doubled 'Where where=' """
    line = re.sub(r'\s*-\s*<function .*? at 0x[0-9a-fA-F]+>', '', line)
    line = re.sub(r"<class 'database\.models\.(\w+)'>", r'\1', line)
    return line.replace("Where where=", "Where ")


def line_spacer():
    wiki_data.append("\n")
    wiki_data.append("&nbsp;")
    wiki_data.append("&nbsp;")
    wiki_data.append("\n")


def get_truncated_scenario_name(scenario_name: str) -> str:
    """ address max file length (chop at 26), illegal characters """
    scenario_trunc = scenario_name
    if scenario_trunc is not None and len(scenario_trunc) >= 26:
        scenario_trunc = scenario_name[0:25]
    scenario_trunc = f'{str(scenario_trunc).replace(" ", "_")}'
    return scenario_trunc


def log_sections(logic_lines: list) -> list:
    """ one section per transaction in a scenario's logic log: its rule lines (as printed by the
        engine under 'These Rules Fired') and where its logic log starts/ends. Transactions in
        which no rule fired are dropped. """
    sections = []
    i = 0
    while i < len(logic_lines):
        if "These Rules Fired" in logic_lines[i]:
            start_pos = i + 1
            end_pos = start_pos
            while end_pos < len(logic_lines):
                if 'Logic Phase:' in logic_lines[end_pos] and 'COMPLETE' in logic_lines[end_pos]:
                    break
                end_pos += 1
            rule_lines = [remove_trailer(l) for l in logic_lines[start_pos:end_pos]]
            rule_lines = [l for l in rule_lines if l.strip() and not l.startswith('Logic Phase:')]
            log_start = i - 1
            while log_start > 0:
                if 'Logic Phase:' in logic_lines[log_start] and 'ROW LOGIC' in logic_lines[log_start]:
                    if logic_lines[log_start - 1].strip():
                        log_start -= 1   # the scenario header line
                    break
                log_start -= 1
            if rule_lines:
                sections.append({"rules": rule_lines, "log": (log_start, i)})
            i = end_pos
        else:
            i += 1
    return sections


def rules_used(sections: list) -> OrderedDict:
    """ union of the rules fired across a scenario's transactions: owner -> [rule text], first-seen order """
    used = OrderedDict()
    for sec in sections:
        owner = None
        for line in sec["rules"]:
            if re.match(r'^\s+\d+\.', line):
                text = re.sub(r'^\s+\d+\.\s*', '', clean_rule_line(line)).rstrip()
                if text not in used.setdefault(owner, []):
                    used[owner].append(text)
            else:
                owner = line.strip()
    return used


def show_logic(scenario: str, logic_logs_dir: str):
    """ insert {logic_logs_dir}/scenario.log into wiki_data as a disclosure area:
        every transaction in the scenario (each 'These Rules Fired' section), with Rules Used
        as the union across them. A scenario that fired no rules gets no disclosure area. """
    scenario_trunc = get_truncated_scenario_name(scenario)
    logic_file_name_path = Path(f'{logic_logs_dir}/{scenario_trunc}.log')
    if not logic_file_name_path.is_file():
        wiki_data.append("_No logic log for this scenario: the test does not open one, so no rules are shown "
                         "for it (see \"How to add more tests\")._")
        return
    with open(logic_file_name_path, encoding='utf-8', errors='replace') as logic:
        logic_lines = logic.readlines()
    sections = log_sections(logic_lines)
    if not sections:
        wiki_data.append("_No rules fired in this scenario's logic log._")
        return   # nothing fired: no empty boxes
    used = rules_used(sections)

    plural = "transaction" if len(sections) == 1 else "transactions"
    wiki_data.append("<details markdown>")
    wiki_data.append(f"<summary>Rules exercised and logic log ({len(sections)} {plural})</summary>")
    line_spacer()
    if scenario_trunc in scenario_doc_strings:
        wiki_data.append(f'**Logic Doc** for scenario: {scenario}')
        wiki_data.append("   ")
        for each_doc_string_line in scenario_doc_strings[scenario_trunc]:
            wiki_data.append(each_doc_string_line[0: -1])
        line_spacer()
    wiki_data.append(f'**Rules Used** in Scenario: {scenario}')
    wiki_data.append("```")
    n = 0
    for owner, texts in used.items():
        wiki_data.append(f"  {owner}  ")
        for text in texts:
            n += 1
            wiki_data.append(f"    {n}. {text}  ")
    wiki_data.append("```")
    wiki_data.append(f'**Logic Log** in Scenario: {scenario} ({len(sections)} {plural})')
    wiki_data.append("```")
    for k, sec in enumerate(sections):
        if k:
            wiki_data.append("")
        start, end = sec["log"]
        for each_logic_log in logic_lines[start:end]:
            wiki_data.append(shorten_row_line(clean_rule_line(remove_trailer(each_logic_log))))
    wiki_data.append("```")
    wiki_data.append("</details>")


def get_docStrings(steps_dir: str):
    if not Path(steps_dir).is_dir():
        return
    steps_dir_files = os.listdir(steps_dir)
    indent = 4  # skip leading blanks
    for each_steps_dir_file in steps_dir_files:
        each_steps_dir_file_path = Path(steps_dir).joinpath(each_steps_dir_file)
        if each_steps_dir_file_path.is_file() and each_steps_dir_file_path.suffix == ".py":
            with open(each_steps_dir_file_path, encoding='utf-8') as f:
                step_code = f.readlines()
            for index, each_step_code_line in enumerate(step_code):
                if each_step_code_line.startswith('@when'):
                    comment_start = index + 2
                    if comment_start < len(step_code) and '"""' in step_code[comment_start]:
                        doc_string = []
                        if step_code[comment_start].count('"""') >= 2:
                            # one-line docstring: """text""" - opening and closing on the same line
                            one_line = step_code[comment_start].strip().strip('"').strip()
                            doc_string.append(one_line + '\n')
                            doc_string_line = comment_start
                        else:
                            doc_string_line = comment_start+1
                            while doc_string_line < len(step_code):
                                if '"""' in step_code[doc_string_line]:
                                    break
                                doc_string.append(step_code[doc_string_line][indent:])
                                doc_string_line += 1
                        scenario_line = doc_string_line+1
                        if scenario_line >= len(step_code):
                            continue
                        if 'scenario_name' not in step_code[scenario_line]:
                            print(f'\n** Warning - scenario_name not found '
                                  f'in file {str(each_steps_dir_file_path)}, '
                                  f'after line {scenario_line} -- skipped')
                        else:
                            scenario_code_line = step_code[scenario_line]
                            scenario_name_start = scenario_code_line.find("'") + 1
                            scenario_name_end = scenario_code_line[scenario_name_start+1:].find("'")
                            scenario_name = scenario_code_line[scenario_name_start:
                                scenario_name_end + scenario_name_start+1]
                            scenario_trunc = get_truncated_scenario_name(scenario_name)
                            scenario_doc_strings[scenario_trunc] = doc_string


def build_test_evidence(behave_log: str, scenario_logs: str) -> list:
    """ behave.log + per-scenario logic logs, as markdown lines: each scenario's steps (with its
        result), a failure shown prominently, then its rules exercised and logic log """
    global wiki_data
    wiki_data = []
    get_docStrings(steps_dir="features/steps")

    with open(behave_log, encoding='utf-8', errors='replace') as f:
        contents = f.read().splitlines()

    results = scenario_results(behave_log) or {}
    times = scenario_times(behave_log)
    skipping = False
    feature_name = None
    open_scenario = None   # scenario whose steps are being listed; its logic block follows when it ends
    failure = None         # None, 'assert' or 'trace': inside a failure message under a failing step

    def close_failure():
        nonlocal failure
        if failure == "trace":
            wiki_data.append("```")
        failure = None

    def close_scenario():
        nonlocal open_scenario
        close_failure()
        if open_scenario:
            wiki_data.append("")
            show_logic(scenario=open_scenario, logic_logs_dir=scenario_logs)
            open_scenario = None

    for line in contents:
        m = re.match(r'^Feature:\s*(.*?)(?:\s+#\s.*)?$', line)
        if m:
            close_scenario()
            feature_name = m.group(1).strip()
            skipping = feature_name in PLACEHOLDER_FEATURES   # the scaffold's about.feature is not a real test
            if not skipping:
                wiki_data += ["", "&nbsp;", "&nbsp;", "", f"### Feature: {feature_name}  "]
            continue
        if skipping:
            continue
        m = re.match(r'^  Scenario(?: Outline)?:\s*(.*?)(?:\s+#\s.*)?$', line)
        if m:
            close_scenario()
            name = m.group(1).strip()
            open_scenario = name
            mark = {"passed": " ✅", "failed": " ❌ FAILED", "skipped": " ⚠ SKIPPED"}.get(results.get((feature_name, name)), "")
            took = times.get(f"{feature_name} / {name}")
            if took is not None:
                mark += f" ({_secs(took)})"
            wiki_data += ["", "&nbsp;", "&nbsp;", "", f"#### Scenario: {name}{mark}",
                          f"{tab}  Scenario: {name}  "]
            continue
        m = re.match(r'^    (Given|When|Then|And|But) (.*?)(?:\s+#\s(.*))?$', line)
        if m:
            close_failure()
            skipped = (m.group(3) or "").strip() == "None"   # behave lists steps after a failure with no location
            wiki_data.append(f"{tab}{tab}    {m.group(1)} {m.group(2)}" + ("  _(skipped)_" if skipped else "") + "  ")
            continue
        if open_scenario and re.match(r'^\s{6,}\S', line):   # a failure message under a failing step
            text = line.strip()
            if failure is None:
                if text.startswith("Assertion Failed"):
                    failure = "assert"
                    wiki_data += ["", f"{tab}{tab}**❌ {text.split(':', 1)[0]}:** {text.split(':', 1)[1].strip()}  "]
                else:
                    failure = "trace"
                    wiki_data += ["", f"{tab}{tab}**❌ Error**", "", "```", line[6:]]
            elif failure == "trace":
                wiki_data.append(line[6:])
            else:
                wiki_data.append(f"{tab}{tab}{text}  ")
            continue
        if not line.strip():
            if failure == "trace":
                close_failure()
            continue
        close_scenario()   # the run's trailing lines ('completed at ...') follow the last scenario
        wiki_data.append(line + "  ")

    close_scenario()
    return wiki_data


# ======================================================================================
#  Static analysis helpers
# ======================================================================================

def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _model_aliases(tree) -> dict:
    """ module-level model aliases: {'Task': 'SysTaskOrderApproval'} from `Task = models.SysTaskOrderApproval` (2.45) """
    aliases = {}
    for node in getattr(tree, "body", []):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) \
                and isinstance(node.value, ast.Attribute) and isinstance(node.value.value, (ast.Name, ast.Attribute)) \
                and ast.unparse(node.value.value) in ("models", "database.models") \
                and node.targets[0].id != node.value.attr:
            aliases[node.targets[0].id] = node.value.attr
    return aliases


def _logic_src(path: Path) -> str:
    """ a logic file's source, with module-level model aliases replaced by the model class (2.45).
        Only code names change (not strings or comments, not attributes like x.Task), and no line moves, so line
        numbers and source segments stay right. """
    src = _read(path)
    try:
        aliases = _model_aliases(ast.parse(src))
    except SyntaxError:
        return src
    if not aliases:
        return src
    import io
    import tokenize
    edits = []                                  # (line, col, length, class)
    prev = None
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.NAME and tok.string in aliases and not (prev and prev.string == "."):
                edits.append((tok.start[0], tok.start[1], len(tok.string), aliases[tok.string]))
            if tok.type not in (tokenize.NL, tokenize.COMMENT):
                prev = tok
    except (tokenize.TokenError, IndentationError):
        return src
    lines = src.splitlines(True)
    for line, col, length, cls in sorted(edits, reverse=True):
        text = lines[line - 1]
        lines[line - 1] = text[:col] + cls + text[col + length:]
    return "".join(lines)


def _seg(src: str, node) -> str:
    return ast.get_source_segment(src, node) or ""


def _tidy(text: str) -> str:
    """ drop model prefixes, collapse whitespace """
    text = re.sub(r'\b(?:database\.)?models\.', '', text)
    return re.sub(r'\s+', ' ', text).strip()


def _body(src: str, node) -> str:
    """ lambda -> its body, minus 'row.' prefixes; anything else -> its source """
    if isinstance(node, ast.Lambda):
        text = _tidy(_seg(src, node.body))
    else:
        text = _tidy(_seg(src, node))
    return re.sub(r'\brow\.', '', text)


def _doc1(fn) -> str:
    """ first paragraph of a function's docstring, on one line """
    doc = ast.get_docstring(fn) if fn is not None else None
    if not doc:
        return ""
    para = doc.strip().split("\n\n")[0]
    return re.sub(r'\s+', ' ', para).strip()


def _cell(text: str) -> str:
    """ markdown table cell """
    return str(text).replace("|", "\\|").replace("\n", " ")


def _code(text: str) -> str:
    return f"`{_cell(text)}`" if text else ""


def _module_doc(path: Path) -> str:
    try:
        return ast.get_docstring(ast.parse(_read(path))) or ""
    except SyntaxError:
        return ""


def _first_line(text: str) -> str:
    for each in text.splitlines():
        if each.strip():
            return each.strip()
    return ""


def logic_files(root: Path) -> list:
    base = root / "logic" / "logic_discovery"
    if not base.is_dir():
        return []
    return sorted(p for p in base.rglob("*.py")
                  if p.name not in SKIP_FILES and "__pycache__" not in p.parts)


# ======================================================================================
#  Rules
# ======================================================================================

EVENT_RULES = {"early_row_event", "row_event", "commit_row_event", "after_flush_row_event"}
POSITIONAL = {"sum": ["derive", "as_sum_of", "where"],
              "count": ["derive", "as_count_of", "where"],
              "formula": ["derive", "as_expression"],
              "copy": ["derive", "from_parent"],
              "constraint": ["validate"],
              "commit_constraint": ["validate"],
              "required": ["on"]}


def extract_rules(path: Path, root: Path) -> list:
    """ every Rule.* / Allocate(...) call in a logic file, as plain text (no import of the project) """
    src = _logic_src(path)
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    functions = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name not in functions:
            functions[node.name] = node

    rules = []
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
    for call in sorted(calls, key=lambda n: (n.lineno, n.col_offset)):
        kind = None
        if isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) \
                and call.func.value.id == "Rule":
            kind = call.func.attr
        elif isinstance(call.func, ast.Name) and call.func.id == "Allocate":
            kind = "Allocate"
        elif isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name) \
                and call.func.value.id == "RuleExtension" and call.func.attr in ("keep_old_if_empty", "copy_row"):
            kind = call.func.attr                     # 2.32
        if kind is None:
            continue
        args = {}
        for i, each in enumerate(call.args):
            names = POSITIONAL.get(kind, [])
            if i < len(names):
                args[names[i]] = each
        for each in call.keywords:
            if each.arg:
                args[each.arg] = each.value

        def cls_of(node) -> str:
            return _tidy(_seg(src, node)) if node is not None else ""

        def when_text(node) -> str:
            """ 2.26: a when_condition as text; a variable (approving) is followed to its lambda """
            if isinstance(node, ast.Name):
                for each in ast.walk(tree):
                    if isinstance(each, ast.Assign) and isinstance(each.value, ast.Lambda) and \
                            any(isinstance(t, ast.Name) and t.id == node.id for t in each.targets):
                        node = each.value
                        break
            return re.sub(r'\blogic_row\.', '', _body(src, node))

        def calling_text(node):
            """ (name, docstring) of a calling= function """
            if node is None:
                return "", ""
            name = _tidy(_seg(src, node))
            if isinstance(node, ast.Name):
                return name, _doc1(functions.get(node.id))
            return name, ""

        rule = {"kind": kind, "file": _rel(path, root), "derive": None,
                "how": "declarative", "text": "", "desc": "", "line": call.lineno}
        derive = cls_of(args.get("derive"))
        if kind == "sum":
            where = args.get("where")
            rule["derive"] = derive
            rule["text"] = f"{derive} = sum({cls_of(args.get('as_sum_of'))})" + \
                           (f" where {_body(src, where)}" if where is not None else "")
        elif kind == "count":
            where = args.get("where")
            rule["derive"] = derive
            rule["text"] = f"{derive} = count({cls_of(args.get('as_count_of'))})" + \
                           (f" where {_body(src, where)}" if where is not None else "")
        elif kind == "copy":
            rule["derive"] = derive
            rule["text"] = f"{derive} = copy of {cls_of(args.get('from_parent'))}"
        elif kind == "formula":
            rule["derive"] = derive
            if "calling" in args:
                name, doc = calling_text(args["calling"])
                rule["how"] = "Python function"
                rule["text"] = f"{derive} = {name}()"
                rule["desc"] = doc or "(no docstring)"
            else:
                rule["text"] = f"{derive} = {_body(src, args.get('as_expression'))}"
            if args.get("when_condition") is not None:                    # 2.26: set on an event
                rule["text"] += f" set on {when_text(args['when_condition'])}"
        elif kind in ("constraint", "commit_constraint"):
            cls = cls_of(args.get("validate"))
            if "calling" in args:
                name, doc = calling_text(args["calling"])
                rule["how"] = "Python function"
                cond = f"{name}()"
                rule["desc"] = doc or "(no docstring)"
            else:
                cond = _body(src, args.get("as_condition"))
                msg = args.get("error_msg")
                if isinstance(msg, ast.Constant):
                    rule["desc"] = f"Error: {msg.value}"
            rule["text"] = f"{cls}: {cond}"
        elif kind == "required":                     # 2.32: Rule.required (LogicBank 1.36.00)
            cls = cls_of(args.get("on"))
            def names(node):
                return ", ".join(_tidy(_seg(src, e)).split(".")[-1] for e in getattr(node, "elts", [])) if node is not None else ""
            rule["text"] = f"{cls}: required {names(args.get('columns'))}".rstrip() + \
                           (f" any of {names(args.get('any_of')).replace(', ', ' or ')}" if args.get("any_of") is not None else "") + \
                           (f" [when {when_text(args['when'])}]" if args.get("when") is not None else "")
            msg = args.get("error_msg")
            rule["desc"] = f"Error: {msg.value}" if isinstance(msg, ast.Constant) else "Error names every empty column"
        elif kind == "keep_old_if_empty":            # 2.32: RuleExtension
            cls = cls_of(args.get("on"))
            def names(node):
                return ", ".join(_tidy(_seg(src, e)).split(".")[-1] for e in getattr(node, "elts", [])) if node is not None else ""
            rule["text"] = f"{cls}: keep old if empty: {names(args.get('columns'))}" + \
                           (f" (0 is empty: {names(args.get('zero_is_empty'))})" if args.get("zero_is_empty") is not None else "")
            rule["how"] = "declarative (extension)"
        elif kind == "copy_row":                     # 2.32: RuleExtension
            rule["text"] = f"copy {cls_of(args.get('copy_from'))} to {cls_of(args.get('copy_to'))}" + \
                           (f" when {_body(src, args['copy_when'])}" if args.get("copy_when") is not None else "")
            rule["how"] = "declarative (extension)"
        elif kind in EVENT_RULES:
            cls = cls_of(args.get("on_class"))
            name, doc = calling_text(args.get("calling"))
            rule["how"] = "event (Python)"
            cond = args.get("if_condition")
            when = args.get("when_condition")
            rule["text"] = f"{cls}.{kind} → {name}()" + \
                           (f" [if {_body(src, cond)}]" if cond is not None else "") + \
                           (f" [when {when_text(when)}]" if when is not None else "")
            rule["desc"] = doc or "(no docstring)"
            calling_node = args.get("calling")
            rule["call_src"] = _seg(src, call)   # the Rule.* call itself (may carry with_args={"topic": ...})
            rule["fn_src"] = _seg(src, functions[calling_node.id]) \
                if isinstance(calling_node, ast.Name) and calling_node.id in functions else ""
        elif kind.endswith("_all_classes"):
            name, doc = calling_text(args.get(kind) or args.get("calling"))
            rule["how"] = "event (Python)"
            rule["text"] = f"all classes.{kind.replace('_all_classes', '')} → {name}()"
            rule["desc"] = doc or "(no docstring)"
        elif kind == "Allocate":
            rule["text"] = (f"Allocate {cls_of(args.get('provider'))} to "
                            f"{cls_of(args.get('creating_allocation'))}"
                            f" (recipients: {cls_of(args.get('recipients'))})")
            allocator = args.get("while_calling_allocator")
            if allocator is not None:
                name, doc = calling_text(allocator)
                rule["text"] += f" using {name}()"
                rule["desc"] = doc
            rule["how"] = "declarative (Allocate)"
        else:
            rule["text"] = _tidy(_seg(src, call))[:140]
        rule["name"] = _rule_name(kind, args, rule)
        rules.append(rule)
    return rules


def _strip_module(text: str) -> str:
    """ 'models.Customer.balance' -> 'Customer.balance' """
    return text[len("models."):] if text.startswith("models.") else text


def _rule_name(kind: str, args: dict, rule: dict):
    """ the rule's name, as LogicBank 1.34.06 names it (<Table>.<name>): a derivation by its column; a constraint or
        event by its name=, else its calling function; None for a lambda. Requirements refer to rules by it (Uses:). """
    if rule.get("derive"):
        return _strip_module(rule["derive"])
    cls_node = args.get("validate") if kind in ("constraint", "commit_constraint") else \
        args.get("on") if kind in ("required", "keep_old_if_empty") else args.get("on_class")
    if cls_node is None or not isinstance(cls_node, (ast.Attribute, ast.Name)):
        return None
    cls = _strip_module(ast.unparse(cls_node))
    name = args.get("name")
    if isinstance(name, ast.Constant) and isinstance(name.value, str):
        return f"{cls}.{name.value}"
    calling = args.get("calling")
    if isinstance(calling, ast.Name):
        return f"{cls}.{calling.id}"
    if isinstance(calling, ast.Attribute):
        return f"{cls}.{calling.attr}"
    return None


def collect_rules(root: Path) -> list:
    """ every rule in every logic file """
    rules = []
    for each in logic_files(root):
        rules.extend(extract_rules(each, root))
    return rules


# ======================================================================================
#  Requirements -> implementation
# ======================================================================================

def _requirement_text(section: str) -> list:
    """ requirement body as clean lines: no front matter, comments or code-fence markers """
    lines = [l for l in section.splitlines() if not l.strip().startswith("```")]
    return _cap(_clean_markdown(lines), 25)[0]


CONTEXT_REQ_RE = re.compile(r'^\s*(?:On|When|For)\s+(.+?)\s*,\s*(?:Requirement|Use\s*case)\s*:?\s+([^.:]{1,60}?)\s*:\s*$', re.I)
CONTEXT_NAME_RE = re.compile(r'^\s*(?:On|When|For)\s+([^,]+?)\s*,\s*([A-Z][\w-]*(?:\s+[A-Z][\w-]*){0,5})\s*:?\s*$')
""" 'On Placing Orders, Check Credit' (no keyword, colon optional): the name must be capitalized words, so an ordinary
    sentence ('When the order ships, publish it') is not taken for a heading """
REQUIREMENT_RE = re.compile(r'^\s*(?:Requirement|Use\s*case)\s*(?::\s*([^.:]{1,60}?)\s*:?|\s+([^.:]{1,60}?)\s*:)\s*$', re.I)
CONTEXT_RE = re.compile(r'^\s*(?:On|When|For)\s+(.+?)\s*:\s*$', re.I)
HEADING_RE = re.compile(r'^\s*#{1,6}\s')


def _prompt_requirements(text: str) -> list:
    """ requirements written as blocks of the original prompt, not as Gherkin:

            On Placing Orders:                       <- context phrase: the use case
                Requirement Check Credit:            <- a requirement (also "Requirement: App Integration:")
                1. The Customer's balance ...
        or      On Placing Orders, Requirement Check Credit:

        returns [(use case phrase or None, requirement name, body lines, the heading line)]; a heading ends a block """
    found, context, current = [], None, None
    for line in text.splitlines():
        m = CONTEXT_REQ_RE.match(line) or CONTEXT_NAME_RE.match(line)
        if m:
            context = m.group(1)
            current = [context, m.group(2), [], line.strip()]
            found.append(current)
            continue
        m = REQUIREMENT_RE.match(line)
        if m:
            current = [context, m.group(1) or m.group(2), [], line.strip()]
            found.append(current)
            continue
        m = CONTEXT_RE.match(line)
        if m:
            context, current = m.group(1), None
            continue
        if HEADING_RE.match(line):
            current = None
            continue
        if current is not None:
            current[2].append(line)
    return [tuple(each) for each in found]


def _humanize(folder: str) -> str:
    """ 'place_order' -> 'Place Order' """
    return folder.replace("_", " ").strip().title()


def _levels_of(files: list):
    """ (process, use case) from the logic folders that hold the implementing file; both levels are optional:
            logic_discovery/order_to_cash/place_order/check_credit.py   -> ('Order To Cash', 'Place Order')
            logic_discovery/place_order/check_credit.py                 -> (None, 'Place Order')
            logic_discovery/check_credit.py, or anything under system/  -> (None, None) """
    for rel in files:
        parts = Path(rel).parts
        if "logic_discovery" in parts:
            i = parts.index("logic_discovery")
            folders = parts[i + 1:-1]
            if not folders or folders[0] == "system":
                continue
            if len(folders) >= 2:
                return _humanize(folders[0]), _humanize(folders[1])
            if _is_process_folder(Path(*parts[:i + 2])):      # a requirement directly in a process folder (2.38)
                return _humanize(folders[0]), None
            return None, _humanize(folders[0])
    return None, None


PROJECT_ROOT = {"path": None}
""" set by main: the project root, so a folder's contents can be checked """


def _is_process_folder(rel_folder: Path) -> bool:
    """ a folder of use-case folders is a process (process > use case > requirement): it holds a subfolder with logic """
    root = PROJECT_ROOT["path"]
    folder = (root / rel_folder) if root else rel_folder
    if not folder.is_dir():
        return False
    req_base = (root / "docs" / "requirements") if root else Path("docs/requirements")
    req_folders = {r.parent.name for r in req_base.rglob("requirements.md")} if req_base.is_dir() else set()   # not diagram-only folders
    # a subfolder is a use case when its requirements are filed under its name, or under one of its logic files' names;
    # a helper folder (eg place_order/ai_requests/) is not, so it does not make its parent a process (2.40)
    return any(sub.is_dir() and sub.name != "__pycache__" and any(sub.glob("*.py"))
               and (sub.name in req_folders or any(py.stem in req_folders for py in sub.glob("*.py")))
               for sub in folder.iterdir())


def _use_case_of(files: list):
    """ the use case: the folder that holds the implementing file (see _levels_of) """
    return _levels_of(files)[1]


def _process_of(files: list):
    """ the process: the folder above the use case, when the logic is three levels deep (see _levels_of) """
    return _levels_of(files)[0]


USES_RE = re.compile(r'^\s*Uses:\s*(.+)$', re.M)


def _uses(text: str) -> list:
    """ rule names a requirement refers to: 'Uses: Customer.credit_limit_check (Check Credit)' -> ['Customer.credit_limit_check'];
        several per line (comma separated) or several lines """
    names = []
    for line in USES_RE.findall(text):
        for each in re.findall(r'\b([A-Za-z_]\w*\.[A-Za-z_]\w*)\b', re.sub(r'\([^)]*\)', '', line)):
            if each not in names:
                names.append(each)
    return names


def parse_requirements(root: Path) -> list:
    """ requirement items from docs/requirements/**/requirements.md:
        '## N. Title' sections (with Feature: lines); else blocks of the original prompt ('Requirement <name>:');
        else one item per use-case folder """
    items = OrderedDict()
    base = root / "docs" / "requirements"
    if not base.is_dir():
        return []
    for each in sorted(base.rglob("requirements.md")):
        text = _read(each)
        rel = _rel(each, root)
        heads = list(re.finditer(r'^##\s+(\d+)\.\s+(.+?)\s*$', text, re.M))
        if heads:
            for i, m in enumerate(heads):
                end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
                section = text[m.end():end]
                key = (int(m.group(1)), m.group(2))
                item = items.setdefault(key, {"num": int(m.group(1)), "title": m.group(2),
                                              "features": set(), "sources": []})
                item["features"] |= {f.strip() for f in re.findall(r'^\s*Feature:\s*(.+)', section, re.M)}
                item["uses"] = list(dict.fromkeys(item.get("uses", []) + _uses(section)))
                if not item.get("text"):
                    item["text"] = _requirement_text(section)
                if rel not in item["sources"]:
                    item["sources"].append(rel)
            continue
        blocks = _prompt_requirements(text)
        if blocks:
            for pos, (context, name, body, heading) in enumerate(blocks):
                # keyed by context and name: 'On Placing Orders, Check Credit' and 'On Moving Orders..., Check Credit'
                # are two requirements, not one
                item = items.setdefault((None, _norm(context or ""), _norm(name)),
                                        {"num": None, "title": name, "features": set(), "sources": [],
                                         "use_case": None, "order": (0, 0), "folders": set()})
                item["folders"].add(each.parent.name)
                item.setdefault("headings", set()).add(heading)
                item["title"] = name                      # the spec's wording beats a folder name
                item["use_case"] = item.get("use_case") or context
                item["order"] = min(item["order"], (-len(blocks), pos)) if item["order"] != (0, 0) \
                    else (-len(blocks), pos)               # the file with most blocks (the spec) sets the order
                item["uses"] = list(dict.fromkeys(item.get("uses", []) + _uses("\n".join(body))))
                if not item.get("text"):
                    item["text"] = _requirement_text("\n".join(body))
                if rel not in item["sources"]:
                    item["sources"].append(rel)
            continue
        use_case = each.parent.name
        if use_case == root.name and any(o.parent != each.parent for o in base.rglob("requirements.md")):
            continue    # the whole requirements set (From Requirements STEP 4a), not one more requirement: its parts have folders
        item = items.setdefault((None, _norm(use_case)), {"num": None, "title": _humanize(use_case),
                                                          "features": set(), "sources": []})
        item["features"] |= {f.strip() for f in re.findall(r'^\s*Feature:\s*(.+)', text, re.M)}
        item["uses"] = list(dict.fromkeys(item.get("uses", []) + _uses(text)))
        if not item.get("text"):
            item["text"] = _requirement_text(text)
        item["sources"].append(rel)
    # A requirement folder's excerpt with no context ('Requirement Check Credit:') is the same requirement as the full
    # prompt's block of that name ('On Placing Orders: ... Requirement Check Credit:'): merge it, when there is exactly one (2.40)
    for key in [k for k in items if len(k) == 3 and k[1] == ""]:
        same = [k for k in items if len(k) == 3 and k[1] != "" and k[2] == key[2]]
        if len(same) == 1:
            excerpt, spec = items.pop(key), items[same[0]]
            spec["sources"] += [x for x in excerpt["sources"] if x not in spec["sources"]]
            spec["folders"] |= excerpt["folders"]
            spec["headings"] = spec.get("headings", set()) | excerpt.get("headings", set())
            spec["uses"] = list(dict.fromkeys(spec.get("uses", []) + excerpt.get("uses", [])))
    # A use-case folder's requirements.md is the verbatim excerpt that anchors its logic file; when its Feature lines are
    # all in a numbered section, it is the same requirement, not another one (it would be counted twice).
    numbered_features = set()
    for each in items.values():
        if each["num"] is not None:
            numbered_features |= each["features"]
    titles = {}
    for each in items.values():
        if each["num"] is None:
            titles.setdefault(_norm(each["title"]), []).append(each)
    for same in titles.values():          # two requirements with one name: tell them apart by their context
        if len(same) > 1:
            for each in same:
                if each.get("use_case"):
                    each["title"] = f"{each['title']} ({each['use_case']})"
    for each in items.values():
        if each["num"] is None and each["features"] and each["features"] <= numbered_features and each.get("uses"):
            for target in items.values():
                if target["num"] is not None and each["features"] & target["features"]:
                    target["uses"] = list(dict.fromkeys(target.get("uses", []) + each["uses"]))
    kept = [each for each in items.values()
            if not (each["num"] is None and each["features"] and each["features"] <= numbered_features)]
    return sorted(kept, key=lambda i: (i["num"] is None, i["num"] or 0, i.get("order", (0, 0)), i["title"]))


def implementation_files(root: Path) -> list:
    """ files that can implement a requirement """
    found = list(logic_files(root))
    for pattern in ("integration/kafka/kafka_*_discovery/*.py", "integration/*.py",
                    "api/api_discovery/*.py", "security/declare_security.py"):
        for each in sorted(root.glob(pattern)):
            if each.name not in SKIP_FILES and each.name not in API_STUB_FILES \
                    and "__pycache__" not in each.parts:
                found.append(each)
    unique = []
    for each in found:
        if each not in unique:
            unique.append(each)
    return unique


def _norm(name: str) -> str:
    """ 'Check Credit' and 'check_credit' compare equal """
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')


def parse_features(root: Path) -> dict:
    """ Feature name -> scenario count, from features/*.feature (placeholders excluded) """
    result = {}
    base = root / "test" / "api_logic_server_behave" / "features"
    if not base.is_dir():
        return result
    for each in sorted(base.glob("*.feature")):
        text = _read(each)
        m = re.search(r'^\s*Feature:\s*(.+)$', text, re.M)
        if not m:
            continue
        name = m.group(1).strip()
        if name in PLACEHOLDER_FEATURES:
            continue
        result[name] = len(re.findall(r'^\s*Scenario', text, re.M))
    return result


def _rule_row(r: dict, root: Path, report_dir: Path) -> str:
    where = f"[{Path(r['file']).name}]({_link(root / r['file'], report_dir)})"
    return f"| {_code(r['text'])} | {r['kind']} | {r['how']} | {_cell(r['desc'])} | {where} |"


def _artifact_rows(rel: str, root: Path, report_dir: Path, msg_rows: list) -> list:
    """ table rows for a matched file that has no Rule.* calls: handlers, endpoints, grants, modules """
    where = f"[{Path(rel).name}]({_link(root / rel, report_dir)})"
    rows = []
    if rel == "security/declare_security.py":
        for grant in security_summary(root):
            rows.append(f"| {_code(grant)} | grant | declarative |  | {where} |")
        return rows
    for m in (m for m in msg_rows if m["file"] == rel and m["handler"]):
        label = f"{m['channel']} {'in' if m['direction'] == 'in' else 'out'}: {m['name']}"
        rows.append(f"| {_code(label)} | {m['channel'].lower()} | handler (Python) | "
                    f"{_cell(m['desc'])} | {where} |")
    if not rows:
        first = _first_line(_module_doc(root / rel))
        rows.append(f"| {_code(Path(rel).name)} | module |  | {_cell(first)} | {where} |")
    return rows


def _diagram_blocks(stems: list, root: Path, report_dir: Path) -> list:
    """ hide/show blocks for scoped logic diagrams that already exist """
    out = []
    for stem in stems:
        svg = root / "docs" / "requirements" / stem / "logic_diagrams" / f"logic_diagram_{stem}.svg"
        if svg.is_file():
            img = f"![logic diagram: {stem}]({_link(svg, report_dir)})"
            # the numbers on the diagram's arrows are the numbered rules in logic_flow_<stem>.md:
            # show that list beside the diagram (same numbering), so the reader can match them
            flow = svg.parent.parent / f"logic_flow_{stem}.md"
            numbered = []
            if flow.is_file():
                numbered = [ln.strip().removesuffix("<br>") for ln in flow.read_text(encoding="utf-8").splitlines()
                            if re.match(r"\d+\. ", ln.strip())]
            if numbered:
                rules_html = "<br>\n".join(numbered)
                body = ["", '<table><tr valign="top">', '<td width="65%">', "", img, "", "</td>",
                        '<td width="35%">', "", "**Rules**", "", rules_html, "", "</td>", "</tr></table>"]
            else:
                body = ["", img]
            out += ["", "<details markdown>", f"<summary>Logic diagram: {stem}</summary>"] + body + ["", "</details>"]
    return out


TABLE_HEAD = ["| Rule / item | Type | Logic | Description | Where |", "|---|---|---|---|---|"]


def diagram_howto(root: Path, missing: bool) -> list:
    """ hide/show block: how to create (or refresh) the per-requirement logic diagrams, with this
        project's real command """
    title = "How to create the missing logic diagrams" if missing else "How to create or refresh the logic diagrams"
    return fill(TEXT.get("diagrams-howto", []), diagram_title=title, project=root.name, manager_clause="") + [""]


def scenario_results(behave_log: str):
    """ {(feature, scenario): 'passed' | 'failed' | 'skipped'} read from behave.log, or None if there is no run.
        Behave writes 'Assertion Failed: ...' or a Traceback under a failing step; a scenario with
        neither passed, unless some of its steps never ran (listed with no location, e.g. after
        context.scenario.skip()): that scenario is skipped. (The scaffold's placeholder feature is left out.) """
    log = Path(behave_log)
    if not log.is_file() or log.stat().st_size == 0:
        return None
    results, feature, current = OrderedDict(), None, None
    for line in _read(log).splitlines():
        m = re.match(r'^Feature:\s*(.*?)\s*(#.*)?$', line)
        if m:
            feature, current = m.group(1).strip(), None
            continue
        m = re.match(r'^\s+Scenario(?: Outline)?:\s*(.*?)\s*(#.*)?$', line)
        if m and feature not in PLACEHOLDER_FEATURES:
            current = (feature, m.group(1).strip())
            results[current] = "passed"
            continue
        if current and re.match(r'^\s+(Assertion Failed|Traceback \(most recent call last\))', line):
            results[current] = "failed"
        elif current and results[current] == "passed" \
                and re.match(r'^\s+(Given|When|Then|And|But)\s.*#\s*None\s*$', line):
            results[current] = "skipped"      # a step that never ran, and nothing failed
    return results or None


def _count(results, status: str):
    """ how many scenarios have this status (None when there is no test run) """
    return None if results is None else list(results.values()).count(status)


def _static_key(rule: dict):
    """ how to recognise a declared rule in the engine's log, or None if it cannot be matched """
    if rule["derive"]:
        return ("derive", rule["derive"])
    if rule["kind"] in ("constraint", "commit_constraint", "required"):
        return ("constraint", rule["text"].split(":")[0].strip())
    if rule["kind"] == "keep_old_if_empty":
        return ("event", rule["text"].split(":")[0].strip(), "keep_old_if_empty")
    if rule["kind"] == "state":
        m = re.search(r'column=(\w+\.\w+)', rule["text"])
        return ("state", m.group(1)) if m else None
    m = re.match(r'^(\w+)\.\w+ → (?:[\w.]*\.)?(\w+)\(\)', rule["text"])
    if m and rule["how"].startswith("event"):
        return ("event", m.group(1), m.group(2))
    return None


def _engine_keys(used: OrderedDict) -> set:
    """ the same keys, from the rules the engine reported firing in a scenario """
    keys = set()
    for owner, texts in used.items():
        for text in texts:
            m = re.match(r'^Derive (\w+\.\w+) as', text)
            if m:
                keys.add(("derive", m.group(1)))
                continue
            m = re.match(r'^\w*RowEvent (\w+)\.(\w+)\(\)', text)
            if m:
                keys.add(("event", m.group(1), m.group(2)))
                continue
            if text.startswith(("Constraint", "Required")):
                m = re.match(r'^(?:Constraint|Required)\s+(\w+)[.\s]', text)   # the log names the table (2.46)
                table = m.group(1) if m else owner
                if table and table != "[...]":   # a long rule list continues under '[...]', not the table name
                    keys.add(("constraint", table))
    return keys


def rule_coverage(rules: list, behave_log: str, scenario_logs: str):
    """ which scenarios' logic logs show each declared rule being run.
        returns None if there is no test run, else (coverage, with_log, total, shared_used):
          coverage {rule index: [scenario names] | None if the rule cannot be matched}
          with_log / total: scenarios (placeholder excluded) that have their own logic log / all scenarios
          shared_used: the scaffold's placeholder scenario has a log with rules in it. Tests that never open a
                       log of their own write into whichever log was open last, which is often that one,
                       so it is counted (as '<name> (shared log)'). """
    log = Path(behave_log)
    if not log.is_file() or log.stat().st_size == 0:
        return None
    scenarios, feature = [], None   # (display name, log name, is_placeholder)
    for line in _read(log).splitlines():
        m = re.match(r'^Feature:\s*(.*?)\s*(#.*)?$', line)
        if m:
            feature = m.group(1).strip()
            continue
        m = re.match(r'^\s+Scenario(?: Outline)?:\s*(.*?)\s*(#.*)?$', line)
        if m:
            name = m.group(1).strip()
            placeholder = feature in PLACEHOLDER_FEATURES
            scenarios.append((f"{name} (shared log)" if placeholder else name, name, placeholder))
    fired, with_log, total, shared_used = {}, 0, 0, False
    for display, name, placeholder in scenarios:
        total += 0 if placeholder else 1
        path = Path(scenario_logs) / f"{get_truncated_scenario_name(name)}.log"
        if not path.is_file():
            continue
        text = _read(path)
        keys = _engine_keys(rules_used(log_sections(text.splitlines(True))))
        for table, column in re.findall(r'\.\.(\w+)\[[^\]]*\] \{State (\w+):', text):
            keys.add(("state", f"{table}.{column}"))   # Rule.state logs each change it makes on the row
        for table in re.findall(r'\.\.(\w+)\[[^\]]*\] \{(?:publish_kafka_message: topic=|Sending \w+ to Kafka topic)', text):
            keys.add(("event", table, "send_row_to_kafka"))   # kafka_producer logs on the row, not as a RowEvent (2.35)
        if placeholder:
            if keys:
                fired[display] = keys
                shared_used = True
        else:
            with_log += 1
            fired[display] = keys
    if not fired:
        return None
    coverage = {}
    for i, rule in enumerate(rules):
        key = _static_key(rule)
        coverage[i] = None if key is None else [n for n, keys in fired.items() if key in keys]
    return coverage, with_log, total, shared_used


def _tests_text(rec: dict, results, defined: bool) -> str:
    """ '9 scenarios' plus, when there is a test run, how many passed / failed """
    if not rec["scenarios"]:
        return "⚠ none defined" if defined else "none defined"
    text = _n(rec["scenarios"], "scenario")
    if results is not None:
        ran = rec["passed"] + rec["failed"] + rec["skipped"]
        icon = "❌ " if rec["failed"] else ("⚠ " if rec["skipped"] else ("✅ " if ran >= rec["scenarios"] else ""))
        text = icon + text + f": {rec['passed']} passed" + (f", **{rec['failed']} FAILED**" if rec["failed"] else "")
        if rec["skipped"]:
            text += f", **{rec['skipped']} skipped**"
        if ran < rec["scenarios"]:
            text += f", {rec['scenarios'] - ran} not run"
    return text


def _gap_list(labels: list) -> str:
    return ", ".join(labels) if labels else "none"


def _imported_logic_files(src: str, root: Path) -> list:
    """ logic files a source file imports: 'from logic.logic_discovery.place_order.ai_requests.supplier_selection import f'
        names logic/logic_discovery/place_order/ai_requests/supplier_selection.py. Read from the import statements. """
    found = []
    for m in re.finditer(r'^\s*(?:from|import)\s+(logic\.logic_discovery(?:\.\w+)+)', src, re.M):
        path = root / (m.group(1).replace(".", "/") + ".py")
        if path.is_file() and _rel(path, root) not in found:
            found.append(_rel(path, root))
    return found


# ======================================================================================
#  States (a status column moved by actions)
# ======================================================================================

def _str_tuple(node):
    """ a string constant, or a tuple/list of them, as a tuple of strings; else None """
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return (node.value,)
    if isinstance(node, (ast.Tuple, ast.List)) and all(isinstance(e, ast.Constant) and isinstance(e.value, str)
                                                       for e in node.elts):
        return tuple(e.value for e in node.elts)
    return None


def _form_actions(root: Path) -> dict:
    """ the form definitions: {table: [(action label, {column: (states...)})]} from admin.yaml actions: show_when """
    path = root / "ui" / "admin" / "admin.yaml"
    out = {}
    if not path.is_file():
        return out
    table, action = None, None
    for line in _read(path).splitlines():
        m = re.match(r'^  ([A-Za-z_]\w*):\s*$', line)
        if m:
            table, action = m.group(1), None
            continue
        m = re.match(r'^\s*- name:\s*(\S+)\s*$', line)
        m_label = re.match(r'^\s+label:\s*(.+?)\s*$', line)
        m_when = re.match(r'^\s+show_when:\s*(.+?)\s*$', line)
        if re.match(r'^    actions:\s*$', line):
            action = []
            out.setdefault(table, [])
            continue
        if action is not None and re.match(r'^    [a-z_]+:', line):
            action = None                      # the next section of this table (attributes, tab_groups ...)
            continue
        if action is None:
            continue
        if m:
            out[table].append({"name": m.group(1), "label": m.group(1), "when": {}})
        elif m_label and out[table]:
            out[table][-1]["label"] = m_label.group(1).strip("'\"")
        elif m_when and out[table]:
            expr = m_when.group(1).strip("'")
            when = out[table][-1]["when"]
            for col, value in re.findall(r'record\["(\w+)"\]\s*==\s*"([^"]+)"', expr):
                when[col] = when.get(col, ()) + (value,)
            for values, col in re.findall(r'\[([^\]]*)\]\.includes\(record\["(\w+)"\]\)', expr):
                when[col] = when.get(col, ()) + tuple(re.findall(r'"([^"]+)"', values))
    return out


def _model_tables(root: Path) -> dict:
    """ {class name: (table name, {attribute: (column name, foreign key target or None)})} from database/models.py """
    out = {}
    try:
        tree = ast.parse(_read(root / "database" / "models.py"))
    except (SyntaxError, OSError):
        return out
    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue
        table, cols = None, {}
        for stmt in node.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                name = stmt.targets[0].id
                if name == "__tablename__" and isinstance(stmt.value, ast.Constant):
                    table = stmt.value.value
                elif isinstance(stmt.value, ast.Call) and getattr(stmt.value.func, "id", "") == "Column":
                    fk = None
                    for arg in stmt.value.args:
                        if isinstance(arg, ast.Call) and getattr(arg.func, "id", "") == "ForeignKey" and arg.args \
                                and isinstance(arg.args[0], ast.Constant):
                            fk = arg.args[0].value
                    column = stmt.value.args[0].value if stmt.value.args and isinstance(stmt.value.args[0], ast.Constant) \
                        and isinstance(stmt.value.args[0].value, str) else name
                    cols[name] = (column, fk)
        if table:
            out[node.name] = (table, cols)
    return out


def _transition_rows(root: Path, cls: str, tables: dict, given: dict) -> list:
    """ the rows of a Rule.state transitions table, as (from, action, to, condition), state ids shown as names """
    import sqlite3
    db = root / "database" / "db.sqlite"
    if cls not in tables or not db.is_file():
        return []
    table, cols = tables[cls]
    pick = lambda key, names: given.get(key) or next((n for n in names if n in cols), None)
    keys = {"from": pick("from", ("from_state_id", "from_state", "from_status")),
            "action": pick("action", ("action", "action_name")),
            "to": pick("to", ("to_state_id", "to_state", "to_status")),
            "condition": pick("condition", ("condition", "condition_name"))}
    if not (keys["from"] and keys["to"] and keys["action"]):
        return []
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        select = ", ".join(f'"{cols[keys[k]][0]}"' if keys[k] else "NULL" for k in ("from", "action", "to", "condition"))
        rows = con.execute(f'SELECT {select} FROM "{table}" ORDER BY rowid').fetchall()
        names = {}
        fk = cols[keys["to"]][1]                                   # a state table keyed by id: show its names
        if fk and fk.endswith(".id"):
            state_table = fk.split(".")[0]
            label = next((c for c in ("name", "description", "code") if c in
                          [r[1] for r in con.execute(f'PRAGMA table_info("{state_table}")')]), None)
            if label:
                names = dict(con.execute(f'SELECT id, "{label}" FROM "{state_table}"').fetchall())
        con.close()
    except sqlite3.Error:
        return []
    return [(names.get(f, f), a, names.get(t, t), c) for f, a, t, c in rows]


def _rule_states(root: Path) -> OrderedDict:
    """ Rule.state calls in the logic: {(table, column): machine}, the transitions from the rule's list or table rows """
    found = OrderedDict()
    tables = None
    for path in logic_files(root):
        try:
            tree = ast.parse(_logic_src(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "state"
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "Rule"):
                continue
            kw = {k.arg: k.value for k in node.keywords}
            column = kw.get("column")
            if not isinstance(column, ast.Attribute) or not isinstance(column.value, (ast.Attribute, ast.Name)):
                continue
            table, col = getattr(column.value, "attr", None) or column.value.id, column.attr   # models.Order.x or Order.x
            trans = kw.get("transitions")
            rows = []
            if isinstance(trans, (ast.List, ast.Tuple)):
                try:
                    rows = [tuple(t) + (None,) * (4 - len(t)) for t in ast.literal_eval(trans)]
                except ValueError:
                    rows = []
            elif isinstance(trans, ast.Attribute):
                tables = tables if tables is not None else _model_tables(root)
                given = {}
                if isinstance(kw.get("transition_columns"), ast.Dict):
                    try:
                        given = ast.literal_eval(kw["transition_columns"])
                    except ValueError:
                        given = {}
                rows = _transition_rows(root, trans.attr, tables, given)
            states, edges, outgoing = [], [], set()
            for f, a, t, c in rows:
                for st in (f, t):
                    if st is not None and st not in states:
                        states.append(st)
                if f is None:
                    if a is None:                                  # the initial state: first
                        states.remove(t)
                        states.insert(0, t)
                    continue
                outgoing.add(f)
                label = (a or "(set directly)") + (f" [{c}]" if c else "")
                edges.append((f, t, label))
            found[(table, col)] = {"table": table, "column": col, "states": states, "edges": edges,
                                   "final": [st for st in states if st not in outgoing], "file": _rel(path, root),
                                   "routed": sorted({a for f, a, t, c in rows if c and a}),
                                   "rule": True, "n_transitions": len(rows)}
    return found


def collect_states(root: Path) -> list:
    """ state machines: one per state column, from the logic (moves and actions dicts) and the form actions.
        [{table, column, states, edges: [(from, to, label)], final, file, actions_on_form}] """
    found = _rule_states(root)
    for path in logic_files(root):
        src = _logic_src(path)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        rel = _rel(path, root)
        moves, actions = {}, {}
        for node in tree.body:
            if not (isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Dict)):
                continue
            name, d = node.targets[0].id, node.value
            if not d.keys or not all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in d.keys):
                continue
            keys = [k.value for k in d.keys]
            vals = [_str_tuple(v) for v in d.values]
            if all(v is not None for v in vals) and set().union(*map(set, vals)) <= set(keys):
                moves[name] = OrderedDict(zip(keys, vals))         # state -> the states it may move to
                continue
            pairs = []
            for v in d.values:                                     # action -> (from state(s), to state or None)
                if isinstance(v, ast.Tuple) and len(v.elts) == 2 and _str_tuple(v.elts[0]) is not None \
                        and (_str_tuple(v.elts[1]) is not None
                             or (isinstance(v.elts[1], ast.Constant) and v.elts[1].value is None)):
                    to = _str_tuple(v.elts[1])
                    pairs.append((_str_tuple(v.elts[0]), to[0] if to else None))
                else:
                    break
            if len(pairs) == len(keys):
                actions[name] = OrderedDict(zip(keys, pairs))
        for name, move in moves.items():
            column, table = None, None
            for line in src.splitlines():                          # the line that checks a move names the column
                if re.search(rf'\b{name}\b', line) and not re.match(rf'\s*{name}\s*=', line):
                    cols = re.findall(r'\brow\.(\w+)', line)
                    if cols:
                        column = Counter(cols).most_common(1)[0][0]
                        t = re.search(r'(?:validate|on_class)=models\.(\w+)', line)
                        table = t.group(1) if t else None
                        break
            if column is None or any(k[1] == column for k in found):
                continue                                           # no column, or Rule.state already declares it
            states = list(move)
            act = next((a for a in actions.values() if set(s for f, _ in a.values() for s in f) <= set(states)), {})
            edges = []
            for label, (froms, to) in act.items():
                for f in froms:
                    if to:
                        edges.append((f, to, label))
            covered = {(f, t) for f, t, _ in edges}
            for f, nexts in move.items():                          # a routed action (to = None): its possible targets
                routed = [label for label, (froms, to) in act.items() if to is None and f in froms]
                for t in nexts:
                    if (f, t) not in covered:
                        edges.append((f, t, routed[0] if len(routed) == 1 else ""))
            found[(table, column)] = {"table": table, "column": column, "states": states, "edges": edges,
                                      "final": [s for s, n in move.items() if not n], "file": rel,
                                      "routed": [label for label, (_, to) in act.items() if to is None]}
    # the form definitions: conditions on other state columns (Invoice needs fulfillment Submitted), and states seen
    # only on a form (no moves in the logic) - an honorary state, with its actions shown per state
    for table, acts in _form_actions(root).items():
        for a in acts:
            own = [(t, c) for (t, c) in found if t in (table, None) and c in a["when"]
                   and any(_norm(a["label"]) == _norm(l.split(" [")[0]) or _norm(a["name"]) == _norm(l.split(" [")[0])
                           for _, _, l in found[(t, c)]["edges"])]
            for key in own:
                others = {c: v for c, v in a["when"].items() if c != key[1]}
                if others:
                    cond = "; ".join(f"{c} {' or '.join(v)}" for c, v in others.items())
                    found[key]["edges"] = [(f, t, f"{l} [{cond}]" if _norm(l.split(" [")[0]) in (_norm(a["label"]), _norm(a["name"]))
                                            else l) for f, t, l in found[key]["edges"]]
            if own:
                continue
            for col, values in a["when"].items():
                key = (table, col)
                if any(k[1] == col for k in found if found[k].get("file")):
                    continue                                       # that column's moves are in the logic
                sm = found.setdefault(key, {"table": table, "column": col, "states": [], "edges": [], "final": [],
                                            "file": None, "routed": [], "form_actions": OrderedDict()})
                for v in values:
                    if v not in sm["states"]:
                        sm["states"].append(v)
                    sm["form_actions"].setdefault(v, []).append(a["label"])
    return list(found.values())


def state_diagram(sm: dict) -> list:
    """ a Mermaid stateDiagram-v2 for one state column """
    ids = {s: f"s{i}" for i, s in enumerate(sm["states"])}
    out = ["```mermaid", "stateDiagram-v2"]
    out += [f'    state "{s}" as {ids[s]}' for s in sm["states"]]
    if sm["states"] and sm.get("file"):          # the initial state is known only from the logic
        out.append(f"    [*] --> {ids[sm['states'][0]]}")
    for f, t, label in sm["edges"]:
        if f in ids and t in ids:
            out.append(f"    {ids[f]} --> {ids[t]}" + (f" : {label.replace(':', ' ')}" if label else ""))
    for s in sm["final"]:
        out.append(f"    {ids[s]} --> [*]")
    for s, labels in sm.get("form_actions", {}).items():
        out.append(f"    note right of {ids[s]} : actions - {', '.join(labels)}")
    out.append("```")
    return out


def state_block(sm: dict, root: Path, report_dir: Path) -> list:
    """ heading line, source and diagram for one state column """
    where = f"[{sm['file']}]({_link(root / sm['file'], report_dir)})" if sm.get("file") \
        else "the form definitions (`ui/admin/admin.yaml` actions); the transitions between states are not in the logic"
    note = (f" {', '.join(sm['routed'])} is routed: the rules choose its target." if sm.get("routed") else "")
    if sm.get("rule"):
        note = f" Declared by `Rule.state`, {sm['n_transitions']} transitions." + note
    return ["", f"**States: {sm['table'] or '?'}.{sm['column']}** (from {where}).{note}", ""] + state_diagram(sm)


DRIFT_STATE = "docs/requirements/.rtr_state.json"
""" what each requirement and its logic files contained when the report last ran (commit it with the project) """


def _digest(paths: list) -> str:
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(p.read_bytes())
    return h.hexdigest()[:16]


def _requirements_edited_after(root: Path, records: list) -> list:
    """ requirements whose text changed while the logic implementing them did not (2.38; replaces file times, which a
        build makes misleading: it writes requirements.md after the logic). Compared with the last run's record in
        DRIFT_STATE; a requirement first seen is recorded, not flagged. A flagged one keeps its old record until its
        logic changes, so the flag stays until the rules are rebuilt. """
    import json
    state_path = root / DRIFT_STATE
    try:
        state = json.loads(state_path.read_text()) if state_path.is_file() else {}
    except ValueError:
        state = {}
    flagged, new_state = [], {}
    for r in records:
        srcs = [root / p for p in r["item"].get("sources", []) if (root / p).is_file()]
        logic = [root / m for m in r["matched"] if (root / m).is_file()]
        if not srcs or not logic:
            continue
        key = r["label"]
        now = {"requirement": _digest(srcs), "logic": _digest(logic)}
        before = state.get(key)
        if before and before["requirement"] != now["requirement"] and before["logic"] == now["logic"]:
            flagged.append(key)
            new_state[key] = before
        else:
            new_state[key] = now
    try:
        state_path.write_text(json.dumps(new_state, indent=2, sort_keys=True) + "\n")
    except OSError:
        pass
    return flagged


def sec_requirements(root: Path, report_dir: Path, rules: list, msg_rows: list,
                     behave_log: str = "logs/behave.log", scenario_logs: str = "logs/scenario_logic_logs") -> tuple:
    """ requirements traceability: coverage summary, matrix, rule coverage by tests, detail per requirement.
        returns (lines, req_by_file, features) """
    lines = [f"## {title('requirements')}", ""]
    items = parse_requirements(root)
    files = implementation_files(root)
    features = parse_features(root)
    req_by_file = {}

    declarative = sum(1 for r in rules if r["how"].startswith("declarative"))
    python_fn = sum(1 for r in rules if r["how"] == "Python function")
    events = sum(1 for r in rules if r["how"].startswith("event"))
    n_files = len({r["file"] for r in rules})

    lines.extend(text("requirements"))

    sources = {_rel(f, root): _read(f) for f in files}
    # a logic file whose module docstring holds a requirement's heading (the verbatim requirement text, as the CE writes
    # it) belongs to that requirement - matched by content, so a file name shared by two use cases does not confuse them
    squash = lambda t: re.sub(r'\s+', ' ', t).strip().lower()
    docs = {rel: squash(_module_doc(root / rel)) for rel in sources if rel.endswith(".py")}
    anchored = {}
    for n_item, item in enumerate(items):
        for heading in item.get("headings", ()):
            for rel, doc in docs.items():
                if heading and squash(heading) in doc:
                    anchored.setdefault(rel, set()).add(n_item)
    records, traced = [], set()
    missing_diagram = False
    for n_item, item in enumerate(items):
        if item["num"] is not None and not item["features"]:
            continue   # a numbered section with no Feature: (e.g. "How to Test") is a note, not a requirement
        label = f"§{item['num']} {item['title']}" if item["num"] is not None else item["title"]
        matched = []
        for rel, src in sources.items():
            hit = any(f and re.search(r'Feature:\s*' + re.escape(f) + r'\s*$', src, re.M)
                      for f in item["features"])
            if not hit and item["num"] is not None:
                hit = re.search(rf'§\s*{item["num"]}\b', src) is not None
            if not hit and n_item in anchored.get(rel, ()):
                hit = True
            if not hit and item["num"] is None and not (anchored.get(rel, set()) - {n_item}):   # not anchored elsewhere
                hit = _norm(Path(rel).stem) in {_norm(item["title"])} | {_norm(f) for f in item.get("folders", ())}
            if hit:
                matched.append(rel)
                traced.add(rel)
                req_by_file.setdefault(rel, []).append(label)
        i = 0
        while i < len(matched):             # helpers the implementing files import are part of the requirement (and theirs, in turn)
            for helper in _imported_logic_files(sources.get(matched[i], ""), root):
                if helper in sources and helper not in matched:
                    matched.append(helper)
                    traced.add(helper)
                    req_by_file.setdefault(helper, []).append(label)
            i += 1
        wanted = {_norm(f) for f in item["features"]} | {_norm(item["title"])} \
            | {_norm(f) for f in item.get("folders", ()) if f != "requirements"}   # tests may be named for the folder
        scenarios = sum(n for name, n in features.items() if _norm(name) in wanted)
        records.append({"item": item, "label": label, "matched": matched, "wanted": wanted,
                        "use_case": _use_case_of(matched) or item.get("use_case"),
                        "process": _process_of(matched),
                        "scenarios": scenarios,
                        "n_rules": sum(1 for r in rules if r["file"] in matched)})

    # Uses: a requirement may rely on a rule another requirement defines, by its name (LogicBank 1.34.06 rule names)
    by_name = {}
    for r in rules:
        if r.get("name"):
            by_name.setdefault(r["name"], []).append(r)
    for rec in records:
        rec["used"], rec["unresolved"] = [], []
        rec["own_rules"] = rec["n_rules"]
        refs = list(rec["item"].get("uses", []))
        for rel in rec["matched"]:              # Uses: may also be in a matched logic file (a placeholder's docstring)
            refs += [u for u in _uses(sources.get(rel, "")) if u not in refs]
        for ref in refs:
            if ref in by_name:
                rec["used"].extend(r for r in by_name[ref] if r not in rec["used"] and r["file"] not in rec["matched"])
            else:
                rec["unresolved"].append(ref)
        rec["n_rules"] += len(rec["used"])

    # states: each attaches to the requirement whose logic file defines it; a state no requirement covers is an
    # honorary requirement, named for its column (gleaned from the logic, or from the form definitions)
    machines = collect_states(root)
    for sm in machines:
        owner = next((rec for rec in records if sm.get("file") and sm["file"] in rec["matched"]), None)
        if owner:
            owner.setdefault("states", []).append(sm)
            continue
        label = f"{sm['table'] or '?'}.{sm['column']} states (honorary)"
        matched = [sm["file"]] if sm.get("file") else []
        for rel in matched:
            traced.add(rel)
            req_by_file.setdefault(rel, []).append(label)
        how = "its transitions are in the logic" if matched else "its actions are on the form; the transitions are not in the logic"
        records.append({"item": {"num": None, "title": label, "features": set(), "sources": [],
                                 "text": [f"{sm['table']}.{sm['column']} transitions through the states "
                                          f"{', '.join(sm['states'])}: no requirement names them ({how})."]},
                        "label": label, "matched": matched, "wanted": {_norm(label)},
                        "use_case": None, "process": _process_of(matched), "scenarios": 0,
                        "n_rules": sum(1 for r in rules if r["file"] in matched), "own_rules": 0,
                        "used": [], "unresolved": [], "states": [sm], "honorary": True})

    # use cases are optional: with none specified nothing below changes. Requirements are grouped by use case, in order of appearance.
    use_cases = list(dict.fromkeys(r["use_case"] for r in records if r["use_case"]))
    processes = list(dict.fromkeys(r["process"] for r in records if r.get("process")))
    has_uc = bool(use_cases)
    has_proc = bool(processes)
    if has_uc:
        records.sort(key=lambda r: ((processes.index(r["process"]) if r.get("process") else len(processes)),
                                    (use_cases.index(r["use_case"]) if r["use_case"] else len(use_cases))))

    # ---- coverage summary
    all_wanted = set().union(*[r["wanted"] for r in records]) if records else set()
    tests_untraced = [name for name in features if _norm(name) not in all_wanted]
    no_impl = [r["label"] for r in records if not r["matched"] and not r["used"]]
    uncalled_files = {u[0] for u in _uncalled_logic(root)}     # 2.31: code the system never runs implements nothing
    no_impl += [f"{r['label']} (only in uncalled code)" for r in records
                if r["matched"] and not r["used"] and set(r["matched"]) <= uncalled_files]
    no_impl += [f"{r['label']} (unresolved: {', '.join(r['unresolved'])})" for r in records
                if r["unresolved"] and r["label"] not in no_impl]
    no_tests = [r["label"] for r in records if not r["scenarios"]]
    untraced_files = [rel for rel in sources if rel not in traced
                      and "/system/" not in rel and rel.endswith(".py")
                      and Path(rel).name not in API_STUB_FILES]
    loose = [r for r in rules if r["file"] not in traced and "/system/" not in r["file"]]   # system/: framework (e.g. stamping)
    cov = rule_coverage(rules, behave_log, scenario_logs)
    coverage = cov[0] if cov else None
    results = scenario_results(behave_log)
    for rec in records:
        mine = [status for (feature, _), status in (results or {}).items() if _norm(feature) in rec["wanted"]]
        rec["passed"], rec["failed"], rec["skipped"] = mine.count("passed"), mine.count("failed"), mine.count("skipped")
    lines += [f"### {title('coverage-summary')}", ""] + text("coverage-summary") + ["| Measure | Result |", "|---|---|"]
    n = len(records)
    lines.append(f"| Requirements | {n} |")
    lines.append(f"| Implemented (at least one file) | {n - len(no_impl)} of {n}"
                 + (f" - gap: {_gap_list(no_impl)}" if no_impl else "") + " |")
    lines.append(f"| Tested (at least one scenario) | {n - len(no_tests)} of {n}"
                 + (f" - gap: {_gap_list(no_tests)}" if no_tests else "") + " |")
    if has_proc:
        lines.append(f"| Processes | {len(processes)}: {_cell(', '.join(processes))} |")
    if has_uc:
        lines.append(f"| Use cases | {len(use_cases)}: {_cell(', '.join(use_cases))} |")
    edited_after = _requirements_edited_after(root, records)
    FACTS.clear()
    FACTS.update(n_req=n, no_impl=list(no_impl), no_tests=list(no_tests), n_rules=len(rules),
                 n_declarative=declarative, n_python=python_fn, n_events=events, seen=None, records=records,
                 passed=_count(results, "passed"), failed=_count(results, "failed"),
                 skipped=_count(results, "skipped") or 0,
                 skipped_reqs=[r["label"] for r in records if r["skipped"] and not r["passed"] and not r["failed"]],
                 edited_after=edited_after)
    untraced_all = list(untraced_files) + [f for f in dict.fromkeys(r["file"] for r in loose)
                                           if f not in untraced_files]
    lines.append(f"| Implementation not traced to a requirement | "
                 f"{_cell(_gap_list([f'`{u}`' for u in untraced_all]))} |")
    lines.append(f"| Tests not traced to a requirement | {_cell(_gap_list(tests_untraced))} |")
    if results is None:
        lines.append("| Test results | no test run found |")
    else:
        failing = [r["label"] for r in records if r["failed"]]
        n_failed = list(results.values()).count('failed')
        n_skipped = list(results.values()).count('skipped')
        lines.append(f"| Test results (last run) | {'❌' if n_failed else ('⚠' if n_skipped else '✅')} "
                     f"{list(results.values()).count('passed')} passed, {n_failed} failed"
                     + (f", {n_skipped} skipped" if n_skipped else "")
                     + (f"; took {_secs(run_seconds(behave_log))}" if run_seconds(behave_log) is not None else "")
                     + (f" - failing: {_cell(_gap_list(failing))}" if failing else "")
                     + (f" - skipped, not verified: {_cell(_gap_list(FACTS['skipped_reqs']))}" if FACTS["skipped_reqs"] else "")
                     + " |")
    if coverage is None:
        lines.append("| Rules seen in a scenario's log | no test run found |")
    else:
        lines.append(f"| Scenarios with a logic log | {cov[1]} of {cov[2]}"
                     + (" (plus the scaffold's shared log, which is included)" if cov[3] else "") + " |")
        matchable = [i for i, v in coverage.items() if v is not None]
        never = [rules[i] for i in matchable if not coverage[i]]
        unmatched = [rules[i] for i, v in coverage.items() if v is None]
        never_text = _gap_list([_code(r["text"]) for r in never])
        unmatched_text = _gap_list([_code(r["text"]) for r in unmatched])
        FACTS["seen"] = (len(matchable) - len(never), len(coverage))
        FACTS["never"] = [_code(r["text"]) for r in never]
        by_req = OrderedDict()   # At a Glance names the requirement, not the rule's code (2.35)
        for r in never:
            labels = [rec["label"] for rec in records if r["file"] in rec["matched"]] or [_code(r["text"])]
            for label in labels:
                by_req[label] = by_req.get(label, 0) + 1
        FACTS["never_reqs"] = [f"{label}" + (f" ({n} rules)" if n > 1 else "") for label, n in by_req.items()]
        FACTS["unmatched"] = len(unmatched)
        lines.append(f"| Rules seen in at least one scenario's log | {len(matchable) - len(never)} of {len(coverage)}"
                     + (f" - not seen: {never_text}" if never else "")
                     + (f" ({len(unmatched)} not counted: the engine's log does not name {unmatched_text}, "
                        f"so it cannot be matched)" if unmatched else "") + " |")
    lines.append("")
    lines.extend(text("coverage-note"))

    # ---- traceability matrix
    lines += ["", f"### {title('traceability-matrix')}", ""] + text("traceability-matrix")
    if not records:
        lines.append("No requirements found, so there is nothing to trace yet. Requirements live in "
                     "`docs/requirements/<name>/requirements.md`; tell your AI assistant "
                     "`implement reqs <name>` to turn them into rules, and name the same `Feature:` in the "
                     "logic file and the tests so this report can link them.")
    else:
        heads = (["Process"] if has_proc else []) + (["Use case"] if has_uc else []) \
            + ["Requirement", "Implemented by", "Rules", "Tests"]
        lines += _fold_open(f"Show the matrix: {_n(len(records), 'requirement')}, the files that implement them, "
                            f"and their tests")
        lines += ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
    for rec in records:
        impl_parts = [f"[{m}]({_link(root / m, report_dir)})" for m in rec["matched"]]
        impl_parts += [f"uses `{r['name']}` ({_cell('; '.join(req_by_file.get(r['file'], [])) or r['file'])})"
                       for r in rec["used"]]
        impl_parts += [f"⚠ unresolved: `{ref}`" for ref in rec["unresolved"]]
        if rec["used"] and not rec["own_rules"] and not rec["unresolved"]:
            files = impl_parts[:len(rec["matched"])]
            impl_parts = ["covered by existing rules:"] + impl_parts[len(rec["matched"]):] + \
                         [f"(placeholder: {f})" for f in files]
        impl = "<br>".join(impl_parts) if impl_parts else "⚠ none found"
        tests = _tests_text(rec, results, defined=True)
        uc_cell = (f"{_cell(rec.get('process') or '-')} | " if has_proc else "") \
            + (f"{_cell(rec['use_case'] or '-')} | " if has_uc else "")
        lines.append(f"| {uc_cell}{_cell(rec['label'])} | {impl} | {rec['n_rules']} | {tests} |")
    if records:
        lines += _fold_close()

    # ---- rule coverage by tests
    lines += ["", f"### {title('rule-coverage')}", ""] + text("rule-coverage")
    if coverage is None:
        lines.append("No test run found, so rule coverage cannot be shown. Run the tests (see "
                     "Tests and Results) and regenerate this report.")
    else:
        n_seen = sum(1 for hit in coverage if hit)
        lines.append(f"**{n_seen} of {len(rules)} rules** shown running in a test's logic log.")
        lines.append("")
        lines += _fold_open("Show each rule, its requirement, and the scenarios where it ran")
        lines += ["| Rule | Requirement | Seen in |", "|---|---|---|"]
        for i, rule in enumerate(rules):
            reqs = "; ".join(req_by_file.get(rule["file"], [])) or "(none)"
            hit = coverage[i]
            if hit is None:
                shown = "n/a - cannot be matched to the engine's log"
            elif not hit:
                shown = "⚠ not seen in any scenario's log"
            else:
                shown = f"{len(hit)}: " + "; ".join(hit[:3]) + (f"; +{len(hit) - 3} more" if len(hit) > 3 else "")
            lines.append(f"| {_code(rule['text'])} | {_cell(reqs)} | {_cell(shown)} |")
        lines += _fold_close()
        lines += [""] + text("rule-coverage-note")

    # ---- inventory line + per-requirement detail
    lines += ["", f"### {title('requirements-detail')}", ""] + text("requirements-detail")
    kinds = [f"{declarative} declarative"] + ([f"{python_fn} backed by a Python function"] if python_fn else []) \
        + ([f"{events} Python event{'s' if events != 1 else ''}"] if events else [])
    lines += [f"**{len(rules)} rules implement these requirements** ({', '.join(kinds)}).", ""]
    lines += text("inventory-note") + text("detail-intro")
    full = root / "docs" / "requirements" / "logic_diagrams" / "logic_diagram.svg"
    if full.is_file():
        lines += ["", "<details markdown>", "<summary>Logic diagram: all rules</summary>", "",
                  f"![logic diagram: all rules]({_link(full, report_dir)})", "", "</details>"]

    details = []
    for rec in records:
        item, matched = rec["item"], rec["matched"]
        tests = _tests_text(rec, results, defined=False)
        block = ["", f"#### {rec['label']}", ""] + ([f"Process: {rec['process']}", ""] if rec.get("process") else []) \
            + ([f"Use case: {rec['use_case']}", ""] if rec["use_case"] else []) \
            + [f"Tests: {tests}", "", "```"]
        block += item.get("text") or ["(no requirement text found)"]
        block += ["```", ""]
        rows = []
        for rel in matched:
            file_rules = [r for r in rules if r["file"] == rel]
            rows.extend(_rule_row(r, root, report_dir) for r in file_rules)
            if not file_rules:
                rows.extend(_artifact_rows(rel, root, report_dir, msg_rows))
        if rec["used"] and not rec["own_rules"] and not rec["unresolved"]:   # met entirely by rules other requirements define
            met_by = ", ".join(f"`{r['name']}` ({'; '.join(req_by_file.get(r['file'], [])) or r['file']})" for r in rec["used"])
            block += [f"**Covered by existing rules.** This requirement needs no rules of its own: it is met by {met_by}, "
                      "which the engine enforces on every write path, automatically. Rules are not written per path, so "
                      "a requirement about one path is usually already met. Kept for its tests, and so that a change to "
                      "the rule it uses shows here.", ""]
        for r in rec["used"]:                  # rules this requirement refers to (Uses:), defined by another requirement
            owner = "; ".join(req_by_file.get(r["file"], [])) or r["file"]
            rows.append(_rule_row({**r, "text": r["text"], "desc": (r["desc"] + " " if r["desc"] else "")
                                   + f"(used from {owner}: `{r['name']}`)"}, root, report_dir))
        if rows:
            block += TABLE_HEAD + rows
        elif not rec["unresolved"]:
            block.append("⚠ no implementing file found")
        for ref in rec["unresolved"]:
            close = difflib.get_close_matches(ref, list(by_name), n=3, cutoff=0.6)
            block.append(f"⚠ unresolved reference `{ref}`: no rule has that name"
                         + (f" (did you mean {', '.join(f'`{c}`' for c in close)}?)" if close else "") + "  ")
        for sm in rec.get("states", []):
            block += state_block(sm, root, report_dir)
        stems = [Path(m).stem for m in matched if any(r["file"] == m for r in rules)]
        diagrams = _diagram_blocks(stems, root, report_dir)
        missing_diagram = missing_diagram or len(diagrams) < len([st for st in stems if st])
        block += diagrams
        details.append(block)
    lines += diagram_howto(root, missing_diagram)
    for block in details:
        lines.extend(block)

    if loose:
        lines += ["", f"#### {title('not-traced')}", ""] + text("not-traced")
        lines += TABLE_HEAD + [_rule_row(r, root, report_dir) for r in loose]
    return lines, req_by_file, features


# ======================================================================================
#  Data model
# ======================================================================================

def infer_subtype_groups(project):
    """
    Subtype groups (single-table inheritance) read from the rule code, so they need no admin.yaml.
    A column belongs to a group when every guarded read of it sits in that group's branch (`if row.type == 'hourly':`,
    code after `if row.type != 'hourly': return ...`, or a lambda like `row.type == 'hourly' or row.union_id is None`).
    A derived column whose formula branches over 2+ groups is shared; one whose same-table inputs all sit in one group joins it.
    Returns {table: OrderedDict[(discriminator column, value)] -> [columns, in model order]}, 2+ groups per table.
    """
    project = Path(project)
    cols_of = OrderedDict()
    tree = ast.parse((project / "database" / "models.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            cols = [st.targets[0].id for st in node.body if isinstance(st, ast.Assign) and len(st.targets) == 1
                    and isinstance(st.targets[0], ast.Name) and isinstance(st.value, ast.Call)
                    and getattr(st.value.func, "id", getattr(st.value.func, "attr", "")) == "Column"]
            if cols:
                cols_of[node.name] = cols
    ld = project / "logic" / "logic_discovery"
    files = sorted(p for p in ld.rglob("*.py") if p.name not in ("auto_discovery.py", "use_case.py", "__init__.py")
                   and "system" not in p.parts and "__pycache__" not in p.parts)
    evidence = defaultdict(set)      # (table, col) -> {(disc, value)} seen in guarded branches
    discs = defaultdict(set)         # table -> discriminator columns
    blocked = set()                  # (table, col) derived by a formula that branches over 2+ groups
    derived = []                     # (table, col, [same-table input cols])

    def _name(n):
        return n.attr if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "row" else None

    def _attrs(node, table, aliases):
        out = set()
        for n in ast.walk(node):
            c = _name(n)
            if c and c in cols_of.get(table, []):
                out.add(c)
        return out

    def _guards(test, table, aliases):
        """[(disc, value, positive)] for `row.col == 'v'` / `!= 'v'` (directly or through an alias) inside the test."""
        found = []
        for n in ast.walk(test):
            if isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.comparators[0], ast.Constant) \
                    and isinstance(n.comparators[0].value, str) and isinstance(n.ops[0], (ast.Eq, ast.NotEq)):
                c = _name(n.left) or aliases.get(getattr(n.left, "id", None))
                if c in cols_of.get(table, []) and n.comparators[0].value != "no":
                    found.append((c, n.comparators[0].value, isinstance(n.ops[0], ast.Eq)))
        return found

    def _ends(stmts):
        return bool(stmts) and isinstance(stmts[-1], (ast.Return, ast.Raise))

    def _visit(stmts, table, aliases, group, seen):
        """group None = unguarded; a (disc, value) tuple = inside that subtype's branch; a [group] list = its complement."""
        for st in stmts:
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name) and _name(st.value):
                aliases[st.targets[0].id] = _name(st.value)
            if isinstance(st, ast.If):
                gs = _guards(st.test, table, aliases)
                pos = [g for g in gs if g[2]]
                neg = [g for g in gs if not g[2]]
                for g in gs:
                    discs[table].add(g[0])
                if pos and not neg:
                    g = (pos[0][0], pos[0][1])
                    seen.add(g)
                    for c in _attrs(st.test, table, aliases) - {pos[0][0]}:
                        evidence[(table, c)].add(g)
                    _visit(st.body, table, aliases, g, seen)
                    _visit(st.orelse, table, aliases, [g], seen)
                    if _ends(st.body):
                        group = [g]
                elif neg and not pos and _ends(st.body):
                    g = (neg[0][0], neg[0][1])
                    seen.add(g)
                    for c in _attrs(st.test, table, aliases) - {neg[0][0]}:
                        evidence[(table, c)].add(g)
                    _visit(st.orelse, table, aliases, [g], seen)
                    group = g
                else:
                    _visit(st.body, table, aliases, group, seen)
                    _visit(st.orelse, table, aliases, group, seen)
                continue
            if isinstance(group, tuple):
                for c in _attrs(st, table, aliases):
                    evidence[(table, c)].add(group)
            elif isinstance(group, list):   # complement of a guard: `x is None` checks say the column belongs to the guard's group
                for n in ast.walk(st):
                    if isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], ast.Is) \
                            and isinstance(n.comparators[0], ast.Constant) and n.comparators[0].value is None \
                            and _name(n.left) in cols_of.get(table, []):
                        evidence[(table, _name(n.left))].add(group[0])
        return group

    for f in files:
        mod = ast.parse(_logic_src(f))
        funcs = {n.name: n for n in ast.walk(mod) if isinstance(n, ast.FunctionDef)}
        for call in [n for n in ast.walk(mod) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                     and isinstance(n.func.value, ast.Name) and n.func.value.id == "Rule"]:
            kw = {k.arg: k.value for k in call.keywords}
            if call.func.attr not in ("constraint", "commit_constraint", "formula", "sum", "count"):
                continue
            tgt = kw.get("derive") or kw.get("validate")
            parts = ast.unparse(tgt).replace("models.", "").split(".")
            table = parts[0] if call.func.attr in ("constraint", "commit_constraint") else parts[-2] if len(parts) > 1 else None
            if table not in cols_of:
                continue
            derive_col = parts[-1] if call.func.attr in ("formula", "sum", "count") else None
            callee = kw.get("calling")
            body = funcs.get(callee.id) if isinstance(callee, ast.Name) else kw.get("as_condition") or kw.get("as_expression")
            if body is None:
                continue
            seen = set()
            if isinstance(body, ast.FunctionDef):
                _visit(body.body, table, {}, None, seen)
            else:   # lambda: `row.type == 'hourly' or row.union_id is None`
                gs = _guards(body.body, table, {})
                for g in gs:
                    discs[table].add(g[0])
                    seen.add((g[0], g[1]))
                if len(gs) == 1:
                    for c in _attrs(body.body, table, {}) - {gs[0][0]}:
                        evidence[(table, c)].add((gs[0][0], gs[0][1]))
            if derive_col:
                if len(seen) >= 2:
                    blocked.add((table, derive_col))
                derived.append((table, derive_col, sorted(_attrs(body, table, {}) - {derive_col})))
    groups = defaultdict(OrderedDict)
    assigned = {}
    for (table, col), ev in evidence.items():
        if col not in discs[table] and len(ev) == 1 and (table, col) not in blocked and col != "id":
            assigned[(table, col)] = next(iter(ev))
    changed = True
    while changed:
        changed = False
        for table, col, ins in derived:
            if (table, col) in assigned or (table, col) in blocked or col in discs[table]:
                continue
            ins = [c for c in ins if c not in discs[table]]
            gs = {assigned.get((table, c)) for c in ins}
            if ins and None not in gs and len(gs) == 1:
                assigned[(table, col)] = gs.pop()
                changed = True
    for table, cols in cols_of.items():
        for col in cols:
            g = assigned.get((table, col))
            if g:
                groups[table].setdefault(g, []).append(col)
    return {t: g for t, g in groups.items() if len(g) >= 2}


_SQL_TYPE = {"Integer": "INTEGER", "Text": "TEXT", "Float": "FLOAT", "String": "VARCHAR", "DateTime": "DATETIME",
             "Date": "DATE", "Boolean": "BOOLEAN", "Numeric": "NUMERIC", "DECIMAL": "DECIMAL", "BigInteger": "BIGINT"}


def model_types(root: Path) -> dict:
    """ (class, column) -> the type as declared in database/models.py, e.g. NUMERIC(15,2); the dbml says FLOAT for it. """
    path = root / "database" / "models.py"
    out = {}
    if not path.is_file():
        return out
    for node in ast.parse(_read(path)).body:
        if not isinstance(node, ast.ClassDef):
            continue
        for st in node.body:
            if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name) \
                    and isinstance(st.value, ast.Call) and getattr(st.value.func, "id", getattr(st.value.func, "attr", "")) == "Column":
                for a in st.value.args:
                    base = a.func if isinstance(a, ast.Call) else a
                    name = getattr(base, "id", getattr(base, "attr", ""))
                    if name in _SQL_TYPE:
                        args = ",".join(str(x.value) for x in getattr(a, "args", []) if isinstance(x, ast.Constant))
                        out[(node.name, st.targets[0].id)] = _SQL_TYPE[name] + (f"({args})" if args else "")
    return out


def parse_dbml(path: Path) -> tuple:
    """ (tables: OrderedDict name -> [(col, type, is_pk)], refs: [(child, col, parent, col)]) """
    text = _read(path)
    tables = OrderedDict()
    for m in re.finditer(r'Table\s+"?(\w+)"?\s*\{(.*?)\}', text, re.S):
        cols = []
        for line in m.group(2).splitlines():
            c = re.match(r'\s*"?(\w+)"?\s+([\w\(\),]+)\s*(\[.*\])?', line)
            if c:
                cols.append((c.group(1), c.group(2), "primary key" in (c.group(3) or "")))
        tables[m.group(1)] = cols
    refs = []
    for m in re.finditer(r'Ref:\s*"?(\w+)"?\.\(?(\w+)\)?\s*([<>-])\s*"?(\w+)"?\.\(?(\w+)\)?', text):
        a, a_col, op, b, b_col = m.groups()
        if op == "<":
            refs.append((b, b_col, a, a_col))
        else:
            refs.append((a, a_col, b, b_col))
    return tables, refs


def build_dot(tables: OrderedDict, refs: list, derived: set, groups: dict = None, types: dict = None) -> str:
    """ ER diagram in graphviz: parents above children (rankdir=TB, edge parent -> child).
        groups: {table: OrderedDict[(discriminator, value)] -> [columns]}: subtype columns sit under a labelled group.
        types: {(table, column): declared type}, used instead of the dbml type when present. """
    groups, types = groups or {}, types or {}
    fk_cols = {(child, col) for child, col, _, _ in refs}
    out = ['digraph db {',
           f'  graph [rankdir=TB, bgcolor="{C_CANVAS}", pad=0.3, nodesep=0.6, ranksep=0.9, fontname="Helvetica"];',
           '  node [shape=plain, fontname="Helvetica", fontsize=11];',
           f'  edge [color="{C_EDGE}", penwidth=1.2, dir=both, arrowtail=tee, arrowhead=crow, arrowsize=0.8];']

    def row(name, col, col_type, is_pk, tint=None, group_name=None):
        is_derived = (name, col) in derived
        bg = f' BGCOLOR="{tint}"' if tint else ""   # colour is the subtype group's; a derived column is marked in italics
        label = f"<B>{html.escape(col)}</B>" if is_pk else (f"<I>{html.escape(col)}</I>" if is_derived else html.escape(col))
        tags = ""
        if is_pk:
            tags += f' <FONT POINT-SIZE="8" COLOR="{C_HEADER}">PK</FONT>'
        if (name, col) in fk_cols:
            tags += f' <FONT POINT-SIZE="8" COLOR="{C_HEADER}">FK</FONT>'
        if is_derived:
            tags += ' <FONT POINT-SIZE="8" COLOR="#777777"><I>derived</I></FONT>'
        if group_name:
            tags += f' <FONT POINT-SIZE="8" COLOR="{C_GROUP_LABEL}"><I>{html.escape(group_name)}</I></FONT>'
        shown = types.get((name, col), col_type)
        return (f'<TR><TD ALIGN="LEFT"{bg}>{label}{tags}&nbsp;&nbsp;</TD>'
                f'<TD ALIGN="RIGHT"{bg}><FONT POINT-SIZE="9" COLOR="#777777">{html.escape(shown)}</FONT></TD></TR>')

    for name, cols in tables.items():
        rows = [f'<TR><TD COLSPAN="2" ALIGN="LEFT" BGCOLOR="{C_HEADER}">'
                f'<FONT COLOR="white" POINT-SIZE="12"><B>{html.escape(name)}</B></FONT></TD></TR>']
        by_col = {c: (c, t, pk) for c, t, pk in cols}
        grouped = {c for g in groups.get(name, {}).values() for c in g}
        for col, col_type, is_pk in cols:
            if col not in grouped:
                rows.append(row(name, col, col_type, is_pk))
        for i, ((disc, value), gcols) in enumerate(groups.get(name, {}).items()):
            tint = C_GROUP_TINTS[i % len(C_GROUP_TINTS)]
            disc_name = next((c for c, _, _ in cols if c.lower() == disc.lower()), disc)
            gname = disc_name.lower() if str(value).lower() in ("yes", "y", "true", "1") else str(value)   # a yes/no axis is named for the axis
            rows.append(f'<TR><TD COLSPAN="2" ALIGN="LEFT" BGCOLOR="{tint}"><FONT POINT-SIZE="9" COLOR="{C_GROUP_LABEL}">'
                        f'<B>{html.escape(gname)}</B>  ({html.escape(disc_name)} = {html.escape(str(value))})</FONT></TD></TR>')
            for col in gcols:
                if col in by_col:
                    rows.append(row(name, *by_col[col], tint=tint, group_name=gname))
        out.append(f'  "{name}" [label=<<TABLE BORDER="1" COLOR="#d9d9d9" CELLBORDER="0" '
                   f'CELLSPACING="0" CELLPADDING="5" BGCOLOR="{C_ROW}">' + "".join(rows) + '</TABLE>>];')
    for child, _, parent, _ in refs:
        if child in tables and parent in tables:
            out.append(f'  "{parent}" -> "{child}";')
    has_parent = {child for child, _, parent, _ in refs if parent != child and parent in tables}
    roots = [name for name in tables if name not in has_parent]
    if roots:   # tables with no parents go on the top row (dot would otherwise sink them toward their children)
        out.append("  { rank=min; " + "; ".join(f'"{r}"' for r in roots) + "; }")
    out.append("}")
    return "\n".join(out)


def _link(target: Path, report_dir: Path) -> str:
    return quote(Path(os.path.relpath(target.resolve(), report_dir.resolve())).as_posix())


def sec_data_model(root: Path, rules: list, report_dir: Path) -> list:
    lines = [f"## {title('data-model')}", ""] + text("data-model")
    dbml = root / "docs" / "db.dbml"
    custom = next((root / "docs" / f"db_diagram{ext}" for ext in (".png", ".svg", ".jpg", ".jpeg")
                   if (root / "docs" / f"db_diagram{ext}").is_file()), None)
    derived_rules = [r for r in rules if r["derive"]]
    derived = set()
    for each in derived_rules:
        if "." in each["derive"]:
            cls, attr = each["derive"].split(".", 1)
            derived.add((cls, attr))

    if custom is not None:
        lines.append(f"![db diagram]({_link(custom, report_dir)})")
        lines.append("")
        lines.append(f"_Diagram supplied by you: `{_rel(custom, root)}`. Keep it in step with "
                     f"`docs/db.dbml`; schema changes are not reflected in it automatically._")
    elif dbml.is_file():
        tables, refs = parse_dbml(dbml)
        try:
            groups = infer_subtype_groups(root)
        except Exception:   # a diagram without subtype groups is better than no diagram
            groups = {}
        try:
            types = model_types(root)
        except Exception:
            types = {}
        dot_text = build_dot(tables, refs, derived, groups, types)
        dot_path = report_dir / "db_diagram.generated.dot"
        svg_path = report_dir / "db_diagram.generated.svg"
        dot_path.write_text(dot_text, encoding='utf-8')
        if shutil.which("dot"):
            result = subprocess.run(["dot", "-Tsvg", str(dot_path), "-o", str(svg_path)],
                                    capture_output=True, text=True)
            if result.returncode == 0:
                lines.append(f"![db diagram]({_link(svg_path, report_dir)})")
                lines.append("")
                lines.extend(text("data-model-note"))
            else:
                lines.append(f"_Could not render the diagram: {_cell(result.stderr.strip()[:200])}_")
        else:
            lines.append("_Diagram not rendered: Graphviz `dot` is not installed (`brew install graphviz`). "
                         f"The graph source is in `{_rel(dot_path, root)}`._")
    else:
        lines.append("No `docs/db.dbml` found, and no `docs/db_diagram.png`. "
                     "Run `rebuild-from-database` to generate the dbml.")

    lines.append("")
    lines.append(f"### {title('derived-columns')}")
    lines.append("")
    lines.extend(text("derived-columns"))
    if not derived_rules:
        lines.append("None.")
        return lines
    lines += _fold_open(f"Show the {_n(len(derived_rules), 'derived column')} and their rules")
    lines.append("| Table | Column | Rule | Definition |")
    lines.append("|---|---|---|---|")
    for each in derived_rules:
        cls, _, attr = each["derive"].partition(".")
        lines.append(f"| {cls} | {attr} | {each['kind']} | {_code(each['text'])} |")
    lines += _fold_close()
    return lines


def sec_ontology(root: Path, report_dir: Path) -> list:
    """ the ontology (OWL, SHACL, column lineage) written by ontology_gv.py to docs/ontology/, or how to create it (2.35) """
    lines = [f"### {title('ontology')}", ""] + text("ontology") + [""]   # under Data Model, beside Derived columns
    folder = root / "docs" / "ontology"
    page = folder / f"{root.name}.html"
    files = sorted(p for p in folder.glob("*") if p.is_file()) if folder.is_dir() else []
    if page.is_file():
        lines.append(f"Open [{page.name}]({_link(page, report_dir)}) for the readable page. Files: "
                     + ", ".join(f"[{p.name}]({_link(p, report_dir)})" for p in files if p != page) + ".")
    else:
        lines.append("Not created yet for this project. To create it, ask your AI assistant: *create the ontology*. "
                     "It writes `docs/ontology/` (the OWL ontology, SHACL shapes, lineage as CSV and JSON, and a readable page).")
    lines += [""] + text("lineage-note")
    return lines


# ======================================================================================
#  Security (RBAC)
# ======================================================================================

def _parse_security(root: Path):
    """ (defaults, grants) from security/declare_security.py, or None if absent/unparseable.
        defaults: [(role, read, insert, update, delete)]; grants: [(table, role, filter, req)] """
    path = root / "security" / "declare_security.py"
    if not path.is_file():
        return None
    src = _read(path)
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None

    roles = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Roles":
            for stmt in node.body:
                if isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Constant):
                    for target in stmt.targets:
                        if isinstance(target, ast.Name):
                            roles[target.id] = stmt.value.value

    def role_of(node) -> str:
        text = _seg(src, node)
        if isinstance(node, ast.Attribute) and node.attr in roles:
            return roles[node.attr]
        return text.strip("\"'")

    defaults, grants = [], []
    src_lines = src.splitlines()
    for call in sorted((n for n in ast.walk(tree) if isinstance(n, ast.Call)), key=lambda n: n.lineno):
        if not isinstance(call.func, ast.Name):
            continue
        kw = {k.arg: k.value for k in call.keywords if k.arg}
        if call.func.id == "DefaultRolePermission":
            def flag(name):
                node = kw.get(name)
                return isinstance(node, ast.Constant) and bool(node.value)
            defaults.append((role_of(kw.get("to_role")) if "to_role" in kw else "?",
                             flag("can_read"), flag("can_insert"), flag("can_update"), flag("can_delete")))
        elif call.func.id == "Grant":
            flt = kw.get("filter_debug")
            if isinstance(flt, ast.Constant):
                flt_text = str(flt.value)
            else:
                flt_text = _body(src, kw["filter"]) if "filter" in kw else ""
            before = "\n".join(src_lines[max(0, call.lineno - 9): call.lineno])
            req = re.findall(r'§\s*(\d+)', before)
            grants.append((_tidy(_seg(src, kw.get("on_entity"))) if "on_entity" in kw else "?",
                           role_of(kw.get("to_role")) if "to_role" in kw else "?",
                           flt_text, f"§{req[-1]}" if req else ""))
    return defaults, grants


def _security_enabled(root: Path) -> bool:
    env = _read(root / "config" / "default.env")
    m = re.search(r'^\s*SECURITY_ENABLED\s*=\s*(\w+)', env, re.M)
    return (m.group(1).lower() in ("true", "yes", "1")) if m else False


def _security_provider(root: Path) -> str:
    """ which authentication provider the project uses ("Keycloak" or "SQL"), or "" if it cannot be told.
        Mirrors config/config.py: the class used is the KC_ alias if the SECURITY_PROVIDER string names keycloak
        (environment, config/default.env, else the literal in config.py), else the SQL_ alias.
        `add-auth --provider-type=X` rewrites the import lines, not the literal, so the imports decide. """
    cfg = _read(root / "config" / "config.py")
    value = os.environ.get("SECURITY_PROVIDER")
    if value is None:
        m = re.search(r'^\s*SECURITY_PROVIDER\s*=\s*(\w+)', _read(root / "config" / "default.env"), re.M)
        value = m.group(1) if m else None
    if value is None:
        m = re.search(r"""^\s*SECURITY_PROVIDER\s*=\s*(?:os\.getenv\(\s*['"]SECURITY_PROVIDER['"]\s*,\s*)?['"](\w+)['"]""", cfg, re.M)
        value = m.group(1) if m else ""
    alias = "KC_" if "keycloak" in value.lower() else "SQL_"
    m = re.search(r'^\s*from security\.authentication_provider\.(\w+)\.auth_provider import '
                  r'Authentication_Provider as ' + alias + 'Authentication_Provider', cfg, re.M)
    module = m.group(1).lower() if m else value.strip().lower()
    return "Keycloak" if "keycloak" in module else "SQL" if module in ("sql", "sqlite") else ""


def security_summary(root: Path) -> list:
    """ one line per Grant, for the requirement side-by-side """
    parsed = _parse_security(root)
    if not parsed:
        return []
    return [f"Grant on {table} to role {role}: {flt}" for table, role, flt, _ in parsed[1]]


def sec_security(root: Path) -> list:
    lines = [f"## {title('security')}", ""] + text("security")
    parsed = _parse_security(root)
    if parsed is None:
        lines.append("No (parseable) `security/declare_security.py`.")
        return lines
    defaults, grants = parsed
    enabled = _security_enabled(root)
    lines.append(f"**Security enabled: {'yes' if enabled else 'no'}** "
                 f"(`SECURITY_ENABLED` in `config/default.env`)."
                 + ("" if enabled else " The declarations below are not enforced until `genai-logic add-auth` is run."))
    lines.append("")
    lines.append(f"### {title('roles')}")
    lines.append("")
    lines.extend(text("roles"))
    if defaults:
        lines.append("| Role | Read | Insert | Update | Delete |")
        lines.append("|---|---|---|---|---|")
        mark = lambda v: "✅" if v else "—"
        for role, r, i, u, d in defaults:
            lines.append(f"| {_cell(role)} | {mark(r)} | {mark(i)} | {mark(u)} | {mark(d)} |")
    else:
        lines.append("None declared.")
    lines.append("")
    lines.append(f"### {title('grants')}")
    lines.append("")
    lines.extend(text("grants"))
    if grants:
        lines.append("| Table | Role | Filter | Requirement |")
        lines.append("|---|---|---|---|")
        for table, role, flt, req in grants:
            lines.append(f"| {_cell(table)} | {_cell(role)} | {_code(flt)} | {req} |")
    else:
        lines.append("None declared (`Grant`).")
    return lines


# ======================================================================================
#  Messages and APIs
# ======================================================================================

def _message_shape(root: Path, topic: str):
    for base in (root / "integration" / "kafka" / "message_formats",
                 *sorted((root / "docs" / "requirements").glob("*/message_formats"))):
        candidate = base / f"{topic}.json"
        if candidate.is_file():
            return candidate
    return None


def _is_model_ctor(call) -> str:
    """ 'models.Order(...)' / 'database.models.Order(...)' -> 'Order', else '' """
    func = call.func
    if isinstance(func, ast.Attribute) and func.attr[:1].isupper():
        owner = func.value
        if (isinstance(owner, ast.Name) and owner.id == "models") or \
                (isinstance(owner, ast.Attribute) and owner.attr == "models"):
            return func.attr
    return ""


def _import_map(tree) -> dict:
    """ imported name -> dotted module, from every 'from x import y' in the file (incl. inside functions) """
    names = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            for alias in node.names:
                names[alias.asname or alias.name] = node.module
    return names


PROJECT_PACKAGES = ("integration", "logic", "api")


def constructed_tables(root: Path, tree, fn, seen: set = None, depth: int = 4) -> set:
    """ tables whose rows a function constructs (models.X(...)), following calls to functions in the
        same file and in project modules it imports (integration/, logic/, api/). Unresolved calls
        add nothing: better a blank than a guess. """
    seen = seen if seen is not None else set()
    result = set()
    if fn is None or depth <= 0:
        return result
    functions = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    imports = _import_map(tree)
    for call in (n for n in ast.walk(fn) if isinstance(n, ast.Call)):
        table = _is_model_ctor(call)
        if table:
            result.add(table)
            continue
        if not isinstance(call.func, ast.Name):
            continue
        name = call.func.id
        if name in functions and functions[name] is not fn and (id(tree), name) not in seen:
            seen.add((id(tree), name))
            result |= constructed_tables(root, tree, functions[name], seen, depth - 1)
        elif name in imports and imports[name].split(".")[0] in PROJECT_PACKAGES:
            path = root / (imports[name].replace(".", "/") + ".py")
            if path.is_file():
                try:
                    other = ast.parse(_read(path))
                except SyntaxError:
                    continue
                target = next((n for n in ast.walk(other)
                               if isinstance(n, ast.FunctionDef) and n.name == name), None)
                if target is not None and (id(other), name) not in seen:
                    seen.add((id(other), name))
                    result |= constructed_tables(root, other, target, seen, depth - 1)
    return result


def collect_messages(root: Path, rules: list, report_dir: Path) -> list:
    """ Kafka topics (in/out) and HTTP endpoints, as dicts: direction, channel, name, handler, desc,
        tables, shape, file """
    rows = []

    sub_dir = root / "integration" / "kafka" / "kafka_subscribe_discovery"
    for each in sorted(sub_dir.glob("*.py")) if sub_dir.is_dir() else []:
        if each.name in SKIP_FILES:
            continue
        src = _read(each)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        functions = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        for m in re.finditer(r'@bus\.handle\(\s*[\'"]([^\'"]+)[\'"]\s*\)\s*\n\s*def\s+(\w+)', src):
            topic, fn = m.group(1), m.group(2)
            shape = _message_shape(root, topic)
            rows.append({"direction": "in", "channel": "Kafka", "name": topic, "handler": f"{fn}()",
                         "desc": _doc1(functions.get(fn)) or "(no docstring)",
                         "tables": ", ".join(sorted(constructed_tables(root, tree, functions.get(fn)))),
                         "shape": shape, "file": _rel(each, root)})

    topic_patterns = (r'topic\s*=\s*[\'"]([^\'"]+)[\'"]', r'[\'"]topic[\'"]\s*:\s*[\'"]([^\'"]+)[\'"]')
    for each in rules:
        if each["how"].startswith("event"):
            # only this event's own code: its function and its Rule.* call (never the rest of the file,
            # which may hold other events that publish elsewhere, or none)
            src = each.get("fn_src", "") + "\n" + each.get("call_src", "")
            m = next((x for x in (re.search(p, src) for p in topic_patterns) if x), None)
            if m:
                rows.append({"direction": "out", "channel": "Kafka", "name": m.group(1),
                             "handler": _tidy(each["text"]), "desc": each["desc"], "tables": "",
                             "shape": _message_shape(root, m.group(1)), "file": each["file"]})

    api_dir = root / "api" / "api_discovery"
    for each in sorted(api_dir.glob("*.py")) if api_dir.is_dir() else []:
        if each.name in API_STUB_FILES:
            continue
        src = _read(each)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
            for dec in fn.decorator_list:
                if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) \
                        and dec.func.attr == "route" and dec.args and isinstance(dec.args[0], ast.Constant):
                    methods = "GET"
                    for kw in dec.keywords:
                        if kw.arg == "methods":
                            methods = ",".join(_seg(src, kw.value).strip("[]\"' ").replace("'", "").split(","))
                    rows.append({"direction": "in", "channel": "HTTP", "name": f"{methods} {dec.args[0].value}",
                                 "handler": f"{fn.name}()", "desc": _doc1(fn) or "(no docstring)",
                                 "tables": "", "shape": None, "file": _rel(each, root)})
        # custom API methods: @jsonapi_rpc on a safrs class method is served at /api/<Class>/<method>
        for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
            for fn in (n for n in cls.body if isinstance(n, ast.FunctionDef)):
                for dec in fn.decorator_list:
                    target = dec.func if isinstance(dec, ast.Call) else dec
                    called = target.id if isinstance(target, ast.Name) else \
                        target.attr if isinstance(target, ast.Attribute) else ""
                    if called != "jsonapi_rpc":
                        continue
                    methods = "POST"
                    for kw in (dec.keywords if isinstance(dec, ast.Call) else []):
                        if kw.arg == "http_methods":
                            methods = ",".join(_seg(src, kw.value).strip("[]\"' ").replace("'", "").split(","))
                    rows.append({"direction": "in", "channel": "HTTP", "name": f"{methods} /api/{cls.name}/{fn.name}",
                                 "handler": f"{fn.name}()", "desc": _doc1(cls) or _doc1(fn) or "(no docstring)",
                                 "tables": "", "shape": None, "file": _rel(each, root)})
        # EAI debug endpoints: registered inside integration/system/EaiDebug.py, so the project file has no route decorator
        debug = {"register_consume_debug": ("topic", "GET /consume_debug/{key}",
                                            "EAI debug (development only, no authentication): sends the message in ?file= "
                                            "to the topic, live through Kafka or simulated"),
                 "register_queue_reset": ("name", "POST /consume_debug/{key}/reset",
                                          "EAI debug (development only, destructive): purges the messages in the "
                                          "pipeline's topics")}
        for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
            called = call.func.id if isinstance(call.func, ast.Name) else \
                call.func.attr if isinstance(call.func, ast.Attribute) else ""
            if called not in debug:
                continue
            arg_name, route, desc = debug[called]
            given = {kw.arg: kw.value for kw in call.keywords}.get(arg_name)
            if given is None and len(call.args) > 1:
                given = call.args[1]            # register_*(app, <topic or name>, ...)
            if isinstance(given, ast.Constant) and isinstance(given.value, str):
                rows.append({"direction": "in", "channel": "HTTP", "name": route.format(key=given.value),
                             "handler": f"{called}()", "desc": desc,
                             "tables": "", "shape": None, "file": _rel(each, root)})
    return rows


def _test_text(root: Path) -> str:
    """ all feature and step text, to see which topics and endpoints the tests mention """
    base = root / "test" / "api_logic_server_behave" / "features"
    parts = [_read(p) for p in sorted(base.rglob("*")) if p.suffix in (".feature", ".py")] if base.is_dir() else []
    return "\n".join(parts)


def kafka_server(root: Path) -> str:
    """ the Kafka broker address in use (environment, else config/default.env), or "" when KAFKA_SERVER is not set:
        the platform then runs Kafka in fallback mode (no producer or consumer; /consume_debug is the test path) """
    value = os.environ.get("KAFKA_SERVER")
    if value is None:
        env = root / "config" / "default.env"
        for line in (_read(env).splitlines() if env.is_file() else []):
            m = re.match(r'^\s*KAFKA_SERVER\s*=\s*(.*?)\s*$', line)
            if m:
                value = m.group(1)
    value = (value or "").strip().strip('"\'')
    return "" if value in ("", "None") else value


def delivery_modes(root: Path) -> dict:
    """ how the last test run delivered Kafka messages: {'Feature / Scenario': {'mode': 'live'|'simulated',
        'broker': ...}}, written by the steps to test/api_logic_server_behave/logs/delivery_modes.json; {} if none """
    path = root / "test" / "api_logic_server_behave" / "logs" / "delivery_modes.json"
    if not path.is_file():
        return {}
    try:
        import json
        raw = json.loads(_read(path))
    except ValueError:
        return {}
    return {k: (v if isinstance(v, dict) else {"mode": v}) for k, v in raw.items()}


def kafka_delivery(root: Path, tests_text: str) -> tuple:
    """ ('live' | 'simulated' | 'mixed', broker): how the tests reached Kafka. From the run's own record when there is
        one; else tests that call /consume_debug are simulated; else KAFKA_SERVER decides """
    modes = delivery_modes(root)
    if modes:
        kinds = {v.get("mode") for v in modes.values()}
        broker = next((v.get("broker") for v in modes.values() if v.get("broker")), "") or kafka_server(root)
        return ("live" if kinds == {"live"} else "simulated" if kinds == {"simulated"} else "mixed"), broker
    if "consume_debug" in tests_text:
        return "simulated", ""
    server = kafka_server(root)
    return ("live", server) if server else ("simulated", "")


def _mentions(name: str, text: str) -> bool:
    key = name.split()[-1].rstrip("/").split("/")[-1]
    return bool(key and re.search(rf'(?<![\w]){re.escape(key)}(?![\w])', text))


def _tests_name(name: str, text: str, kafka: dict = None) -> str:
    """ does any test mention this topic or endpoint? (a mention is not proof of delivery, but no mention is).
        kafka: for a Kafka row, {'mode': 'live'|'simulated'|'mixed', 'publish': bool} """
    mentioned = _mentions(name, text)
    if kafka is None:
        return "✅" if mentioned else "⚠ no test mentions it"
    if kafka["publish"]:      # an outbound message the tests check in the server log, not on the topic
        return "⚠ message checked in the log, not on the topic" if mentioned else "⚠ no test mentions it"
    if kafka["mode"] == "live":
        return "✅ live"      # the live scenarios cannot pass unless the consumers ran
    if mentioned:
        return "⚠ simulated (no broker)" if kafka["mode"] == "simulated" else "⚠ mixed: live and simulated"
    return "⚠ no test mentions it"


def sec_messages(root: Path, rows: list, req_by_file: dict, report_dir: Path) -> list:
    lines = [f"## {title('messages')}", ""] + text("messages")
    if not rows:
        lines.append("No Kafka topics or custom API endpoints found.")
        return lines
    tests_text = _test_text(root)
    check = bool(tests_text.strip())
    kafka = any(m["channel"] == "Kafka" for m in rows)
    mode, server = kafka_delivery(root, tests_text) if kafka else ("simulated", "")
    if kafka:
        lines.extend(text("kafka-mode-live", server=server or "broker") if mode == "live" else
                     text("kafka-mode-mixed", server=server or "broker") if mode == "mixed" else text("kafka-mode-simulated"))
    # the status column is next to the name, so it is still visible when a wide table is cut off
    lines.append("| Direction | Channel | Name |" + (" Tests mention it |" if check else "")
                 + " Handler | Tables created | Message shape | Requirement |")
    lines.append("|---|---|---|" + ("---|" if check else "") + "---|---|---|---|")
    for m in rows:
        shape = f"[{m['name']}.json]({_link(m['shape'], report_dir)})" if m["shape"] else ""
        handler = f"`{m['handler']}` - {m['desc']}" if m["direction"] == "in" else f"{m['handler']} - {m['desc']}"
        kafka_row = {"mode": mode, "publish": m["direction"] == "out" and not m["name"].endswith("_processed")} \
            if m["channel"] == "Kafka" else None
        lines.append(f"| {'➡ in' if m['direction'] == 'in' else '⬅ out'} | {m['channel']} | `{_cell(m['name'])}` |"
                     + (f" {_tests_name(m['name'], tests_text, kafka_row)} |" if check else "")
                     + f" {_cell(handler)} | {_cell(m['tables'])} | {shape} | "
                     f"{_cell('; '.join(req_by_file.get(m['file'], [])))} |")
    lines.append("")
    if check:
        lines.extend(text("tests-mention-note"))
    lines.extend(text("messages-note"))
    for topic in sorted({m["name"] for m in rows if m["channel"] == "Kafka" and m["shape"]}):
        shape = _message_shape(root, topic)
        lines.append("")
        lines.append("<details markdown>")
        lines.append(f"<summary>Message shape: {topic}</summary>")
        lines.append("")
        lines.append("```json")
        lines.append(_read(shape).rstrip())
        lines.append("```")
        lines.append("</details>")
    return lines


# ======================================================================================
#  Project summary (from readme, else from the creation prompt)
# ======================================================================================

SUMMARY_LINE_CAP = 15
SUMMARY_PLACEHOLDER_TEXT = ("PROJECT_SUMMARY_PLACEHOLDER", "have not been summarized yet")
INFERRED_PROMPT = re.compile(r'^\s*Create a project providing an admin app and JSON:API for database', re.I)
""" the one-liner `genai-logic create` writes when no real prompt exists - boilerplate, not a summary """


def _clean_markdown(lines: list) -> list:
    """ drop front matter, html comments, <style> blocks, images and &nbsp; spacers; collapse blanks """
    out = []
    in_comment = in_style = in_front = False
    for i, line in enumerate(lines):
        stripped = line.strip()
        if i == 0 and stripped == "---":
            in_front = True
            continue
        if in_front:
            if stripped == "---":
                in_front = False
            continue
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if stripped.startswith("<!--"):
            if "-->" not in line:
                in_comment = True
            continue
        if in_style:
            if "</style>" in line:
                in_style = False
            continue
        if stripped.startswith("<style"):
            if "</style>" not in line:
                in_style = True
            continue
        if re.match(r'^!\[.*\]\(.*\)\s*$', stripped) or stripped.startswith("<figure") \
                or stripped.startswith("<img") or stripped in ("&nbsp;", "&nbsp;&nbsp;"):
            continue
        if not stripped and out and not out[-1].strip():
            continue
        out.append(line.rstrip())
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def _cap(lines: list, cap: int = SUMMARY_LINE_CAP) -> tuple:
    """ first ~cap non-blank lines, cut at a paragraph boundary when that keeps most of them.
        returns (lines, was_cut) """
    count = 0
    for i, line in enumerate(lines):
        if line.strip():
            count += 1
        if count > cap:
            kept = lines[:i]
            last_blank = max((j for j, l in enumerate(kept) if not l.strip()), default=-1)
            if last_blank >= cap // 3:
                kept = kept[:last_blank]
            while kept and not kept[-1].strip():
                kept.pop()
            return kept, True
    return lines, False


def _readme_summary(path: Path) -> list:
    """ body of the first Summary/Overview heading (h1-h3) in a readme, or [] """
    lines = _clean_markdown(_read(path).splitlines())
    in_fence = False
    heads = []
    for i, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_fence = not in_fence
        m = re.match(r'^(#{1,3})\s+(.*?)\s*$', line)
        if m and not in_fence:
            heads.append((i, len(m.group(1)), m.group(2)))
    for n, (i, level, title) in enumerate(heads):
        if not re.search(r'summary|overview', title, re.I):
            continue
        end = len(lines)
        for j, lvl, _ in heads[n + 1:]:
            if lvl <= level:
                end = j
                break
        body = _clean_markdown(lines[i + 1:end])
        while body and (not body[-1].strip() or re.match(r'^\s*(-{3,}|\*{3,}|_{3,})\s*$', body[-1])):
            body.pop()   # a section-ending horizontal rule is not part of the summary
        text = "\n".join(body)
        if body and not any(p in text for p in SUMMARY_PLACEHOLDER_TEXT):
            return body
    return []


def _prompt_summary(path: Path) -> list:
    """ the creation prompt, minus // comments and the inferred one-liner, or [] """
    raw = _read(path).splitlines()
    fences = [i for i, l in enumerate(raw) if l.strip().startswith("```")]
    if len(fences) >= 2:                    # the prompt copied verbatim inside a fence: read only the copy
        raw = raw[fences[0] + 1:fences[-1]]
    lines = [l.rstrip() for l in raw if not l.strip().startswith("//")]
    lines = _clean_markdown(lines)
    text = "\n".join(lines).strip()
    if not text or INFERRED_PROMPT.match(text):
        return []
    return lines


def project_summary(root: Path, report_dir: Path) -> list:
    """ markdown lines for an 'About this project' block, or [] if nothing usable.
        order: readme Summary/Overview section -> creation prompt """
    to_root = Path(os.path.relpath(root, report_dir)).as_posix()

    def fix_links(lines):
        pattern = re.compile(r'\]\((?!https?:|#|mailto:|/)([^)\s]+)\)')
        return [pattern.sub(lambda m: f"]({quote(to_root + '/' + m.group(1), safe='/#?=&:%')})", l) for l in lines]

    for name in ("readme.md", "readme_standard.md"):
        path = root / name
        if path.is_file():
            body = _readme_summary(path)
            if body:
                kept, cut = _cap(body)
                link = f"{to_root}/{name}"
                out = [f"**About this project** _(from [{name}]({quote(link)}))_", ""] + fix_links(kept)
                if cut:
                    out += ["", f"_… [more in {name}]({quote(link)})_"]
                return out
    prompt = root / "docs" / "requirements" / "project_creation_prompt.md"
    if prompt.is_file():
        body = _prompt_summary(prompt)
        if body:
            kept, cut = _cap(body)
            link = f"{to_root}/docs/requirements/project_creation_prompt.md"
            out = [f"**About this project** _(the prompt it was created from: "
                   f"[project_creation_prompt.md]({quote(link)}))_", ""]
            out += [("> " + l + "  ") if l.strip() else ">" for l in kept]
            if cut:
                out += ["", f"_… [more in project_creation_prompt.md]({quote(link)})_"]
            return out
    return []


def _fold_open(summary: str) -> list:
    """ start a closed fold: detail for the team, so it does not bury the summary for everyone else """
    return ["", "<details markdown>", f"<summary>{summary}</summary>", ""]


def _fold_close() -> list:
    return ["", "</details>", ""]


TLDR_IMAGE_WIDTH = 400
""" px: the key image floats right of the TL;DR text (GitHub drops the float and shows it full width) """


def _labeled_paragraph(lines: list, label: str) -> list:
    """ the paragraph that starts with **<label>:** (up to the next blank line), or [] """
    for i, line in enumerate(lines):
        if re.match(rf"^\s*\*\*{re.escape(label)}:?\*\*", line, re.I):
            para = []
            for each in lines[i:]:
                if not each.strip():
                    break
                para.append(each.strip())
            return para
    return []


def _first_figure(lines: list) -> list:
    """ the first image (markdown or <img>) or mermaid diagram in lines, or [] """
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("![") or s.startswith("[![") or s.startswith("<img"):
            return [s]
        if s.startswith("```mermaid"):
            fig = [s]
            for each in lines[i + 1:]:
                fig.append(each.rstrip())
                if each.strip().startswith("```"):
                    return fig
            return []
    return []


def project_tldr(root: Path, report_dir: Path) -> list:
    """ the readme's TL;DR, for the top of the report: its "What it is" and "How it's created" paragraphs and its
        key image, floated right. Read from the first <blockquote> in readme.md (the project and sample convention,
        Dec 2026; "What to learn from it" is for samples, and is left out). [] if the readme has none. """
    to_root = Path(os.path.relpath(root, report_dir)).as_posix()
    pattern = re.compile(r'\]\((?!https?:|#|mailto:|/)([^)\s]+)\)')
    img_src = re.compile(r'(<img[^>]*\bsrc=")(?!https?:|/)([^"]+)"')

    def fix_links(lines):
        lines = [pattern.sub(lambda m: f"]({quote(to_root + '/' + m.group(1), safe='/#?=&:%')})", l) for l in lines]
        return [img_src.sub(lambda m: f'{m.group(1)}{quote(to_root + "/" + m.group(2), safe="/#?=&:%")}"', l)
                for l in lines]

    for name in ("readme.md", "readme_standard.md"):
        path = root / name
        if not path.is_file():
            continue
        m = re.search(r'^<blockquote>\s*$(.*?)^</blockquote>', _read(path), re.S | re.M)
        if not m:
            continue
        body = m.group(1).splitlines()
        what = _labeled_paragraph(body, "What it is")
        if not what or "TLDR_WHAT_IT_IS" in " ".join(what):     # the base readme's token, not yet filled by create
            continue
        how = _labeled_paragraph(body, "How it's created") or _labeled_paragraph(body, "How it was created")
        if "TLDR_HOW_CREATED" in " ".join(how):
            how = []
        figure = _first_figure(body)
        out = ["<blockquote>", "",
               f"**About this system** _(from [{name}]({quote(to_root + '/' + name)}))_", ""]
        if figure:
            out += [f'<div style="float: right; width: {TLDR_IMAGE_WIDTH}px; margin: 0 0 0.5em 1.5em;" markdown>', ""]
            out += fix_links(figure) + ["", "</div>", ""]
        out += fix_links(what) + [""]
        if how:
            out += fix_links(how) + [""]
        if figure:
            out += ['<div style="clear: both;"></div>', ""]
        out += ["</blockquote>", "", "&nbsp;", ""]   # space before the text that follows (a blockquote has no bottom margin)
        return out
    return []


def integration_diagram(rows: list, project: str, n_rules: int) -> list:
    """ a Mermaid diagram of what flows in and out: Kafka topics and HTTP endpoints, around the system and its rules.
        Built from the Messages and APIs rows, so it is exactly that table, drawn. [] if there are none. """
    if not rows:
        return []

    def q(label: str) -> str:   # a quoted Mermaid label (< > would be read as HTML)
        return '"' + label.replace('"', '#quot;').replace('<', '#lt;').replace('>', '#gt;') + '"'

    rows = [r for r in rows if "consume_debug" not in r.get("name", "")]   # test hooks, not traffic
    # a topic the system both publishes and consumes is an internal step, not something crossing its edge (2.33)
    kafka_names = lambda d: {r["name"] for r in rows if r.get("channel") == "Kafka" and r.get("direction") == d}
    internal = sorted(kafka_names("in") & kafka_names("out"))
    rows = [r for r in rows if not (r.get("channel") == "Kafka" and r["name"] in internal)]
    ins = [r for r in rows if r.get("direction") == "in"]
    outs = [r for r in rows if r.get("direction") == "out"]
    lines = ["```mermaid", "flowchart LR"]
    lines.append(f'    sys[["{project}<br/>{n_rules} rules, enforced at every commit"]]')
    lines.append(f'    app({q("Admin App, JSON:API, agents")}) --> sys')
    kafka_in = [r for r in ins if r.get("channel") == "Kafka"]
    http = [r for r in ins if r.get("channel") != "Kafka"]
    http_reads = [r for r in http if r["name"].split()[0].upper() == "GET"]    # data out, on request
    http_in = [r for r in http if r not in http_reads]
    for i, r in enumerate(kafka_in):
        lines.append(f'    kin{i}[/{q("Kafka: " + r["name"])}/] --> sys')
    if len(http_in) > 6:   # too many to draw one by one: one node, the table lists them
        lines.append(f'    hin({q(f"{len(http_in)} custom API endpoints")}) --> sys')
    else:
        for i, r in enumerate(http_in):
            lines.append(f'    hin{i}({q(r["name"])}) --> sys')
    # reads, one node per file, named for its purpose (dashboard_services.py -> "Dashboard"), with its routes (2.33)
    by_file = {}
    for r in http_reads:
        by_file.setdefault(r.get("file", ""), []).append(r)
    for i, (file, group) in enumerate(by_file.items()):
        stem = Path(file).stem if file else "reads"
        purpose = re.sub(r'_(services?|api|routes?)$', '', stem).replace("_", " ").strip().capitalize() or "Reads"
        routes = ", ".join(sorted({re.sub(r'/<[^>]*>', '/…', r["name"].split(maxsplit=1)[-1]) for r in group}))
        lines.append(f'    sys -.-> hget{i}({q(purpose + ": " + routes)})')
    for i, r in enumerate(outs):
        label = ("Kafka: " if r.get("channel") == "Kafka" else "") + r["name"]
        lines.append(f'    sys --> kout{i}[/{q(label)}/]')
    lines.append("```")
    if internal:
        lines += ["", f"_Not drawn: {', '.join('`' + t + '`' for t in internal)}, which the system both publishes and "
                      f"consumes (an internal step; see the table)._"]
    return lines


# ======================================================================================
#  Assembly
# ======================================================================================

def _slug(title: str) -> str:
    """ github heading anchor """
    slug = re.sub(r'[^\w\- ]', '', title.lower())
    return slug.strip().replace(" ", "-")


DEFAULT_TEMPLATE = '''<!-- Text for the report, laid out in the report's own order, so you can read it top to bottom against the report.
     The text under a heading, and each block introduced by a comment line  text: name, replaces the built-in text.
     Leave one out to keep the built-in text, or leave it empty to show nothing.
     Grey lines starting with  > ⚙ generated:  show where generated content (tables, counts, logs) appears; they are fixed.
     To rename a section, put a comment line  title: New Name  under its heading.
     The first heading (single #) is the report's title, with a subtitle under it. Double curly braces are filled in by the generator. -->

# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*

<!-- text: cover -->
This report is generated from the project's own files: its requirements, the rules and integrations built from them, and the tests that check them. Nothing in it is written by hand. Open **Background** (below the summary) for what the terms mean, how to read the report, and what it does and does not establish.

> ⚙ generated: project line (name, date, rule and test counts, generator version), last test run, and a banner if any scenario failed

## At a Glance

<!-- (no introduction by default; add one here) -->

> ⚙ generated: verdict and scorecard (status, requirements, tests, last run, rules, security, messages)

<!-- text: scorecard-note -->
_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._

> ⚙ generated: About this project (from the project's readme)

<!-- text: background -->
<details markdown>
<summary>Background: what this report is, and how to read it</summary>

**What a requirement is**

A **requirement** is a statement of business behavior, written in plain language: a block of the original prompt ("Requirement Check Credit:" and its numbered statements), or a Gherkin feature (Given / When / Then). It lives in the project at `docs/requirements/<name>/requirements.md`. The system is built from these requirements, and this report is organized around them. Requirements can be grouped into a **use case** (for example *Place Order*, with the requirements *Check Credit* and *App Integration*); the report reads the use case from the logic folder that implements the requirement, or from the prompt's context phrase, and shows none when none is specified.

**How the system was built**

1. **Requirements** state what the system must do.
2. **Rules and integrations** implement them. A *rule* is a declaration about the data (for example, "a customer's balance is the sum of the unshipped order totals, and must not exceed the credit limit"). Rules are not called by code: the engine enforces them on every commit, whether the change came from the Admin App, the API, or a message. *Integrations* are the API endpoints and Kafka topics.
3. **Tests** (Behave scenarios) drive the running system the way any client would and check the outcome.
4. **This report** connects them: each requirement, to the rules and handlers that implement it, to the tests that exercise it, to the logic log that shows which rules ran.

**How to read it**

| If you are... | Start with | Look for |
|---|---|---|
| Business owner | *Requirements in detail* | The requirement text, then the **Tests** line under it: does a test exist, and did it pass? |
| Auditor | *Coverage summary*, *Rule coverage by tests*, *Messages and APIs* | Gaps (untested, untraced), the date of the last test run, and how each rule was shown to run |
| Developer | *Tests and Results* | Each scenario's logic log: every rule that ran, in order, with old and new values |

**What this report establishes, and what it does not**

**It establishes**
- Which files and rules implement each requirement, read from the project's source.
- Which scenarios ran at the last test run, and whether each passed.
- Which rules the engine reported running in each scenario's logic log.

**It does not establish**
- That a requirement is complete or correct. It traces what was written down.
- That a rule took effect because it appears in a log. An event runs on every commit of its class and decides for itself whether to act.
- That a constraint was exercised, unless a scenario made it reject a transaction. A constraint appears in the log only when it rejects.
- That a message reached a broker or an endpoint, unless a test step looks for it there. The *Messages and APIs* table flags channels no test mentions.
- That the results are current. They are as old as the last test run, shown in the header, and the header warns if files changed after it.
- Which version of a requirement the code was built against, or which clause of a requirement a given rule serves.

**Terms**

| Term | Meaning |
|---|---|
| Process | An optional business area grouping use cases (for example Order to Cash, HR); read from the top logic folder when the logic is three levels deep. |
| Use case | An optional group of related requirements (for example Place Order); read from the logic folder, or the prompt's context phrase. |
| Requirement | A statement of business behavior, as a prompt block or a Gherkin feature; the unit this report traces. |
| Rule | A declaration about data (sum, count, formula, copy, constraint) that the engine enforces at every commit. |
| Event | Python code the engine calls when a row of a given class changes (for example, to publish a message). |
| Handler | Code that serves an API endpoint or consumes a Kafka topic. |
| Scenario | One Behave test: a short Given / When / Then script run against the live API. |
| Logic log | The engine's record of every rule it ran in a transaction, nested to show cascades (an Item change adjusts its Order, which adjusts its Customer). |
| Phase | The step of a commit: ROW LOGIC (derivations, constraints), COMMIT LOGIC (checks that need finished totals), AFTER_FLUSH LOGIC (events that need database-assigned keys, such as publishing). |
| Seen | The engine reported running the rule in that scenario's log. |

</details>

## Contents

<!-- (no introduction by default; add one here) -->

> ⚙ generated: one link per section above

## Requirements Coverage

Traceability here is **forward** (requirement, to the rules, handlers and grants that implement it, to the tests that exercise it) and **backward** (implementation and tests, to the requirement they serve). Anything with no requirement is listed as untraced, and every requirement with no implementation or no test is listed as a gap. Links are made by the requirement names, `Feature:` names and `§N` tags that requirements, code and tests carry.

### Coverage summary

> ⚙ generated: coverage summary table

<!-- text: coverage-note -->
_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>

### Traceability matrix

<!-- text: intro -->
This is the requirements traceability matrix (RTM) that auditors expect: each requirement, what implements it, and the tests that cover it. The sections that follow go further, with the logs that show the rules ran.

> ⚙ generated: matrix: requirement, implemented by, rules, tests

### Rule coverage by tests

> ⚙ generated: table: rule, requirement, scenarios where the engine's log shows it

<!-- text: rule-coverage-note -->
_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>

### Requirements in detail

> ⚙ generated: rule counts for the project

<!-- text: inventory-note -->
Each requirement below is shown with the rules that implement it. **The rules are what runs:** the engine enforces them on every change to the data, from every source (Admin App, API, messages), so they cannot be skipped. Read a requirement beside its rules, and you have traced it from business policy to the running system.

<!-- text: detail-intro -->
_Declarative rules are shown exactly as declared. Events are Python code: the report shows what each one says it does (its docstring), not an analysis of the code. Where a logic diagram is shown, click it to see how the rules connect._

<!-- text: diagrams-howto -->
<details markdown>
<summary>{{diagram_title}}</summary>

Needs Graphviz (`brew install graphviz`). Tell your AI assistant:

```
create logic diagram for each requirement
```

or run this from the project root:

```
python docs/generators/logic_diagram_gv.py --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;

> ⚙ generated: one "#### §N requirement" block per requirement: its text, its rules and handlers, and a fold with its logic diagram

#### Rules not traced to a requirement

> ⚙ generated: table of rules that no requirement claims

## Data Model

<!-- (no introduction by default; add one here) -->

> ⚙ generated: database diagram

<!-- text: data-model-note -->
_Generated from `docs/db.dbml` (parents above children; derived columns are in italics, with a "derived" tag; subtype groups are tinted). To use your own layout, save it as `docs/db_diagram.png`._

### Derived columns

> ⚙ generated: table of derived columns and their rules

### Ontology and Lineage

<!-- text: ontology -->
The ontology describes this system's data for other tools, in the W3C standards OWL and SHACL: the classes, their subtypes and properties, every rule, and column-level lineage (which columns each value is computed from). It is generated from the models, rules and requirements, so it cannot drift from them. It describes; the rules engine enforces.

> ⚙ generated: link to the ontology page, or how to create it

<!-- text: lineage-note -->
**Heads-up: lineage for your data catalog.** Export of this lineage to [OpenLineage](https://openlineage.io), the open standard that data catalogs import (for example Google Cloud Knowledge Catalog, Atlan and Marquez), is planned. **Why you might want it:** a catalog usually infers lineage from SQL and pipelines, while rules declare it, so the catalog's impact analysis ("what is affected if this column changes?") becomes exact.

## Security (RBAC)

<!-- (no introduction by default; add one here) -->

> ⚙ generated: security status

### Roles and CRUD (DefaultRolePermission)

> ⚙ generated: table

### Row-level grants (Grant)

> ⚙ generated: table

## Messages and APIs

<!-- (no introduction by default; add one here) -->

<!-- text: kafka-mode-simulated -->
**Kafka mode: simulated (no broker).** `KAFKA_SERVER` is not set, so no Kafka consumer or producer runs. The tests deliver inbound messages by calling `/consume_debug`, which runs the same parse-and-save function the live consumer uses, so lookups, rules and the saved message are exercised, but Kafka delivery itself is not. Outbound messages are built and logged, not sent. To test with a real broker, set `KAFKA_SERVER` and `KAFKA_CONSUMER_GROUP` (see `integration/kafka/kafka_readme.md`).

<!-- text: kafka-mode-live -->
**Kafka mode: live ({{server}}).** The tests sent inbound messages through a real broker: `/consume_debug` published them to topic `order_b2b`, the server's consumers processed them, and the tests then checked the results. Outbound `order_shipping` messages are checked in the server log, not read back from the topic.

<!-- text: kafka-mode-mixed -->
**Kafka mode: mixed.** Some scenarios sent messages through a live broker ({{server}}) and some were simulated through `/consume_debug`. The Scenario names and the table below say which.

> ⚙ generated: messages and APIs table

<!-- text: tests-mention-note -->
_"Tests mention it" checks the test sources, not delivery._

<details markdown>
<summary>How to read this column</summary>

A passing scenario proves a message reached a topic or an endpoint only if its steps look for it there. A handler that ran (see the logic log) is weaker evidence than a step that consumes the message. Channels no test mentions are flagged.

</details>

<!-- text: messages-note -->
<details markdown>
<summary>How to read this table</summary>

Topics and endpoints are read from the discovery folders. The condition that triggers an outbound message lives in Python (see the rules under each requirement); here it is described by the handler's docstring. "Tables created" lists rows the handler's code constructs, following its calls within the project; blank means none were found, not that none exist.

</details>

> ⚙ generated: message shapes (one fold per topic)

## Tests and Results

> ⚙ generated: pass/fail status line

<!-- text: intro -->
These are Behave scenarios. Each one drives the running API the way any client would (create an order, change a quantity, ship it) and checks the result.

**The logic log** is what makes them more than pass/fail. Business rules run inside the server on every commit, so the server records exactly what they did, and this report embeds that record for each scenario. Two things to look for:

1. **It shows every rule that runs.** Each line is one rule execution, with the row's state, old and new values. You see not just that a test passed, but which rules ran and what each one changed.
2. **The nesting shows multi-table chaining.** Indentation follows the cascade: a change to an Item adjusts its Order, which adjusts its Customer.

<details markdown>
<summary>How to read the logic log</summary>

Open a scenario's "Rules exercised and logic log" block to see it. The log is shown in full, attribute values included, because those values are what you diagnose from when a rule produces an unexpected result.

To read a log line:

```
....Order[16] {Update - Adjusting order: amount_total} id: 16, customer_id: 19, amount_total:  [0.0-->] 90.0
```

- The leading dots are the depth in the cascade: Item (2 dots), its Order (4), its Customer (6).
- `Order[16]` is the row; `{...}` is the rule or action that ran; the rest is the row's attribute values at that step.
- `[0.0-->] 90.0` marks a value the rules changed, with its old and new value.
- The log is in phases: **ROW LOGIC** (derivations and constraints, as rows change), **COMMIT LOGIC** (checks that need the finished aggregates), and **AFTER_FLUSH LOGIC** (events that need database-assigned keys, such as the Kafka publish).

More: [Logic Log](https://apilogicserver.github.io/Docs/Logic-Debug/#logic-log).

</details>

&nbsp;

<!-- text: tests-howto -->
<details markdown>
<summary>{{howto_title}}</summary>

**1. Have AI create them.** This project's context tells your AI assistant how (`.github/copilot-instructions.md`, `docs/context/testing.md`). Just say:

```
create tests from rules
```

The assistant reads `database/models.py`, the logic files and the custom APIs, then writes `.feature` files and step implementations under `test/api_logic_server_behave/features/`. Then say `run the tests` and `run the requirements traceability report` and the assistant does both.

{{feature_prompt}}
**2. You can also define tests manually.** Add a `<name>.feature` file (Gherkin) under `test/api_logic_server_behave/features/` and its steps under `features/steps/`. The steps call the running API, so tests exercise the same rules as any client. See `docs/context/testing.md` for the patterns that keep tests repeatable.

**Or run them yourself** (server running, from `test/api_logic_server_behave`):

```
python behave_run.py --outfile=logs/behave.log
python requirements_traceability_report.py run
```

</details>

> ⚙ generated: used inside the fold above, where {{feature_prompt}} is (only when the project has requirements)

<!-- text: feature-prompt -->
Or, to have each requirement's tests linked in the Tests column above (it matches on `Feature:` name), say which names to use:

```
create tests from rules, one Feature per requirement, named exactly:
{{feature_names}}
```

_Tests with other names still run and appear below; they just aren't linked to a requirement._

> ⚙ generated: for each feature a "### Feature: <name>" heading; for each scenario a "#### Scenario: <name>" block with a fold for its rules and logic log

## Provenance

<!-- (no introduction by default; add one here) -->

> ⚙ generated: how this report was produced (date, generator and version, text source, last test run, project, requirement files)

<!-- text: provenance-note -->
_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._
'''
""" the built-in text for each customizable section; the same text ships as reports/Requirements Traceability Report Template.md """


DEFAULT_TITLES = {"report": "Requirements Traceability Report (RTR)", "cover": "Cover", "background": "Background",
                  "requirements": "Requirements Coverage", "data-model": "Data Model",
                  "security": "Security (RBAC)", "messages": "Messages and APIs", "tests": "Tests and Results"}
""" the heading that names each section in the template file (and shows in the report, unless renamed) """
DEFAULT_TITLES["contents"] = "Contents"
DEFAULT_TITLES["glance"] = "At a Glance"
DEFAULT_TITLES["provenance"] = "Provenance"
DEFAULT_TITLES["modernization"] = "Modernization"
MODERNIZATION_REPORT = "Modernization Report.md"
""" written beside this report, for a project built from a modernization package """
SUB_TITLES = {"ontology": "Ontology and Lineage", "coverage-summary": "Coverage summary", "traceability-matrix": "Traceability matrix",
              "rule-coverage": "Rule coverage by tests", "requirements-detail": "Requirements in detail",
              "not-traced": "Rules not traced to a requirement", "derived-columns": "Derived columns",
              "roles": "Roles and CRUD (DefaultRolePermission)", "grants": "Row-level grants (Grant)",
              "integrations": "What flows in and out"}
""" the ### and #### headings that are the same in every report """
SECTION_KEYS = tuple(DEFAULT_TITLES)
_ALIASES = {"requirements traceability to rules": "requirements"}
""" older names for a section, still accepted as its heading """
_TEXT_MARK = re.compile(r'^\s*<!--\s*text:\s*([\w-]+)\s*-->\s*$')
_GENERATED_MARK = re.compile(r'^\s*(<!--\s*generated:.*-->|>\s*[▶⚙].*)\s*$')
_TITLE_OVERRIDE = re.compile(r'^\s*<!--\s*title:\s*(.+?)\s*-->\s*$')
_COMMENT_LINE = re.compile(r'^\s*<!--.*-->\s*$')
TEMPLATE_SOURCE = {"where": "built-in text", "sha": ""}
""" which text the report was written with: the built-in text, or a template file (and its hash) """
FACTS = {}
""" numbers sec_requirements works out, for the At a Glance scorecard """
TEXT = {}
""" the text in use, by section: the built-in DEFAULT_TEMPLATE, overridden section by section """
TITLES = {}
""" the title in use, by section """


def _section_key(heading: str):
    name = heading.strip().lower()
    if name in _ALIASES:
        return _ALIASES[name]
    return next((k for k, v in {**DEFAULT_TITLES, **SUB_TITLES}.items() if v.lower() == name and k != "report"), None)


def parse_template(text: str) -> tuple:
    """ ({name: [lines]}, {section: title}) from a template. '# Title' (with its subtitle) and '## Section'
        headings start sections; the text under a heading is that section's introduction. '<!-- text: name -->'
        starts a named block (text: intro = the section's introduction); '<!-- generated: ... -->' marks where
        generated content goes (ignored); '<!-- title: X -->' renames the section; other comments are dropped """
    out, titles, section, bucket, fence, unknown = {}, {}, None, None, False, []
    for line in text.splitlines():
        if line.startswith("```"):
            fence = not fence
        if not fence and re.match(r'^# \S', line):
            section = bucket = "report"
            out[bucket] = []
            titles[section] = line[2:].strip()
            continue
        if not fence and re.match(r'^#{2,4} \S', line):
            section = _section_key(line.lstrip('#'))
            bucket = section
            if section is None:
                unknown.append(line.lstrip('#').strip())
            else:
                out[bucket] = []
            continue
        if section is None:
            continue
        m = _TEXT_MARK.match(line)
        if m:
            bucket = section if m.group(1) == "intro" else m.group(1)
            out.setdefault(bucket, [])
            continue
        if _GENERATED_MARK.match(line):
            bucket = None
            continue
        m = _TITLE_OVERRIDE.match(line)
        if m:
            titles[section] = m.group(1)
        elif bucket is not None and not _COMMENT_LINE.match(line):
            out[bucket].append(line)
    for lines in out.values():
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
    if unknown:
        print(f"Note: heading(s) not recognised as sections, and ignored: {', '.join(unknown)} "
              f"(known: {', '.join(list(v for k, v in DEFAULT_TITLES.items() if k != 'report') + list(SUB_TITLES.values()))})")
    return out, titles


def load_template(template_path: str) -> None:
    """ built-in text, then the project's template file on top of it (section by section).
        An old-style Intro file (no section headings) supplies the cover only. """
    result, titles = parse_template(DEFAULT_TEMPLATE)
    titles = {k: v for k, v in titles.items()}
    path = Path(template_path)
    older = [path.with_name("Behave Logic Report Template.md"), path.with_name("Behave Logic Report Intro.md")]
    chosen = path if path.is_file() else next((p for p in older if p.is_file()), None)
    if chosen:
        src = chosen.read_text(encoding='utf-8')
        if re.search(r'^## \S', src, re.M) or re.search(r'^# (?!Behave Logic Report|Requirements Traceability Report)\S', src, re.M):
            mine, mine_titles = parse_template(src)
            result.update(mine)
            titles.update(mine_titles)
        else:
            cover = []
            for each in src.splitlines():
                if '# Behave Logic Report' in each or '# Requirements Traceability Report' in each:
                    break
                cover.append(each)
            while cover and cover[-1].strip() in ("", "---"):
                cover.pop()
            result["cover"] = cover
    TEMPLATE_SOURCE["where"] = "built-in text"
    TEMPLATE_SOURCE["sha"] = ""
    if chosen:
        TEMPLATE_SOURCE["where"] = chosen.as_posix()
        TEMPLATE_SOURCE["sha"] = hashlib.sha256(chosen.read_bytes()).hexdigest()[:12]
    TEXT.clear()
    TEXT.update(result)
    TITLES.clear()
    TITLES.update(titles)


def title(key: str) -> str:
    """ the heading to show for a section """
    return TITLES.get(key) or DEFAULT_TITLES.get(key) or SUB_TITLES[key]


def fill(lines: list, **values) -> list:
    """ replace {{name}} in text lines; a line that is only {{name}} may be replaced by several lines (or none) """
    out = []
    for line in lines:
        m = re.fullmatch(r'\s*\{\{(\w+)\}\}\s*', line)
        if m and m.group(1) in values and isinstance(values[m.group(1)], list):
            out.extend(values[m.group(1)])
            continue
        for k, v in values.items():
            line = line.replace("{{" + k + "}}", str(v))
        out.append(line)
    return out


def text(key: str, **values) -> list:
    """ a section's introduction, followed by a blank line, or nothing if it is blank """
    lines = fill(TEXT.get(key, []), **values) if values else TEXT.get(key, [])
    return list(lines) + [""] if lines else []


def add_spacing(lines: list) -> list:
    """ breathing room before headings: more before a section (##), less before a subsection (###) """
    out = []
    in_fence = False
    for line in lines:
        if line.startswith("```"):
            in_fence = not in_fence
        if not in_fence:
            previous = next((l for l in reversed(out) if l.strip()), "")
            # a <details> block is an HTML block: it ends only at a blank line, so whatever follows
            # (a heading, a table) would be swallowed into it and shown as literal text
            if out and out[-1].strip() == "</details>" and line.strip():
                out.append("")
            if line.startswith("#") and out and out[-1].strip():
                out.append("")   # markdown headings need a blank line before them
            if line.startswith("## "):
                out += ["", "&nbsp;", "&nbsp;", ""]
            elif line.startswith("### ") and previous.strip() != "&nbsp;":
                out += ["", "&nbsp;", ""]
        out.append(line)
    return out


def tests_howto(root: Path, has_tests: bool) -> list:
    """ hide/show block: how to create tests (AI or by hand) and run them """
    names = []
    for each in parse_requirements(root):
        if each["num"] is None or each["features"]:
            names.extend(sorted(each["features"]) or [each["title"]])
    title = "How to add more tests, and run them" if has_tests else "How to create tests, and run them"
    prompt = text("feature-prompt", feature_names=[f"- {n}" for n in names]) if names else []
    return fill(TEXT.get("tests-howto", []), howto_title=title, feature_prompt=prompt)


def _secs(seconds) -> str:
    """ 0.29 -> '0.29 s', 2.481 -> '2.5 s', 75 -> '1m 15s' """
    if seconds is None:
        return ""
    if seconds < 1:
        return f"{seconds:.2f} s"
    if seconds < 60:
        return f"{seconds:.1f} s"
    return f"{int(seconds // 60)}m {int(round(seconds % 60)):02d}s"


def run_seconds(behave_log: str):
    """ how long the last run took, from the 'Behave run time: N s' line behave_run.py writes into the log; None if absent """
    log = Path(behave_log)
    if not log.is_file():
        return None
    m = re.findall(r'Behave run time:\s*([\d.]+)\s*s', _read(log))
    return float(m[-1]) if m else None


def scenario_times(behave_log: str) -> dict:
    """ {'Feature / Scenario': seconds} from logs/scenario_times.json (written by features/environment.py), or {} """
    path = Path(behave_log).parent / "scenario_times.json"
    if not path.is_file():
        return {}
    try:
        import json
        return json.loads(_read(path))
    except ValueError:
        return {}


def _run_info(root: Path, behave_log: str):
    """ (when the tests last ran, how long ago as text, files changed since), or None if there is no run """
    log = Path(behave_log)
    if not log.is_file() or log.stat().st_size == 0:
        return None
    ran = datetime.datetime.fromtimestamp(log.stat().st_mtime)
    minutes = int((datetime.datetime.now() - ran).total_seconds() // 60)
    ago = f"{minutes // 60}h {minutes % 60}m" if minutes >= 60 else f"{minutes}m"
    watched = []
    for sub, pattern in (("logic", "*.py"), ("test/api_logic_server_behave/features", "*"),
                         ("integration", "*.py"), ("api", "*.py"), ("security", "*.py")):
        folder = root / sub
        if folder.is_dir():
            watched += [p for p in folder.rglob(pattern) if p.is_file() and "__pycache__" not in p.parts
                        and "system" not in p.relative_to(folder).parts[:-1] and p.name != "auto_discovery.py"]
    # framework files (any system/ folder, auto_discovery.py) are refreshed by product upgrades: not the project's logic
    newer = sorted({_rel(p, root) for p in watched if p.stat().st_mtime > log.stat().st_mtime})
    return ran, ago, newer


def _run_stamp(root: Path, behave_log: str) -> list:
    """ when the tests last ran, how far that is from this report, and whether the rules or tests
        changed after it (the evidence below is only as current as that run) """
    info = _run_info(root, behave_log)
    if info is None:
        return []
    ran, ago, newer = info
    took = run_seconds(behave_log)
    text = (f"**Last test run:** {ran.strftime('%B %d, %Y %H:%M')}" + (f", took {_secs(took)}" if took is not None else "")
            + f" ({ago} before this report; test results and logic logs below are from that run)")
    if newer:
        text += (f"  \n⚠ **{_n(len(newer), 'file')} changed after that run** (e.g. `{newer[0]}`): "
                 f"re-run the tests before relying on the results.")
    return [text, ""]


def provenance(root: Path, behave_log: str) -> list:
    """ how this report was produced, so a reader can tell what it was built from and when """
    rows = [("Generated", datetime.datetime.now().strftime("%B %d, %Y %H:%M")),
            ("Generator", f"`requirements_traceability_report.py` {__version__}")]
    where = TEMPLATE_SOURCE["where"]
    rows.append(("Report text from", where + (f" (sha256 {TEMPLATE_SOURCE['sha']})" if TEMPLATE_SOURCE["sha"] else "")))
    info = _run_info(root, behave_log)
    rows.append(("Tests last ran", info[0].strftime("%B %d, %Y %H:%M") + (f"; {_n(len(info[2]), 'file')} changed since" if info[2] else "")
                 if info else "no test run found"))
    rows.append(("Project", root.name))
    try:
        commit = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=5)
        if commit.returncode == 0:
            dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True, timeout=5)
            rows.append(("Source commit", commit.stdout.strip() + (" (uncommitted changes)" if dirty.stdout.strip() else "")))
    except (OSError, subprocess.SubprocessError):
        pass
    created = re.search(r'\*\*Created:\*\*\s*(.+)', _read(root / "docs" / "requirements" / "project_creation_report.md"))
    if created:
        rows.append(("Project created", created.group(1).strip()))
    reqs = sorted((root / "docs" / "requirements").glob("*/requirements.md")) if (root / "docs" / "requirements").is_dir() else []
    if reqs:
        rows.append(("Requirement files read", "<br>".join(f"`{_rel(p, root)}` (sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:8]})" for p in reqs)))
    rows.append(("Regenerate", "`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`"))
    return ["| Item | Value |", "|---|---|"] + [f"| {k} | {_cell(v) if k != 'Requirement files read' else v} |" for k, v in rows] + [""]


# ---------------------------------------------------------------- Modernization (2.19)

NON_SCAFFOLD_AREAS = [("rule files", "logic/logic_discovery/"), ("other logic code", "logic/"), ("API", "api/"), ("integration", "integration/"),
                      ("models", "database/customize_models.py"), ("test data", "database/test_data/"),
                      ("security", "security/declare_security.py"), ("tests", "test/api_logic_server_behave/features/")]
""" where a project's own code lives, narrower areas first; scaffold lines are not counted (non_scaffold_code) """


def _scaffold_dir():
    """ the installed scaffold (prototypes/base), to tell a project's own code from the generated files; None if not found """
    try:
        import api_logic_server_cli
        base = Path(api_logic_server_cli.__file__).parent / "prototypes" / "base"
        return base if base.is_dir() else None
    except Exception:
        return None


def _pkg_version(*names) -> str:
    import importlib.metadata as metadata
    for name in names:
        try:
            return metadata.version(name)
        except Exception:
            continue
    return ""


def _file_version(path: Path) -> str:
    """ the version line of a CE or context file (front matter 'version:' or '# Version:') """
    m = re.search(r'^#?\s*[Vv]ersion:\s*([\d.]+)', _read(path), re.M)
    return m.group(1) if m else ""


def _code_lines(path: Path) -> list:
    """ the code lines of a source file, stripped: not blank, not comment lines, and for Python not docstrings. Other
        languages: lines starting with a comment marker (//, /*, *, #, --) are left out. Both sides of a modernization
        are counted this way, so comments (which the generated code has many of) do not tilt the comparison. """
    text_ = _read(path).replace("\r", "")
    skip = set()
    if path.suffix == ".py":
        try:
            for node in ast.walk(ast.parse(text_)):
                body = getattr(node, "body", None)
                if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and body \
                        and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                        and isinstance(body[0].value.value, str):
                    skip.update(range(body[0].lineno, body[0].end_lineno + 1))
        except SyntaxError:
            pass
    markers = ("#",) if path.suffix in (".py", ".feature") else ("//", "/*", "*", "#", "--")
    return [line.strip() for i, line in enumerate(text_.splitlines(), 1)
            if line.strip() and i not in skip and not line.strip().startswith(markers)]


def non_scaffold_code(root: Path) -> list:
    """ [(area, files, lines)] for the project's own code, in NON_SCAFFOLD_AREAS (.py and .feature, code lines: see _code_lines):
        a file the scaffold does not have counts whole; a scaffold file counts only the lines the project added (so a
        scaffold that changed between versions, or line endings, are not counted as the project's code). The scaffold
        is prototypes/base, plus the prototype overlays create applies by project name (eg demo_eai, basic_demo: their
        logic/procedural/ A/B example is not the project's code). Framework folders (system/) are left out. Without
        the installed scaffold, only the known stub files are left out. """
    base = _scaffold_dir()
    lines_of = _code_lines
    out, counted = [], set()
    for area, prefix in NON_SCAFFOLD_AREAS:
        target = root / prefix
        paths = [target] if target.is_file() else sorted(target.rglob("*")) if target.is_dir() else []
        n_files, n_lines = 0, 0
        for path in paths:
            if path in counted:      # an earlier, narrower area has it (rule files before other logic code)
                continue
            counted.add(path)
            rel = path.relative_to(root)
            if path.suffix not in (".py", ".feature") or "__pycache__" in path.parts or path.name in SKIP_FILES \
                    or "system" in rel.parts or path.name in API_STUB_FILES:
                continue
            mine = lines_of(path)
            twins = []
            if base is not None:     # base first, then the overlay prototypes (prototypes/<name>/<same path>)
                twins = [t for t in [base / rel] + sorted(base.parent.glob(f"*/{rel.as_posix()}")) if t.is_file()]
            added = len(mine)
            for twin in twins:
                added = min(added, sum(1 for d in difflib.ndiff(lines_of(twin), mine) if d.startswith("+ ")))
                if not added:
                    break
            if added:
                n_files += 1
                n_lines += added
        if n_files:
            out.append((area, n_files, n_lines))
    return out


def _legacy_read(inventory: str) -> tuple:
    """ (files, lines) from code_inventory.md's table: rows whose first cell is a `path` and whose next cell is a number """
    files, lines = 0, 0
    for row in inventory.splitlines():
        m = re.match(r'^\|\s*`[^`]+`\s*\|\s*([\d,]+)\s*\|', row)
        if m:
            files += 1
            lines += int(m.group(1).replace(",", ""))
    return files, lines


DATA_MODEL_ANNOTATIONS = re.compile(r'@(Entity|Table|Embeddable|MappedSuperclass)\b|\[Table\(|__tablename__')
NOT_DDL = re.compile(r'\b(SELECT|INSERT|UPDATE|DELETE|MERGE|BEGIN|DECLARE|EXEC|EXECUTE|PROCEDURE|FUNCTION|TRIGGER)\b', re.I)


def _is_data_model(path: Path, code: list) -> bool:
    """ a legacy file that only describes the data: a mapped entity class (JPA @Entity, EF [Table], SQLAlchemy), or a
        SQL file of DDL only (CREATE TABLE, its columns and keys; no SELECT, INSERT, UPDATE or DELETE). Its counterpart
        is the generated models, so it is counted apart from the logic (2.42) """
    if path.suffix.lower() == ".sql":
        return any(l.upper().startswith("CREATE TABLE") for l in code) and not any(NOT_DDL.search(l) for l in code)
    return bool(DATA_MODEL_ANNOTATIONS.search("\n".join(code)))


def _legacy_code_lines(inventory: str, root: Path):
    """ (code lines, of which data model) of the legacy files code_inventory.md lists (code lines: see _code_lines;
        data model: see _is_data_model), when the legacy source can be found from its 'Citation base:' path (relative
        to the Manager root, a folder above the project); None otherwise """
    base = re.search(r'Citation base:\s*`([^`]+)`', inventory)
    paths = re.findall(r'^\|\s*`([^`]+)`\s*\|\s*[\d,]+\s*\|', inventory, re.M)
    if not base or not paths:
        return None
    for up in [root] + list(root.parents)[:5]:
        legacy = up / base.group(1)
        if legacy.is_dir() and all((legacy / p).is_file() for p in paths):
            total = model = 0
            for p in paths:
                code = _code_lines(legacy / p)
                total += len(code)
                model += len(code) if _is_data_model(legacy / p, code) else 0
            return total, model
    return None


def _n(count: int, word: str, plural: str = "") -> str:
    """ '1 rule', '2 rules' (no '(s)': 2.33) """
    return f"{count} {word if count == 1 else (plural or word + 's')}"


def _decisions(text_: str) -> tuple:
    """ (🔴, 🟡) items in an ad-libs file: list items and table rows, not headings """
    items = [line for line in text_.splitlines() if line.lstrip().startswith(("- ", "| ", "* "))]
    return sum("🔴" in line for line in items), sum("🟡" in line for line in items)


def _metric_rows(text_: str, wanted=("started", "active", "token", "model", "wall")) -> list:
    """ 'label: value' from a metrics table, for the labels that mention one of the wanted words. Reads both layouts:
        a label per row (| Started | 2026-12-01 |), and labels across the header row with the values in the row below
        (| Started | Active Time | Tokens |, then the separator, then the values) """
    def cells_of(row: str) -> list:
        return [c.strip() for c in row.strip().strip("|").split("|")] if row.strip().startswith("|") else []

    def is_separator(cells: list) -> bool:
        return bool(cells) and all(set(c) <= set("-: ") for c in cells)

    out = []
    rows = [cells_of(row) for row in text_.splitlines()]
    skip = set()
    for i, header in enumerate(rows):
        if (len(header) > 2 and i + 2 < len(rows) and is_separator(rows[i + 1]) and len(rows[i + 2]) == len(header)
                and any(w in header[0].lower() for w in wanted)):
            out += [f"{label}: {value}" for label, value in zip(header, rows[i + 2])
                    if any(w in label.lower() for w in wanted) and value]
            skip.update({i, i + 2})
    for i, cells in enumerate(rows):
        if (i not in skip and len(cells) >= 2 and any(w in cells[0].lower() for w in wanted)
                and not is_separator(cells[1:2])):
            out.append(f"{cells[0]}: {cells[1]}")
    return out


REQ_ID = re.compile(r'\b([A-Z][A-Z0-9]*-\d+[A-Za-z]?|R\d+)\b')


def _cited_ids(root: Path, rule: dict) -> set:
    """ requirement ids (IID-04, R3) in the comment lines just above a rule (2.30) """
    lines = _read(root / rule["file"]).splitlines()
    ids, i = set(), rule["line"] - 2
    while i >= 0 and lines[i].strip().startswith(("#", "@")):
        ids |= set(REQ_ID.findall(lines[i]))
        i -= 1
    return ids


def _logic_line_split(root: Path, process: str) -> tuple:
    """ (rule-declaration code lines, other logic code lines) in the process's logic files (2.30): lines inside a Rule.*
        call are declarations; everything else but imports is logic written as code """
    logic = root / "logic" / "logic_discovery"
    if not logic.is_dir():
        return 0, 0
    files = [f for f in logic.rglob("*.py") if "__pycache__" not in f.parts and "system" not in f.relative_to(logic).parts
             and f.name not in ("auto_discovery.py", "use_case.py", "__init__.py")]
    mine = [f for f in files if process in f.relative_to(logic).parts or f.stem == process] or files
    n_rule = n_other = 0
    for f in mine:
        src = _read(f).replace("\r", "")
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        in_rule = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                    and isinstance(node.func.value, ast.Name) and node.func.value.id in ("Rule", "RuleExtension"):
                in_rule.update(range(node.lineno, node.end_lineno + 1))
        code = set(_code_lines_numbered(f, src))
        for n in code:
            text_ = src.splitlines()[n - 1].strip()
            if text_.startswith(("import ", "from ")):
                continue
            if n in in_rule:
                n_rule += 1
            else:
                n_other += 1
    return n_rule, n_other


def _code_lines_numbered(path: Path, text_: str) -> list:
    """ line numbers of the code lines (same test as _code_lines) """
    skip = set()
    try:
        for node in ast.walk(ast.parse(text_)):
            body = getattr(node, "body", None)
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and body \
                    and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
                    and isinstance(body[0].value.value, str):
                skip.update(range(body[0].lineno, body[0].end_lineno + 1))
    except SyntaxError:
        pass
    return [i for i, line in enumerate(text_.splitlines(), 1)
            if line.strip() and i not in skip and not line.strip().startswith("#")]


def _uncalled_logic(root: Path) -> list:
    """ [(file, code lines, 'tests only' or 'nothing')] for logic_discovery files that never run (2.31): no Rule.* call
        (rules and events register themselves when discovery loads the file), and no import from the project's own
        code outside test/ """
    logic = root / "logic" / "logic_discovery"
    if not logic.is_dir():
        return []
    project_py = [f for f in root.rglob("*.py") if "__pycache__" not in f.parts and "venv" not in f.parts
                  and not f.relative_to(root).parts[0].startswith(".")]
    out = []
    for f in sorted(logic.rglob("*.py")):
        rel = f.relative_to(logic)
        if "__pycache__" in rel.parts or "system" in rel.parts or f.name in ("auto_discovery.py", "use_case.py", "__init__.py"):
            continue
        src = _read(f)
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
               and n.func.value.id in ("Rule", "RuleExtension") for n in ast.walk(tree)):
            continue
        dotted = ".".join(f.relative_to(root).with_suffix("").parts)
        importers = []
        for other in project_py:
            if other == f:
                continue
            for line in _read(other).splitlines():
                line = line.strip()
                if line.startswith(("import ", "from ")) and (dotted in line or re.search(rf'\b{re.escape(f.stem)}\b', line)):
                    importers.append(other.relative_to(root))
                    break
        live = [i for i in importers if i.parts[0] != "test"]
        if not live:
            n_code = len(_code_lines(f))
            if n_code >= 10:        # a placeholder or an empty stub is not a finding
                out.append((_rel(f, root), n_code, "tests only" if importers else "nothing"))
    return out


PACKAGE_FILES = ("requirements.md", "code_inventory.md", "tables.yml", "schema_changes.sql", "create_script.txt",
                 "extraction_log.md")


def _package_check(root: Path, process: str, requirements: str) -> tuple:
    """ (package folder or None, [warnings]) against the files extraction.md names (2.30) """
    candidates = [root.parent / f"{root.name}_modernization" / process, root / "docs" / "requirements" / process]
    package = next((c for c in candidates if (c / "create_script.txt").is_file()), None)
    warnings = []
    if package is not None:
        missing = [f for f in PACKAGE_FILES if not (package / f).is_file()]
        if missing:
            warnings.append("missing " + ", ".join(f"`{m}`" for m in missing))
        other = [f for f in ("tables.md", "schema_additions.sql") if (package / f).is_file()]
        if other:
            warnings.append("other names: " + ", ".join(f"`{o}`" for o in other))
    if not re.search(r'(?im)^\|[^\n]*\bchild\b[^\n]*\bparent\b', requirements):
        warnings.append("requirements.md has no relationships table (extraction.md STEP 4b)")
    if not re.search(r'\*\*Extracted with:\*\*', requirements):
        warnings.append("no \"Extracted with:\" line")
    return package, warnings


def _log_lines(text_: str, wanted: tuple) -> list:
    return [re.sub(r'^[-*]\s*', '', line.strip()) for line in text_.splitlines()
            if any(w in line.lower() for w in wanted) and line.strip().startswith(("-", "*", "|"))]


def sec_modernization(root: Path, rules: list) -> list:
    """ a modernized project's result, per process: what was read, what was built, and what it cost. Empty when the
        project was not built from a modernization package (no docs/requirements/<process>/code_inventory.md). """
    req_root = root / "docs" / "requirements"
    inventories = sorted(req_root.glob("*/code_inventory.md")) if req_root.is_dir() else []
    if not inventories:
        return []
    lines = [f"## {title('modernization')}", ""]
    lines += text("modernization")
    if not TEXT.get("modernization"):
        lines += ["This project was built from a modernization package: requirements extracted from legacy code, then built "
                  "as rules. This report shows what was read, what was built, and the share of it that is declarative rules. "
                  "The counts come from the package files copied into `docs/requirements/<process>/` and from the project "
                  "itself.", ""]
    versions = [("genai-logic", _pkg_version("ApiLogicServer", "apilogicserver", "genai-logic")),
                ("LogicBank", _pkg_version("logicbank", "LogicBank")),
                ("project CE", _file_version(root / ".github" / "copilot-instructions.md")),
                ("logic_bank_api.md", _file_version(root / "docs" / "context" / "logic_bank_api.md")
                 or _file_version(root / "docs" / "training" / "logic_bank_api.md"))]   # docs/training: projects created before Dec 2026
    project_adlibs = _read(req_root / "ad-libs.md")
    for inventory_path in inventories:
        process = inventory_path.parent.name
        requirements = _read(inventory_path.parent / "requirements.md")
        inventory = _read(inventory_path)
        adlibs = _read(inventory_path.parent / "ad-libs.md") or project_adlibs
        files, n_lines = _legacy_read(inventory)
        legacy_code = _legacy_code_lines(inventory, root)
        share = re.search(r'\*\*([\d.]+)\s*%', requirements + inventory) or re.search(r'([\d.]+)\s*%\s+of', requirements + inventory)
        n_reqs = len(re.findall(r'^\*\*R\d+[.:]', requirements, re.M)) or len(re.findall(r'^##+\s+\d+\.', requirements, re.M))
        n_patterns = len(re.findall(r'\*\*Pattern:\*\*', requirements))
        extracted = re.search(r'\*\*Date:\*\*\s*([\d-]+)', requirements)
        extracted_with = re.search(r'\*\*Extracted with:\*\*\s*(.+)', requirements)
        built = re.search(r'\*\*Created:\*\*\s*(.+)', _read(req_root / "project_creation_report.md"))
        red, yellow = _decisions(adlibs)
        mine = [r for r in rules if process in Path(r["file"]).parts or Path(r["file"]).stem == process] or rules
        n_decl = sum(1 for r in mine if r["how"].startswith("declarative"))
        n_fn = sum(1 for r in mine if r["how"] == "Python function")
        n_ev = sum(1 for r in mine if r["how"].startswith("event"))
        total = n_decl + n_fn + n_ev
        n_rule_lines, n_other_lines = _logic_line_split(root, process)
        package, package_warnings = _package_check(root, process, requirements)
        rows = [("Dates", f"extracted {extracted.group(1) if extracted else '(not recorded)'}; "
                          f"project created {built.group(1).strip() if built else '(not recorded)'}"),
                ("Versions", ("extracted with " + extracted_with.group(1).strip() if extracted_with else "extraction: not recorded")
                             + "; project: " + "; ".join(f"{k} {v}" for k, v in versions[2:] if v)
                             + "; installed when this report ran: " + "; ".join(f"{k} {v}" for k, v in versions[:2] if v)),
                ("Legacy code read", f"{files} files, {n_lines:,} lines"
                                     + (f", {legacy_code[0]:,} of them code: {legacy_code[0] - legacy_code[1]:,} logic and other, "
                                        f"{legacy_code[1]:,} data model (entities, DDL)" if legacy_code is not None else "")
                                     + (f" ({share.group(1)}% of the system, as the extraction states)" if share else "")
                                     + " (from `code_inventory.md`)"),
                ("Requirements", f"{n_reqs}" + (f"; legacy patterns named: {n_patterns}" if n_patterns else "")),
                ("Decisions (ad-libs)", f"{red} 🔴 to review, {yellow} 🟡 FYI"),
                ("Built", f"{n_decl} declarative rules, {n_fn} Python functions, {n_ev} events"
                          + (f": **{round(100 * n_decl / total)}% declarative**" if total else "")
                          + (f"; logic code lines: {n_rule_lines:,} in rule declarations, {n_other_lines:,} in functions, "
                             f"events and services" if n_rule_lines + n_other_lines else ""))]
        uncalled = _uncalled_logic(root)
        if uncalled:
            rows.append(("🚨 Uncalled logic", "; ".join(f"`{u[0]}` ({u[1]:,} code lines, imported by {u[2]})" for u in uncalled)
                         + ": the system never runs it"))
        rows.append(("Package check", "⚠ " + "; ".join(package_warnings) + ": the package may not have been made by "
                     "extraction.md" if package_warnings else "✅ the files and tables extraction.md names"))
        extraction_log = _read(package / "extraction_log.md") if package else ""
        extraction_log = extraction_log or _read(inventory_path.parent / "extraction_log.md")
        if extraction_log:
            skipped = [l for l in _log_lines(extraction_log, ("skipped",))]
            rows.append(("Extraction log", "; ".join(_log_lines(extraction_log, ("extraction.md:", "model", "step 4b")))
                         + (f"; **{_n(len(skipped), 'step')} skipped**" if skipped else "; no step skipped")))
        else:
            rows.append(("Extraction log", "⚠ none (extraction_log.md): which extraction.md ran, and which steps, is not recorded"))
        build_log = _read(inventory_path.parent / "build_log.md")
        rows.append(("Build log", "; ".join(_log_lines(build_log, ("model", "started", "ended", "failed", "skipped")))
                     or "a build_log.md with no model or times" if build_log else "none (build_log.md): build times and model not recorded"))
        overlay = re.search(r'Overlay \(Project Context Engineering\):\*\*\s*`([^`]+)`(?:[^\n]*\n\s*- Overlay files:\s*(.+))?',
                            _read(req_root / "project_creation_report.md"))
        if overlay and overlay.group(2):    # a creation report before 2.30's CLI named the folder even when it held only its readme
            rows.append(("Overlay", f"⚠ context files overlaid from `{overlay.group(1)}`: {overlay.group(2).strip()}. "
                         "An overlay can change what every build does."))
        why_not = re.search(r'(?is)why not rules(.*?)(?:\n#|\n\*\*Phase|\Z)', adlibs)
        if why_not:
            n_rows = len([l for l in why_not.group(1).splitlines() if l.strip().startswith("|")
                          and not set(l.replace("|", "").strip()) <= set("-: ")]) - 1
            rows.append(("Why not rules", f"{_n(max(n_rows, 0), 'requirement')} built without rules, each with its reason (ad-libs.md)"
                         if n_rows > 0 else "None: every requirement has a rule"))
        elif n_fn + n_ev or n_other_lines:
            rows.append(("Why not rules", "⚠ no \"Why not rules\" table in ad-libs.md: the requirements built as code do not say why"))
        code = non_scaffold_code(root)
        if code:
            by_area = {area: n for area, _, n in code}
            no_tests = sum(by_area.values()) - by_area.get("tests", 0) - by_area.get("test data", 0)
            rows.append(("Code written (not scaffold)", f"{sum(c[2] for c in code):,} code lines in {sum(c[1] for c in code)} files: "
                         + ", ".join(f"{area} {n:,}" for area, _, n in code)
                         + f"<br>without tests and test data: {no_tests:,}; without the models as well: "
                           f"{no_tests - by_area.get('models', 0):,} (compare with the legacy's logic and other code)"))
        f = FACTS
        if f and f.get("passed") is not None:
            rows.append(("Tests", f"{f['passed'] + f['failed'] + f['skipped']} scenarios: {f['passed']} passed, {f['failed']} failed"))
        cost = _metric_rows(requirements[requirements.find("Metrics"):]) if "Metrics" in requirements else []
        build_cost = _metric_rows(adlibs[adlibs.find("Metrics"):]) if "Metrics" in adlibs else []
        if cost or build_cost:
            rows.append(("Time and tokens", ("extraction: " + "; ".join(cost) if cost else "extraction: not recorded")
                         + "<br>" + ("build: " + "; ".join(build_cost) if build_cost else "build: not recorded")))
        lines += [f"## {_humanize(process)}", "", "| Item | Value |", "|---|---|"] + [f"| {k} | {_cell(v)} |" for k, v in rows] + [""]
    records = FACTS.get("records") or []
    if records:
        lines += ["## What each requirement became", "", "| Requirement | Declarative rules | Python functions | Events | Files |",
                  "|---|---|---|---|---|"]
        for rec in records:
            theirs = [r for r in rules if r["file"] in rec["matched"]]
            rec_ids = set(REQ_ID.findall(rec["label"]))
            if rec_ids:                     # 2.30: a rule whose comment cites requirement ids counts for those only
                theirs = [r for r in rules if (r["file"] in rec["matched"] and not _cited_ids(root, r))
                          or _cited_ids(root, r) & rec_ids]
            lines.append(f"| {_cell(rec['label'])} | {sum(1 for r in theirs if r['how'].startswith('declarative'))} | "
                         f"{sum(1 for r in theirs if r['how'] == 'Python function')} | "
                         f"{sum(1 for r in theirs if r['how'].startswith('event'))} | "
                         f"{_cell(', '.join(f'`{m}`' for m in rec['matched'])) or '-'} |")
        lines.append("")
    lines += ["_Declarative rules (sum, count, formula, copy, constraint, Allocate) are enforced by the engine on every path. "
              "Python functions and events are code: review them as code. Code written counts the project's own files "
              "(rules, services, APIs, integration, tests), not the generated scaffold. Code lines leave out blank lines, comments "
              "and docstrings, on both sides; the legacy total from the inventory counts every line. To compare like with like, set "
              "the legacy's logic and other code against code written without tests and models: the data model is generated "
              "here, and the inventory lists the code the extraction read, not its tests._", "",
              "_Lines compare code, not capability. The generated parts (API, Admin App, optimistic locking, OpenAPI, MCP) "
              "cost no lines here, and usually do more than the legacy code they replace: a hand-written API often omits "
              "sorting, filter operators, related rows or locking. So a line count understates the difference._", ""]
    FACTS["modernization"] = True
    return lines


def write_modernization_report(root: Path, report_dir: Path, rules: list, trace_report_name: str = "") -> bool:
    """ write docs/requirements/Modernization Report.md (a modernized project only); sec_requirements must have run
        (it works out FACTS). True if written. """
    lines_modernization = sec_modernization(root, rules)
    if not lines_modernization:
        return False
    path = report_dir / MODERNIZATION_REPORT
    trace = report_dir / (trace_report_name or "Requirements Traceability Report.md")
    footer = ([f"See [{DEFAULT_TITLES['report']}]({quote(trace.name)}) for each requirement's rules, tests and logic logs.", ""]
              if trace.is_file() or trace_report_name else
              ["_No Requirements Traceability Report yet: run `python requirements_traceability_report.py run` "
               "(from `test/api_logic_server_behave`) for each requirement's rules, tests and logic logs._", ""])
    path.write_text("\n".join(add_spacing(
        [f"# {title('modernization')} Report", "",
         f"**Project:** {root.name} &nbsp;|&nbsp; **Generated:** {datetime.datetime.now().strftime('%B %d, %Y %H:%M')}"
         f" &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py {__version__}", ""]
        + lines_modernization[1:] + footer)), encoding='utf-8')
    print(f'Modernization Report: {path}')
    return True


def modernization_only(behave_log: str, scenario_logs: str, project_dir: str, report_dir: str):
    """ the Modernization Report alone: the record of a modernization, whether or not the traceability report is run.
        Uses the last test run if there is one; needs none. """
    root = Path(project_dir).resolve()
    PROJECT_ROOT["path"] = root
    out_dir = Path(report_dir).absolute()
    out_dir.mkdir(parents=True, exist_ok=True)
    load_template("reports/Requirements Traceability Report Template.md")   # the same text (and titles) as the full report
    rules = collect_rules(root)
    msg_rows = collect_messages(root, rules, out_dir)
    sec_requirements(root, out_dir, rules, msg_rows, behave_log, scenario_logs)   # works out FACTS (requirements, tests)
    if not write_modernization_report(root, out_dir, rules):
        print("Not a modernized project (no docs/requirements/<process>/code_inventory.md): no Modernization Report written")


def _decision_sections(text_: str) -> tuple:
    """ (🔴, 🟡) items in a project ad-libs.md (implement_requirements.md format): the items sit under a '### 🔴 Review
        Required' / '### 🟡 FYI' heading, as table rows (not the header) or top-level list items. Items that carry
        the emoji themselves (the modernization format) are counted too. """
    counts = {"🔴": 0, "🟡": 0}
    section, table_header_seen = None, False
    for line in text_.splitlines():
        if line.lstrip().startswith("#"):
            section = "🔴" if "🔴" in line else "🟡" if "🟡" in line else None
            table_header_seen = False
            continue
        is_row = line.startswith("|") and not re.match(r'^\|[\s:|-]+\|?\s*$', line)
        is_item = line.startswith(("- ", "* "))
        if not (is_row or is_item):
            continue
        if is_row and section and not table_header_seen:   # the table's header row
            table_header_seen = True
            continue
        mark = "🔴" if "🔴" in line else "🟡" if "🟡" in line else section
        if mark:
            counts[mark] += 1
    return counts["🔴"], counts["🟡"]


def _adlibs_summary(root: Path) -> tuple:
    """ (red, yellow, links) over every docs/requirements/**/ad-libs.md; links are relative to the report (2.33) """
    red = yellow = 0
    links = []
    req = root / "docs" / "requirements"
    for each in sorted(req.rglob("ad-libs.md")) if req.is_dir() else []:
        r, y = _decision_sections(_read(each))
        red, yellow = red + r, yellow + y
        rel = each.relative_to(req).as_posix()
        links.append(f"[{rel}]({quote(rel)})")
    return red, yellow, links


def scorecard(root: Path, msg_rows: list, behave_log: str) -> list:
    """ the verdict and a short table, from facts the report already worked out (nothing is judged here
        beyond coverage: this says what was traced and tested, not that the system is correct) """
    f = FACTS
    if not f:
        return []
    info = _run_info(root, behave_log)
    newer = info[2] if info else []
    n_tested = f["n_req"] - len(f["no_tests"])
    uncalled = _uncalled_logic(root)
    if f["failed"]:
        icon = "❌"
    elif f["n_req"] == 0 or f["passed"] is None or f["no_impl"] or f["no_tests"] or f["skipped"] or newer or uncalled \
            or f.get("edited_after"):
        icon = "⚠"
    else:
        icon = "✅"
    n_scen = (f["passed"] or 0) + (f["failed"] or 0) + (f["skipped"] or 0)
    if f["n_req"] == 0:
        parts = ["no requirements found"]
    else:
        parts = [("all " if not f["no_impl"] and f["n_req"] > 1 else "") + _n(f["n_req"], "requirement")
                 + (" implemented" if not f["no_impl"] else f", {len(f['no_impl'])} not implemented")]
        parts.append((f"all tested" if not f["no_tests"] else f"{n_tested} tested (gap: {_gap_list(f['no_tests'])})"))
    if f["passed"] is None:
        parts.append("no test run found")
    else:
        parts.append(("all " if not f["failed"] and not f["skipped"] and n_scen > 1 else f"{f['passed']} of ")
                     + f"{_n(n_scen, 'scenario')} pass" + ("" if n_scen != 1 or f["failed"] or f["skipped"] else "es")
                     + (f", {f['failed']} FAILED" if f["failed"] else "")
                     + (f", {f['skipped']} skipped" + (f" (not verified: {_gap_list(f['skipped_reqs'])})" if f["skipped_reqs"] else "")
                        if f["skipped"] else ""))
    if newer:
        parts.append("files changed since the last run")
    if f.get("edited_after"):
        parts.append(f"{_n(len(f['edited_after']), 'requirement')} edited after " + ("its" if len(f['edited_after']) == 1 else "their") + " rules")
    if uncalled:
        parts.append(f"🚨 {_n(len(uncalled), 'logic file')} never called by the system ({sum(u[1] for u in uncalled):,} code lines)")
    lines = ["### Executive Summary", "",                    # a heading, so the outline (TOC) lists it
             f"**{icon} {'; '.join(parts)}.**", "", "| Item | Status |", "|---|---|"]
    if uncalled:
        lines.append("| 🚨 Uncalled logic | " + "<br>".join(f"`{u[0]}`: {u[1]:,} code lines, imported by {u[2]}"
                                                          for u in uncalled)
                     + "<br>No rule, event or API reaches this code, so the system never runs it: make it rules, or call it. |")
    if f["passed"] is None:
        lines.append("| Last test run | none found |")
    else:
        lines.append(f"| Last test run | {'❌' if f['failed'] else ('⚠' if f['skipped'] else '✅')} {f['passed']} passed, {f['failed']} failed"
                     + (f", {f['skipped']} skipped" if f["skipped"] else "")
                     + (f" ({info[0].strftime('%B %d, %Y %H:%M')}, {info[1]} ago)" if info else "")
                     + (f"; took {_secs(run_seconds(behave_log))}" if run_seconds(behave_log) is not None else "") + " |")
    kinds = [k for k in (f"{f['n_declarative']} declarative" if f['n_declarative'] else "",
                         _n(f['n_python'], "Python function") if f['n_python'] else "",
                         _n(f['n_events'], "Python event") if f['n_events'] else "") if k]
    lines.append(f"| Rules | {f['n_rules']}" + (f" ({', '.join(kinds)})" if kinds else "") + " |")
    if f.get("modernization"):
        lines.append(f"| Modernization | built from legacy code: see [{MODERNIZATION_REPORT}]({quote(MODERNIZATION_REPORT)}) "
                     f"for what was read, what was built, and the declarative share |")
    if f["seen"]:
        never = f.get("never") or []
        lines.append(f"| Rule coverage | {f['seen'][0]} of {f['seen'][1]} rules ran in tests"
                     + (f" - not run: {_cell(_gap_list(f.get('never_reqs') or never))}" if never else "")
                     + (f"; {f['unmatched']} cannot be checked from the log (see "
                        f"[{SUB_TITLES['rule-coverage']}](#{_slug(SUB_TITLES['rule-coverage'])}))"
                        if f.get("unmatched") else "") + " |")
    red, yellow, adlib_links = _adlibs_summary(root)
    if adlib_links:
        lines.append(f"| AI judgment calls | **{red} to review** 🔴, {yellow} FYI 🟡: the assumptions the AI made beyond "
                     f"the requirements ({', '.join(adlib_links)}) |")
    if f.get("edited_after"):
        lines.append(f"| ⚠ Requirements edited after their rules | {_cell(_gap_list(f['edited_after']))}: the requirement text "
                     f"changed since the report last ran, but its rules did not: check the rules still match it (or implement it again) |")
    parsed = _parse_security(root)
    if parsed:
        provider = _security_provider(root) if _security_enabled(root) else ""
        lines.append(f"| Security | {'enabled' if _security_enabled(root) else 'not enabled'}"
                     f"{f' ({provider} provider)' if provider else ''}; "
                     f"{_n(len(parsed[0]), 'role')}, {_n(len(parsed[1]), 'row-level grant')} |")
    kafka_in = sum(1 for m in msg_rows if m["channel"] == "Kafka" and m["direction"] == "in")
    kafka_out = sum(1 for m in msg_rows if m["channel"] == "Kafka" and m["direction"] == "out")
    http = sum(1 for m in msg_rows if m["channel"] == "HTTP")
    if msg_rows:
        lines.append(f"| Messages and APIs | {_n(kafka_in, 'Kafka topic')} in, {kafka_out} out; {_n(http, 'HTTP endpoint')} |")
    if kafka_in or kafka_out:
        mode, server = kafka_delivery(root, _test_text(root))
        lines.append("| Kafka | " + (f"live ({server}): subscribe tested through the broker; outbound messages checked in the log"
                                      if mode == "live" else
                                      "mixed: some scenarios live, some simulated" if mode == "mixed" else
                                      "simulated, no broker: messages are tested through /consume_debug; live delivery not verified")
                     + " |")
    return lines + [""]


def main(behave_log: str, scenario_logs: str, wiki: str, prepend_wiki: str, project_dir: str = "../.."):
    """ main driver """
    root = Path(project_dir).resolve()
    PROJECT_ROOT["path"] = root
    wiki_path = Path(wiki).absolute()
    report_dir = wiki_path.parent
    report_dir.mkdir(parents=True, exist_ok=True)

    load_template(prepend_wiki)
    rules = collect_rules(root)
    msg_rows = collect_messages(root, rules, report_dir)
    lines_requirements, req_by_file, features = sec_requirements(root, report_dir, rules, msg_rows,
                                                                 behave_log, scenario_logs)
    write_modernization_report(root, report_dir, rules, wiki_path.name)      # a separate report, beside this one (2.19)
    sections = [(title("requirements"), lines_requirements),
                (title("data-model"), sec_data_model(root, rules, report_dir) + [""] + sec_ontology(root, report_dir)),
                (title("security"), sec_security(root)),
                (title("messages"), sec_messages(root, msg_rows, req_by_file, report_dir))]

    # test evidence
    evidence = [f"## {title('tests')}", ""]
    log_path = Path(behave_log)
    n_scenarios = sum(features.values())
    if n_scenarios == 0:
        evidence.append("**No tests defined yet.** Everything above is generated from the project's rules, "
                        "data model, security declarations and integration files, so it is complete "
                        "without a test run. Add tests, then regenerate this report to see each scenario "
                        "with the rules it exercised.")
        evidence.append("")
        evidence.extend(text("tests"))
        evidence.extend(tests_howto(root, has_tests=False))
    elif not log_path.is_file() or log_path.stat().st_size == 0:
        evidence.append(f"**{_n(n_scenarios, 'scenario')} defined, but no Behave run found** "
                        f"(`{behave_log}` is missing or empty). Run "
                        f"`python behave_run.py --outfile=logs/behave.log`, then regenerate this report.")
    else:
        outcome = scenario_results(behave_log) or {}
        passed = list(outcome.values()).count("passed")
        failed = list(outcome.values()).count("failed")
        skipped = list(outcome.values()).count("skipped")
        evidence.append(f"**{'❌' if failed else ('⚠' if skipped else '✅')} {_n(n_scenarios, 'scenario')}: {passed} passed, "
                        f"{failed} failed" + (f", {skipped} skipped (not verified)" if skipped else "")
                        + (f"; took {_secs(run_seconds(behave_log))}" if run_seconds(behave_log) is not None else "")
                        + f"** (from the last run, `{behave_log}`).")
        evidence.append("")
        evidence.extend(text("tests"))
        evidence.extend(tests_howto(root, has_tests=True))
        scenarios = build_test_evidence(behave_log=behave_log, scenario_logs=scenario_logs)
        if failed:   # a failure is the reader's business: leave it open
            evidence.extend(scenarios)
        else:
            evidence += _fold_open(f"Show the {_n(n_scenarios, 'scenario')}, each with the rules it ran and its logic log")
            evidence += scenarios + _fold_close()
    sections.append((title("tests"), evidence))
    sections.append((title("provenance"), [f"## {title('provenance')}", ""] + text("provenance")
                     + provenance(root, behave_log) + text("provenance-note")))

    # assemble: what the system is (the readme's TL;DR) first, then the verdict; the detail for the team, folded, below
    out = [f"# {title('report')}", ""]
    tldr = project_tldr(root, report_dir)
    if TEXT.get("report"):                       # the subtitle: why this document does not drift (2.34)
        out += TEXT["report"] + [""]
    out += tldr
    # inside the Background fold, "Open Background (below the summary)" no longer makes sense: drop that sentence
    cover = [re.sub(r"\s*Open \*\*Background\*\*[^.]*\.", "", line) for line in TEXT.get("cover", [])]
    if cover and not TEXT.get("background"):     # no Background fold to put it in
        out += cover + [""]
    out.append("")
    outcome = scenario_results(behave_log) or {}
    n_failed = list(outcome.values()).count("failed")
    out.append(f"**Project:** {root.name} &nbsp;|&nbsp; **Generated:** "
               f"{datetime.datetime.now().strftime('%B %d, %Y %H:%M')} &nbsp;|&nbsp; "
               f"**Rules:** {len(rules)} &nbsp;|&nbsp; **Test scenarios:** {n_scenarios or 'none defined'}"
               f" &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py {__version__}")
    out.append("")
    out.extend(_run_stamp(root, behave_log))
    if n_failed:
        failing_names = [f"{name}" for (_, name), status in outcome.items() if status == "failed"]
        out.append("")
        out.append(f"### ❌ {n_failed} of {len(outcome)} test scenarios FAILED")
        out.append("")
        out.extend(f"- ❌ {name}" for name in failing_names)
        out.append("")
        out.append(f"See [{title('tests')}](#{_slug(title('tests'))}) for the failing step and the logic log.")
        out.append("")
    out.append(f"## {title('glance')}")
    out.append("")
    out.extend(text("glance"))
    out.extend(scorecard(root, msg_rows, behave_log))
    out.extend(text("scorecard-note"))
    flows = integration_diagram(msg_rows, root.name, len(rules))
    if flows:
        out += ["", f"### {SUB_TITLES['integrations']}", ""] + text("integrations") + flows + [""]
        out.append(f"_Each arrow is a row of [{title('messages')}](#{_slug(title('messages'))}) (dotted: data read "
                   f"on request). Every path in goes through the same rules._")
        out.append("")
    summary = [] if tldr else project_summary(root, report_dir)   # the TL;DR, when the readme has one, says it better
    if summary:
        out.extend(summary)
        out.append("")
    background = TEXT.get("background")
    if background:
        if not any("<details" in line for line in background):   # text without its own fold: wrap it in one
            background = (["<details markdown>", f"<summary>{title('background')}: what this report is, and how to read it</summary>", ""]
                          + background + ["", "</details>"])
        if cover:                                 # the cover explains the report, not the system: first in the fold (2.33)
            at = next(i for i, line in enumerate(background) if "</summary>" in line) + 1
            background = background[:at] + [""] + cover + [""] + background[at:]
        out += background + [""]
    out.append(f"## {title('contents')}")
    out.append("")
    out.extend(text("contents"))
    for section_title, _ in sections:
        out.append(f"- [{section_title}](#{_slug(section_title)})")
    out.append("")
    for _, section_lines in sections:
        out.extend(section_lines)
        out.append("")

    wiki_path.write_text("\n".join(add_spacing(out)), encoding='utf-8')
    print(f'Wiki Output: {wiki_path}\n\n')


def ensure_working_directory():
    """ every default path (logs/, reports/, features/) and the project root (../..) is relative to
        test/api_logic_server_behave. Run from anywhere else, the report would silently describe the
        wrong folder (0 rules, no tests), so move to this file's own folder, as behave_run.py does. """
    if not Path("features").is_dir():
        here = Path(__file__).resolve().parent
        print(f"Not run from {here.name}: using {here} as the working directory")
        os.chdir(here)


def print_args(args, msg):
    print(msg)
    for each_arg in args:
        print(f'  {each_arg}')
    print(" ")



# ======================================================================================
#  Transmittal: one dated HTML file to send (2.37)
# ======================================================================================

TRANSMITTAL_JS = {"marked": "https://cdn.jsdelivr.net/npm/marked@15/lib/marked.esm.js",
                  "mermaid": "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs"}
""" the page formats itself in the browser; without a connection it shows the report's text """


def _data_uri(path: Path) -> str:
    import base64, mimetypes
    mime = mimetypes.guess_type(path.name)[0] or ("image/svg+xml" if path.suffix == ".svg" else "application/octet-stream")
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def write_transmittal(wiki: str, project_dir: str, out_dir: str = "") -> Path:
    """ the report as one dated HTML file to send: images embedded, the mermaid diagram drawn, links to files in the
        project shown as plain text (the reader does not have them), page anchors kept """
    import json
    from urllib.parse import unquote
    report = Path(wiki).resolve()
    if not report.is_file():
        raise SystemExit(f"No report at {report}: run 'python requirements_traceability_report.py run' first.")
    root = Path(project_dir).resolve()
    base = report.parent
    md = report.read_text(encoding="utf-8")

    def local(target: str):
        if re.match(r'^(https?:|data:|mailto:|#)', target):
            return None
        p = (base / unquote(target.split("#")[0])).resolve()
        return p if p.is_file() else None

    def md_image(m):
        p = local(m.group(2))
        return f"![{m.group(1)}]({_data_uri(p)})" if p else m.group(0)

    def html_image(m):
        p = local(m.group(2))
        return f'{m.group(1)}{_data_uri(p)}{m.group(3)}' if p else m.group(0)

    def md_link(m):
        return m.group(0) if not local(m.group(2)) and not _is_local_path(m.group(2)) else m.group(1)

    md = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)', md_image, md)
    md = re.sub(r'(<img\b[^>]*?\bsrc=")([^"]+)(")', html_image, md)
    md = re.sub(r'(?<!!)\[([^\]]+)\]\(([^)\s]+)\)', md_link, md)        # files the reader does not have: their names
    md = re.sub(r'<a\s+href="(?!https?:|#)[^"]*"\s*>', '<a>', md)
    stamp = datetime.datetime.now()
    out = Path(out_dir).resolve() if out_dir else base / "transmittal"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{root.name}-RTR-{stamp.strftime('%Y-%m-%d')}.html"
    payload = json.dumps(md).replace("</", "<\\/")
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{html.escape(root.name)} - Requirements Traceability Report (RTR), {stamp.strftime('%B %d, %Y')}</title>
<style>
 body {{ font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; line-height: 1.5; color: #1f2328;
        max-width: 1100px; margin: 0 auto; padding: 24px; }}
 .transmittal {{ background: #f6f8fa; border: 1px solid #d0d7de; border-radius: 6px; padding: 10px 14px; font-size: 0.9em; }}
 table {{ border-collapse: collapse; margin: 12px 0; display: block; overflow-x: auto; }}
 th, td {{ border: 1px solid #d0d7de; padding: 6px 12px; vertical-align: top; }}
 th {{ background: #f6f8fa; }}
 code {{ background: #eff1f3; padding: 1px 4px; border-radius: 4px; font-size: 0.9em; }}
 pre {{ background: #f6f8fa; padding: 12px; overflow-x: auto; }}
 pre.mermaid {{ background: none; }}
 blockquote {{ border-left: 4px solid #d0d7de; margin: 0; padding: 0 16px; color: #3d444d; }}
 img {{ max-width: 100%; }}
 summary {{ cursor: pointer; font-weight: 600; }}
 #fallback {{ white-space: pre-wrap; }}
 @media print {{ details {{ display: block; }} .transmittal {{ break-after: avoid; }} }}
</style></head>
<body>
<div class="transmittal"><b>{html.escape(root.name)}: Requirements Traceability Report (RTR)</b>, a copy made
{stamp.strftime('%B %d, %Y %H:%M')}. It shows the system as it was then; the live report is in the project
(<code>docs/requirements/Requirements Traceability Report.md</code>). Names of project files are shown as text.</div>
<div id="content"><pre id="fallback">{html.escape(md)}</pre></div>
<script type="application/json" id="md">{payload}</script>
<script type="module">
import {{ marked }} from "{TRANSMITTAL_JS['marked']}";
const slug = t => t.toLowerCase().replace(/[^\\w\\- ]/g, "").trim().replace(/ /g, "-");
const content = document.getElementById("content");
content.innerHTML = marked.parse(JSON.parse(document.getElementById("md").textContent));
content.querySelectorAll("h1,h2,h3,h4,h5,h6").forEach(h => {{ if (!h.id) h.id = slug(h.textContent); }});
const blocks = content.querySelectorAll("code.language-mermaid");
blocks.forEach(c => {{ const p = document.createElement("pre"); p.className = "mermaid"; p.textContent = c.textContent;
                      c.parentElement.replaceWith(p); }});
if (blocks.length) {{ const {{ default: mermaid }} = await import("{TRANSMITTAL_JS['mermaid']}");
                     mermaid.initialize({{ startOnLoad: false }}); await mermaid.run(); }}
window.addEventListener("beforeprint", () => content.querySelectorAll("details").forEach(d => d.open = true));
</script>
</body></html>
"""
    path.write_text(page, encoding="utf-8")
    return path


def _is_local_path(target: str) -> bool:
    """ a relative link to a project file (even one that is missing): not a URL, not an anchor """
    return not re.match(r'^(https?:|data:|mailto:|#)', target)


@click.group()
@click.pass_context
def cli(ctx):
    """
    Create the Requirements Traceability Report: requirements, rules, data model, security and
    messages (static), plus test evidence from behave.log and scenario_logic_logs.

    """
    pass


@cli.command("run")
@click.pass_context
@click.option('--behave_log',
              default=f'logs/behave.log',  # cwd set to test/api_logic_server_behave
              help="Log from the behave run")
@click.option('--scenario_logs',
              default=f'logs/scenario_logic_logs',
              help="Per-scenario logic logs")
@click.option('--wiki',
              default=f'../../docs/requirements/Requirements Traceability Report.md',  # all links are computed relative to this folder
              help="Report to write")
@click.option('--template', '--prepend_wiki', 'prepend_wiki',
              default=f'reports/Requirements Traceability Report Template.md',
              help="Your text for the report's introductions (sections marked <!-- section: name -->)")
@click.option('--project_dir',
              default=f'../..',
              help="Project root (default: two levels up from test/api_logic_server_behave)")
def run(ctx, behave_log: str, scenario_logs: str, wiki: str, prepend_wiki: str, project_dir: str):
    ensure_working_directory()
    main(behave_log=behave_log, scenario_logs=scenario_logs, wiki=wiki,
         prepend_wiki=prepend_wiki, project_dir=project_dir)


@cli.command("transmittal")
@click.pass_context
@click.option('--wiki', default=f'../../docs/requirements/Requirements Traceability Report.md', help="The report to send")
@click.option('--project_dir', default=f'../..', help="Project root (default: two levels up from test/api_logic_server_behave)")
@click.option('--out_dir', default='', help="Folder to write to (default: docs/requirements/transmittal)")
def transmittal(ctx, wiki: str, project_dir: str, out_dir: str):
    """ Write the report as one dated HTML file to send (<project>-RTR-<date>.html): images embedded, opens in any browser. """
    ensure_working_directory()
    path = write_transmittal(wiki=wiki, project_dir=project_dir, out_dir=out_dir)
    print(f"Transmittal written: {path} ({path.stat().st_size // 1024} KB)")


@cli.command("modernization")
@click.pass_context
@click.option('--behave_log', default=f'logs/behave.log', help="Log from the behave run (optional)")
@click.option('--scenario_logs', default=f'logs/scenario_logic_logs', help="Per-scenario logic logs (optional)")
@click.option('--report_dir', default=f'../../docs/requirements', help="Folder to write the Modernization Report to")
@click.option('--project_dir', default=f'../..', help="Project root (default: two levels up from test/api_logic_server_behave)")
def modernization(ctx, behave_log: str, scenario_logs: str, report_dir: str, project_dir: str):
    """ Write the Modernization Report only: what was read, what was built, the declarative share (no test run needed). """
    ensure_working_directory()
    modernization_only(behave_log=behave_log, scenario_logs=scenario_logs, project_dir=project_dir, report_dir=report_dir)


if __name__ == '__main__':  # debugger & python command line start here
    print(f'\nRequirements Traceability Report {__version__}, started at {os.getcwd()}')
    commands = sys.argv
    if len(sys.argv) > 1:
        print_args(commands, f'\n\nCommand Line Arguments:')
    cli()
