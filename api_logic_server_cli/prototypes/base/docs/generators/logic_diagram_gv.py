"""
logic_diagram_gv.py — Generate a Graphviz logic dependency diagram.

Two-layer design (matches LogicBank wiki style):
  - Schema layer : table boxes (only tables involved in logic), FK crow's-foot lines
  - Logic layer  : numbered arrows showing rule chain, starting from a trigger node
  - Legend       : numbered rule list at bottom-center

Usage (from the project root; this file is <project>/docs/generators/logic_diagram_gv.py):
    python docs/generators/logic_diagram_gv.py [<requirement>]
    python docs/generators/logic_diagram_gv.py --each
  From the Manager root, name the file instead:  python <project>/docs/generators/logic_diagram_gv.py --each

    --each  → one scoped diagram per logic file (use case), i.e. the <requirement> form run once
              for every file under logic_discovery/ (system/ files and files with no rules are skipped)

    <requirement> is optional — matches logic file names or directory names:
        (none)              → all rules, all tables
        check_credit        → only rules in files matching *check_credit*
        place_order         → all files under logic_discovery/place_order/
        clvs_eligibility    → only rules in *clvs_eligibility*

Output:
    docs/requirements/logic_diagram[_<req>].svg
    docs/requirements/logic_diagram[_<req>].dot

Requires: graphviz dot binary (brew install graphviz)

Changelog:
  2.2 - Model aliases in logic files are resolved (`Task = models.SysTaskOrderApproval`, then `derive=Task.x`): the
        rules of an aliased file were drawn on a table named Task, which has no columns in the model (Dec 2026).
  2.1 - The column note of a formula (= <expr>) and of a sum or count is HTML-escaped, like the "set on" note: a
        formula such as 'Customer' if won_count > 0 else 'Prospect' put a raw > into the label, and dot failed with
        a syntax error (the full diagram, and the requirement's diagram reported as "no rules"). Dec 2026, sample_crm.
  2.0 - Lives in each project (docs/generators/), and finds its project from its own location: it works for nested
        projects (samples/data_modeling/...) and for projects outside a Manager. It was a Manager tool in
        system/ApiLogicServer-Internal-Dev/, which keeps a stub that runs this one (Dec 2026).
  1.9 - A requirement's diagram goes in the folder that holds its requirements.md, which mirrors the logic path,
        process included (docs/requirements/order_to_cash/place_order/); docs/requirements/<requirement>/ otherwise.
  1.8 - Rule.formula(when_condition=) (LogicBank 1.35.02): a column SET ON an event. Its condition's columns are
        drawn as inputs, the column note reads "set on <condition>" (not "= ..."; for column == 'value', just
        "set on value"), and the legend reads
        "col = <expr> set on <condition>". A when_condition named by a variable (approving = lambda row: ...) is
        resolved from the file.
  1.7 - Rule.state is drawn: the state column is derived from its action attribute and the columns its
        routing conditions read (e.g. fulfillment_status from fulfillment_action and green_quantity).
        It was silently dropped before. Legend: status = state(action, Transitions) [condition names].
        Row attributes no longer match inside logic_row.x / old_row.x (a 'session' column appeared).
        Sum and count columns get the same short note as formulas (= sum(Item.quantity), = count(Item)),
        truncated at 30 characters; the where= stays in the legend.
  1.6 - Parents above children, always (top-to-bottom; the left-to-right layout for 7+ tables made diagrams far too
        wide). A table's foreign key to itself (eg a payment reversing a payment) no longer blocks the ranking (it
        put every table in one row). Plain row_event is drawn (it was missed), and an event that inserts rows
        (logic_row.new_logic_row(models.X), in its function or a helper it calls) gets an "inserts" edge to each
        table X in the diagram: allocation and posting events now show what they create.
  1.5 - <requirement> matches a whole folder or file name under logic/logic_discovery first, and a substring of
        the path only when no name matches. With process folders (logic_discovery/<process>/<use case>/...), a
        substring match took every file of a process whose name contained the requirement's ('credit' matched all of
        order_to_credit/). --each is unaffected only by accident before; now by design.
  1.4 - --each: one scoped diagram per logic file (use case) in a single run; a file that yields
        no rules is reported and skipped instead of ending the run.
  1.3 - STI subtype grouping: tables with 2+ show_when discriminator groups in
        ui/admin/admin.yaml (e.g. Employee: Type=hourly, Type=commissioned,
        military=yes) now group those columns together with a tinted
        background + small divider label within the SAME table box — no
        separate boxes, no edge redirection. Shared columns render first,
        each subtype group's columns follow, in admin.yaml's first-seen
        order. All existing formula/copy/sum arcs are untouched (still
        addressed by table:column port, unaffected by grouping).
  1.2 - Uniform dark-grey logic arrows (style distinguishes type, not colour)
        Explicit left/right port boxes flanking each attribute name
        Intra-table formula shown as annotation on column, not self-loop
        Event nodes clustered on right margin
        Inline edge labels dropped — number only, legend carries description
        More breathing room (ranksep/nodesep increased)
  1.1 - calling= function names stripped of angle brackets (Graphviz HTML fix)
        Output moved to docs/requirements/
  1.0 - Initial version
"""

import re
import sys
import subprocess
from pathlib import Path
from collections import defaultdict


def _logic_src(path) -> str:
    """ a logic file's source, with module-level model aliases (`Task = models.SysTaskOrderApproval`) replaced by the
        model class, so `Task.respond_by` reads as SysTaskOrderApproval.respond_by. Only code names change (not strings
        or comments, not attributes like x.Task), and no line moves. Same as the traceability report's (2.45). """
    import ast as _a, io as _io, tokenize as _tk
    src = Path(path).read_text(encoding="utf-8")
    try:
        tree = _a.parse(src)
    except SyntaxError:
        return src
    aliases = {}
    for node in tree.body:
        if isinstance(node, _a.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], _a.Name) \
                and isinstance(node.value, _a.Attribute) and isinstance(node.value.value, (_a.Name, _a.Attribute)) \
                and _a.unparse(node.value.value) in ("models", "database.models") \
                and node.targets[0].id != node.value.attr:
            aliases[node.targets[0].id] = node.value.attr
    if not aliases:
        return src
    edits, prev = [], None
    try:
        for tok in _tk.generate_tokens(_io.StringIO(src).readline):
            if tok.type == _tk.NAME and tok.string in aliases and not (prev and prev.string == "."):
                edits.append((tok.start[0], tok.start[1], len(tok.string), aliases[tok.string]))
            if tok.type not in (_tk.NL, _tk.COMMENT):
                prev = tok
    except (_tk.TokenError, IndentationError):
        return src
    lines = src.splitlines(True)
    for line, col, length, cls in sorted(edits, reverse=True):
        lines[line - 1] = lines[line - 1][:col] + cls + lines[line - 1][col + length:]
    return "".join(lines)


# ── colours ───────────────────────────────────────────────────────────────────
C_TABLE_FILL    = "#4a6fa5"   # table header
C_TABLE_FONT    = "white"
C_COL_FILL      = "#dbe4f0"   # column cell background
C_COL_FONT      = "#1a1a2e"
C_PORT_FILL     = "#b8cce8"   # left/right anchor port cells — slightly darker
C_CONSTRAINT    = "#c0392b"   # red border on constrained table
C_TRIGGER_FILL  = "#e8f5e9"
C_TRIGGER_BORD  = "#27ae60"

# Logic flow arrows — all uniform dark grey; style (solid/dashed) distinguishes type
C_FLOW          = "#444444"   # all logic arrows
C_FLOW_LIGHT    = "#444444"   # logic arrows
C_INTRA_ARC     = "#445544"   # sentinel colour for intra-table arcs — post-processor finds these
C_EVENT         = "#27ae60"   # events stay green — genuinely different (side-effects)
C_FK            = "#e0e0e0"   # very faint FK lines

# Formula annotation colour on column cell
C_FORMULA_ANN   = "#e67e22"   # orange text annotation inside column

# STI subtype grouping — subtle tints, one per discriminator group, cycled if >4.
# Shared (non-subtype) columns keep the default C_COL_FILL.
C_SUBTYPE_TINTS = ["#fdf3e0", "#e6f3ea", "#f0e6f5", "#e6eef8"]
C_SUBTYPE_LABEL = "#7a5c00"   # muted brown-gold text for the subtype group header row


# ── regex ─────────────────────────────────────────────────────────────────────
_RE_SUM     = re.compile(r'Rule\.sum\s*\([^)]*derive\s*=\s*([^\s,)]+)[^)]*as_sum_of\s*=\s*([^\s,)]+)([^)]*\))', re.DOTALL)
_RE_COUNT   = re.compile(r'Rule\.count\s*\([^)]*derive\s*=\s*([^\s,)]+)[^)]*as_count_of\s*=\s*([^\s,)]+)([^)]*\))', re.DOTALL)
_RE_FORMULA = re.compile(r'Rule\.formula\s*\([^)]*derive\s*=\s*([^\s,)]+)[^)]*as_expression\s*=\s*lambda\s+row\s*:', re.DOTALL)
_RE_FORMULA_CALL = re.compile(r'Rule\.formula\s*\([^)]*derive\s*=\s*([^\s,)]+)[^)]*calling\s*=\s*([^\s,)]+)', re.DOTALL)
_RE_COPY    = re.compile(r'Rule\.copy\s*\([^)]*derive\s*=\s*([^\s,)]+)[^)]*from_parent\s*=\s*([^\s,)]+)', re.DOTALL)
_RE_CONSTR  = re.compile(r'Rule\.constraint\s*\([^)]*validate\s*=\s*([^\s,)]+)', re.DOTALL)
_RE_EVENT   = re.compile(   # 1.6: row_event too; stays within one Rule call (a lambda's ")" no longer ends the match)
    r'Rule\.(after_flush_row_event|commit_row_event|early_row_event|row_event)\s*\('
    r'(?:(?!Rule\.)[\s\S])*?on_class\s*=\s*([^\s,)]+)(?:(?!Rule\.)[\s\S])*?calling\s*=\s*([^\s,)]+)')
_RE_ALLOCATE = re.compile(   # 1.6: Allocate(provider=X, recipients=f, creating_allocation=Y, while_calling_allocator=g)
    r'\bAllocate\s*\((?:(?!Rule\.)[\s\S])*?\)\s*(?:#[^\n]*)?$', re.MULTILINE)
_RE_STATE = re.compile(r'Rule\.state\s*\(')   # 1.7: Rule.state(column=, action=, transitions=, conditions={...})
_RE_NEW_ROW = re.compile(r'new_logic_row\(\s*(?:models\.)?(\w+)')
_RE_ROW_ATTR = re.compile(r'(?<![\w.])row\.([A-Za-z_][A-Za-z0-9_]*)')   # 1.7: not logic_row.session, old_row.x

# DBML: Ref: Child.(fk_col) > Parent.(id)
_RE_DBML_REF = re.compile(r'Ref:\s*(\w+)\.\((\w+)\)\s*>\s*(\w+)\.\((\w+)\)')

# admin.yaml: resource block header, attribute name, and show_when discriminator
_RE_ADMIN_RESOURCE  = re.compile(r'^  (\w+):\s*$')
_RE_ADMIN_ATTR_NAME = re.compile(r'^\s*-\s*name:\s*(\w+)\s*$')
_RE_ADMIN_SHOW_WHEN = re.compile(r'show_when:\s*record\["(\w+)"\]\s*==\s*"(\w+)"')

_SKIP_ATTRS = {'order', 'customer', 'product', 'item', 'supplier',
               'order_list', 'item_list', 'product_supplier_list',
               'sys_email', 'sysemail'}


def _html_escape(text):
    """Text for a Graphviz HTML label (a condition may hold < > &)."""
    import html
    return html.escape(text, quote=False)


def _formula_when(src, start):
    """1.8: the when_condition of the Rule.formula call starting at `start`, as shown (row. stripped), or ""."""
    return re.sub(r'\b(logic_row\.|row\.)', '', _when_src(src, start)).strip()


def _when_src(src, start):
    """1.8: the when_condition source of the Rule.formula call starting at `start` (row. kept, for dependencies), or "".
    Follows a variable (when_condition=approving) to its `approving = lambda row: ...` line."""
    open_paren = src.find("(", start)
    if open_paren < 0:
        return ""
    depth, i = 0, open_paren
    while i < len(src):
        if src[i] in '([{':
            depth += 1
        elif src[i] in ')]}':
            depth -= 1
            if depth == 0:
                break
        i += 1
    call = src[open_paren + 1:i]
    m = re.search(r'when_condition\s*=\s*', call)
    if not m:
        return ""
    rest = call[m.end():]
    lam = re.match(r'lambda[^:]*:', rest)
    if lam:
        body = _extract_lambda_body(rest, lam.end())
    else:
        name = re.match(r'[A-Za-z_][A-Za-z0-9_]*', rest)
        if not name:
            return ""
        var = re.search(rf'^\s*{name.group(0)}\s*=\s*lambda[^:]*:(.*)$', src, re.MULTILINE)
        if not var:
            return name.group(0)
        body = var.group(1).strip()
    return body.strip()


def _extract_lambda_body(src, start):
    """
    Return the lambda expression body starting at `start` (just after "lambda row:"),
    ending where the ENCLOSING Rule.formula(...) call's parens close — i.e. at the
    first ')' that would bring paren depth to -1 relative to `start`, or a top-level
    ',' (e.g. before a trailing no_prune= kwarg). A naive "stop at next )" breaks on
    any expression with its own nested parens (e.g. "Decimal(0)"), truncating mid-call.
    """
    depth = 0
    i = start
    n = len(src)
    while i < n:
        ch = src[i]
        if ch in '([{':
            depth += 1
        elif ch in ')]}':
            if depth == 0:
                return src[start:i].strip()
            depth -= 1
        elif ch == ',' and depth == 0:
            return src[start:i].strip()
        i += 1
    return src[start:].strip()


def _strip(name):
    return re.sub(r'^models\.', '', name.strip())

def _cls(dotted):
    return dotted.split('.')[0]

def _col(dotted):
    parts = dotted.split('.')
    return parts[1] if len(parts) > 1 else dotted

def _port(dotted):
    return re.sub(r'[^A-Za-z0-9_]', '_', dotted)

def _clean(name):
    """Strip angle brackets and other Graphviz-unsafe chars."""
    return re.sub(r'[<>]', '', name)


# ── DBML parser ───────────────────────────────────────────────────────────────

def parse_dbml(project_dir: Path):
    dbml_path = project_dir / "docs" / "db.dbml"
    if not dbml_path.exists():
        return [], {}
    src = dbml_path.read_text(encoding="utf-8")
    fk_edges = []
    fk_parents = defaultdict(set)
    for m in _RE_DBML_REF.finditer(src):
        child, child_col, parent, parent_col = m.groups()
        fk_edges.append((child, child_col, parent, parent_col))
        fk_parents[child].add(parent)
    return fk_edges, fk_parents


# ── admin.yaml STI subtype parser ──────────────────────────────────────────────

def parse_admin_subtypes(project_dir: Path):
    """
    Detect Single Table Inheritance subtype groupings from ui/admin/admin.yaml's
    show_when entries — the same source the CE uses to hide/show subtype-specific
    fields in the Admin UI (record["Type"] == "hourly", record["military"] == "yes").

    Returns: table -> discriminator -> [col, col, ...]
      e.g. {"Employee": {"Type=hourly": ["hourly_rate", "union_dues", ...],
                          "Type=commissioned": ["base_salary", "commission_total"],
                          "military=yes": ["branch", "rank", "service_years", ...]}}

    A table with 2+ distinct discriminator groups is treated as STI; a single
    group (or none) is not enough to justify grouping in the diagram.
    """
    admin_path = project_dir / "ui" / "admin" / "admin.yaml"
    from_admin = _parse_admin_show_when(admin_path) if admin_path.exists() else {}
    if from_admin:
        return from_admin
    try:   # no show_when in admin.yaml (it is often still the starter stub): read the groups from the rules
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from ontology_gv import infer_subtype_groups
        return {t: {f"{c}={v}": cols for (c, v), cols in g.items()} for t, g in infer_subtype_groups(project_dir).items()}
    except Exception:
        return {}


def _parse_admin_show_when(admin_path: Path):
    """table -> discriminator -> [cols] from admin.yaml show_when entries (2+ groups per table)."""
    subtypes = defaultdict(lambda: defaultdict(list))
    current_resource = None
    current_attr = None
    in_resources = False
    in_attributes = False

    for raw_line in admin_path.read_text(encoding="utf-8").splitlines():
        if raw_line == 'resources:':
            in_resources = True
            continue
        if not in_resources:
            continue

        m = _RE_ADMIN_RESOURCE.match(raw_line)
        if m:
            current_resource = m.group(1)
            in_attributes = False
            continue

        if current_resource is None:
            continue

        stripped = raw_line.strip()
        if stripped == 'attributes:':
            in_attributes = True
            continue
        if stripped in ('tab_groups:',) or (stripped.endswith(':') and not stripped.startswith('-')
                                             and raw_line.startswith('    ')):
            in_attributes = False

        if not in_attributes:
            continue

        m = _RE_ADMIN_ATTR_NAME.match(raw_line)
        if m:
            current_attr = m.group(1)
            continue

        m = _RE_ADMIN_SHOW_WHEN.search(raw_line)
        if m and current_attr:
            discrim, value = m.groups()
            key = f"{discrim}={value}"
            subtypes[current_resource][key].append(current_attr)

    # Only keep tables with 2+ distinct discriminator groups — a single group
    # isn't a meaningful STI grouping for diagram purposes.
    return {t: dict(groups) for t, groups in subtypes.items() if len(groups) >= 2}


def topo_rank(tables, fk_parents, all_fk_parents=None):
    fk = all_fk_parents if all_fk_parents else fk_parents
    ranks = {}
    for _ in range(len(tables) + 2):
        changed = False
        for t in list(tables):
            parents_in_diagram = (fk.get(t, set()) - {t}) & set(tables)   # a self-reference is not a parent (1.6)
            parents_full       = fk.get(t, set()) - {t}
            if not parents_full:
                new_rank = 0
            elif not parents_in_diagram:
                new_rank = 0
            else:
                parent_ranks = [ranks.get(p) for p in parents_in_diagram]
                if any(r is None for r in parent_ranks):
                    continue
                new_rank = max(parent_ranks) + 1
            if ranks.get(t) != new_rank:
                ranks[t] = new_rank
                changed = True
        if not changed:
            break
    for t in tables:
        if t not in ranks:
            ranks[t] = 0
    return ranks


# ── logic file parser ─────────────────────────────────────────────────────────

def find_logic_files(project_dir: Path, requirement: str = None):
    files = []
    declare = project_dir / "logic" / "declare_logic.py"
    if declare.exists() and requirement is None:
        files.append((declare, "logic/declare_logic.py"))

    disc = project_dir / "logic" / "logic_discovery"
    if disc.exists():
        candidates = []
        for py in sorted(disc.rglob("*.py")):
            if py.name in ("auto_discovery.py", "__init__.py", "use_case.py"):
                continue
            candidates.append((py, str(py.relative_to(project_dir))))
        if requirement is None:
            files += candidates
        else:
            # a whole folder or file name first (credit matches credit.py, not everything under order_to_credit/);
            # a substring of the path only when no name matches, as before 1.5
            wanted = requirement.lower()
            by_name = [(py, rel) for py, rel in candidates
                       if wanted in [part.lower() for part in py.relative_to(disc).parent.parts] + [py.stem.lower()]]
            files += by_name or [(py, rel) for py, rel in candidates if wanted in rel.lower()]
    return files


def _scan_function_docstring(src, func_name):
    """Return the first line of the docstring for func_name, or '' if none."""
    pat = re.compile(
        r'def\s+' + re.escape(func_name) + r'\s*\(.*?\).*?:\s*\n\s*"""(.*?)"""',
        re.DOTALL
    )
    m = pat.search(src)
    if not m:
        return ''
    # First line only
    first = m.group(1).strip().splitlines()[0].strip()
    return first


def _function_source(src, func_name):
    """The body of a named top-level function in src, or ""."""
    pat = re.compile(
        r'def\s+' + re.escape(func_name) + r'\s*\(.*?\).*?:\n(.*?)(?=\ndef |\nclass |\Z)',
        re.DOTALL
    )
    m = pat.search(src)
    return m.group(1) if m else ""


def _inserted_tables(src, func_name):
    """Tables an event function inserts rows into: logic_row.new_logic_row(models.X) in its body, or in a helper
    function of the same file it calls (one level)."""
    body = _function_source(src, func_name)
    tables = _RE_NEW_ROW.findall(body)
    for helper in set(re.findall(r'\b(_\w+)\s*\(', body)):
        if helper != func_name:
            tables += _RE_NEW_ROW.findall(_function_source(src, helper))
    return list(dict.fromkeys(tables))


def _scan_function_body(src, func_name):
    """
    Find the body of a named function in src and return all row.attr references.
    Used to resolve deps for Rule.formula(calling=func_name).
    """
    # Match: def func_name(row, ...) up to next def/class at same indent level
    pat = re.compile(
        r'def\s+' + re.escape(func_name) + r'\s*\(.*?\).*?:\n(.*?)(?=\ndef |\nclass |\Z)',
        re.DOTALL
    )
    m = pat.search(src)
    if not m:
        return []
    return _RE_ROW_ATTR.findall(m.group(1))


def parse_rules(files):
    rules = []
    seen_constraints = set()
    for path, rel in files:
        src = _logic_src(path)
        for m in _RE_SUM.finditer(src):
            where_cols = [a for a in _RE_ROW_ATTR.findall(m.group(3) or "")
                          if a.lower() not in _SKIP_ATTRS]
            rules.append({"type":"sum", "derive":_strip(m.group(1)),
                          "source":_strip(m.group(2)),
                          "where_cols": where_cols, "file":rel})
        for m in _RE_COUNT.finditer(src):
            where_cols = [a for a in _RE_ROW_ATTR.findall(m.group(3) or "")
                          if a.lower() not in _SKIP_ATTRS]
            rules.append({"type":"count", "derive":_strip(m.group(1)),
                          "source":_strip(m.group(2)),
                          "where_cols": where_cols, "file":rel})
        for m in _RE_FORMULA.finditer(src):
            derive = _strip(m.group(1))
            expr_body = _extract_lambda_body(src, m.end())
            deps = [f"{_cls(derive)}.{a}" for a in _RE_ROW_ATTR.findall(expr_body)
                    if a.lower() not in _SKIP_ATTRS]
            when = _formula_when(src, m.start())                       # 1.8: set on an event
            if when:
                deps += [f"{_cls(derive)}.{a}" for a in _RE_ROW_ATTR.findall(_when_src(src, m.start()))
                         if a.lower() not in _SKIP_ATTRS]
            deps = list(dict.fromkeys(d for d in deps if d != derive))
            if not deps:
                deps = [_cls(derive)]
            # Store cleaned expression for annotation: strip "row." prefix
            expr_clean = re.sub(r'row\.', '', expr_body).strip()
            rules.append({"type":"formula", "derive":derive, "deps":deps,
                          "expr": expr_clean, "when": when, "file":rel})
        for m in _RE_FORMULA_CALL.finditer(src):
            derive = _strip(m.group(1))
            calling = re.sub(r'[^A-Za-z0-9_.]', '', m.group(2).strip())
            # Scan the actual function body for row.attr deps
            body_attrs = _scan_function_body(src, calling.split('.')[-1])
            deps = [f"{_cls(derive)}.{a}" for a in body_attrs
                    if a.lower() not in _SKIP_ATTRS]
            when = _formula_when(src, m.start())                       # 1.8: set on an event
            if when:
                deps += [f"{_cls(derive)}.{a}" for a in _RE_ROW_ATTR.findall(_when_src(src, m.start()))
                         if a.lower() not in _SKIP_ATTRS]
            deps = list(dict.fromkeys(d for d in deps if d != derive))
            if not deps:
                # fallback: show the function name as dep
                deps = [f"{_cls(derive)}.{calling}"]
            rules.append({"type":"formula", "derive":derive, "deps":deps,
                          "calling":calling, "when": when, "file":rel})
        for m in _RE_COPY.finditer(src):
            rules.append({"type":"copy", "derive":_strip(m.group(1)),
                          "source":_strip(m.group(2)), "file":rel})
        for m in _RE_CONSTR.finditer(src):
            entity = _strip(m.group(1))
            if entity not in seen_constraints:
                seen_constraints.add(entity)
                rules.append({"type":"constraint", "entity":entity, "file":rel})
        for m in _RE_EVENT.finditer(src):
            calling = m.group(3).strip()
            rules.append({"type":"event", "kind":m.group(1),
                          "on":_strip(m.group(2)), "calling":calling, "file":rel,
                          "inserts": _inserted_tables(src, calling.split('.')[-1])})
        for m in _RE_ALLOCATE.finditer(src):   # 1.6: an Allocate is drawn as an event that inserts the allocation rows
            text = m.group(0)
            def arg(name):
                found = re.search(name + r'\s*=\s*([^\s,)]+)', text)
                return found.group(1).strip() if found else None
            provider, creating, allocator = arg('provider'), arg('creating_allocation'), arg('while_calling_allocator')
            if provider is None or creating is None:
                continue
            label = (arg('name') or allocator or 'allocate').strip('"\'')
            inserts = [_strip(creating)] + (_inserted_tables(src, allocator.split('.')[-1]) if allocator else [])
            rules.append({"type":"event", "kind":"allocate", "on":_strip(provider), "calling":label, "file":rel,
                          "inserts": list(dict.fromkeys(inserts))})
        for m in _RE_STATE.finditer(src):   # 1.7
            depth, i = 0, m.end()                               # the call's arguments, to its closing paren
            while i < len(src) and not (src[i] == ')' and depth == 0):
                depth += 1 if src[i] in '([{' else -1 if src[i] in ')]}' else 0
                i += 1
            text = src[m.end():i]
            col = re.search(r'column\s*=\s*([^\s,)]+)', text)
            if not col:
                continue
            derive = _strip(col.group(1))
            act = re.search(r'action\s*=\s*["\']([A-Za-z_]\w*)', text)
            trans = re.search(r'transitions\s*=\s*([^\s,)]+)', text)
            conds = re.findall(r'["\']([A-Za-z_]\w*)["\']\s*:\s*lambda', text)
            deps = ([f"{_cls(derive)}.{act.group(1)}"] if act else []) + \
                   [f"{_cls(derive)}.{a}" for a in _RE_ROW_ATTR.findall(text.split('conditions', 1)[1] if 'conditions' in text else '')
                    if a.lower() not in _SKIP_ATTRS]
            deps = [d for d in dict.fromkeys(deps) if d != derive] or [_cls(derive)]
            expr = f"state({act.group(1) if act else ''}, {_cls(_strip(trans.group(1))) if trans else ''})"
            if conds:
                expr += f" [{', '.join(conds)}]"
            rules.append({"type":"formula", "derive":derive, "deps":deps, "expr":expr, "state":True, "file":rel})
    return rules


def tables_in_rules(rules):
    tables = set()
    for r in rules:
        t = r["type"]
        if t in ("sum", "copy"):
            tables.add(_cls(r["derive"])); tables.add(_cls(r["source"]))
        elif t == "formula":
            tables.add(_cls(r["derive"]))
            for d in r["deps"]: tables.add(_cls(d))
        elif t == "count":
            tables.add(_cls(r["derive"])); tables.add(r["source"])
        elif t == "constraint":
            tables.add(r["entity"])
        elif t == "event":
            tables.add(r["on"])
    return {t for t in tables if '<' not in t and '.' not in t}


def cols_in_rules(rules):
    table_cols = defaultdict(list)
    # collect intra-table formula annotations: derive -> [dep_col, ...]
    intra_formula = defaultdict(list)

    def reg(dotted):
        if '.' not in dotted:
            return
        t, c = _cls(dotted), _col(dotted)
        if c not in table_cols[t]:
            table_cols[t].append(c)

    for r in rules:
        t = r["type"]
        if t in ("sum", "copy"):
            reg(r["derive"]); reg(r["source"])
        elif t == "formula":
            reg(r["derive"])
            for d in r["deps"]:
                if _cls(d) == _cls(r["derive"]):
                    # intra-table dep — register the col AND note for annotation
                    col_name = _col(d)
                    tbl = _cls(d)
                    if col_name not in table_cols[tbl]:
                        table_cols[tbl].append(col_name)
                    intra_formula[r["derive"]].append(col_name)
                else:
                    reg(d)
        elif t == "count":
            reg(r["derive"])
            # where= clause attrs belong to the child/source table
            src = r["source"]
            for wc in r.get("where_cols", []):
                if wc not in table_cols[src]:
                    table_cols[src].append(wc)
        elif t == "sum":
            # where= clause attrs belong to the child/source table
            src_t = _cls(r["source"])
            for wc in r.get("where_cols", []):
                if wc not in table_cols[src_t]:
                    table_cols[src_t].append(wc)

    return table_cols, intra_formula


def infer_trigger(rules, fk_parents):
    derived_by_agg   = {_cls(r["derive"]) for r in rules if r["type"] in ("sum","count")}
    has_formula_copy = {_cls(r["derive"]) for r in rules if r["type"] in ("formula","copy")}
    candidates = has_formula_copy - derived_by_agg
    if not candidates:
        tables = tables_in_rules(rules)
        ranks  = topo_rank(tables, fk_parents)
        if ranks:
            max_rank   = max(ranks.values())
            candidates = {t for t, r in ranks.items() if r == max_rank}
    if candidates:
        counts = defaultdict(int)
        for r in rules:
            if r["type"] in ("formula","copy"):
                counts[_cls(r["derive"])] += 1
        return max(candidates, key=lambda t: counts.get(t, 0))
    return None


# ── DOT builder ───────────────────────────────────────────────────────────────

def build_dot(rules, project_name, fk_edges, fk_parents, req_label=None, subtypes=None):

    involved_tables  = tables_in_rules(rules)
    table_cols, intra_formula = cols_in_rules(rules)
    constraint_tbls  = {r["entity"] for r in rules if r["type"] == "constraint"}
    event_rules      = [r for r in rules if r["type"] == "event"]
    subtypes         = subtypes or {}

    # ── STI subtype column grouping (single box, tinted rows) ────────────────
    # col_group[(table, col)] -> discriminator key (e.g. "Type=hourly"), only
    # for columns belonging to a detected subtype group. Columns not in the
    # map are "shared" and keep the default row colour. Group order is by
    # first appearance in admin.yaml — stable across regenerations.
    col_group  = {}     # (table, col) -> discrim_key
    group_tint = {}     # (table, discrim_key) -> hex colour
    group_order = defaultdict(list)   # table -> [discrim_key, ...] in first-seen order
    for table, groups in subtypes.items():
        if table not in involved_tables:
            continue
        for i, (discrim_key, cols) in enumerate(groups.items()):
            tint = C_SUBTYPE_TINTS[i % len(C_SUBTYPE_TINTS)]
            group_tint[(table, discrim_key)] = tint
            group_order[table].append(discrim_key)
            for c in cols:
                if c in table_cols.get(table, []):
                    col_group[(table, c)] = discrim_key

    visible_fks = [(c, cc, p, pc) for (c, cc, p, pc) in fk_edges
                   if c in involved_tables and p in involved_tables and c != p]   # 1.6: no self-reference loops

    ranks = topo_rank(involved_tables, fk_parents, all_fk_parents=fk_parents)
    rank_groups = defaultdict(list)
    for t, r in ranks.items():
        rank_groups[r].append(t)

    # causal order: copy → formula → sum/count (deepest child first)
    sums_counts = [r for r in rules if r["type"] in ("sum","count")]
    sums_counts.sort(key=lambda r: -ranks.get(_cls(r["source"]), 0))
    chain_rules = (
        [r for r in rules if r["type"] == "copy"] +
        [r for r in rules if r["type"] == "formula"] +
        sums_counts
    )

    trigger_table = infer_trigger(rules, fk_parents)

    title = f"Logic Diagram — {project_name}"
    if req_label:
        title += f"  [{req_label}]"

    # Choose layout direction based on table count.
    # TB (top-to-bottom): good for small diagrams — wide ranks, compact height.
    # LR (left-to-right): better for large diagrams — hierarchy flows left→right,
    #   fewer nodes share a rank, so the diagram is tall rather than very wide.
    # 1.6: always top-to-bottom, so parents are above their children; LR (used for 7+ tables) made diagrams very wide.
    n_tables = len(involved_tables)
    rankdir  = 'TB'
    nodesep  = 0.5
    ranksep  = 0.8

    lines = []
    w = lines.append

    w('digraph logic {')
    w(f'  graph [rankdir={rankdir}, fontname="Helvetica", fontsize=13,')
    w(f'         label=<<B>{title}</B>>, labelloc=t,')
    w(f'         pad=0.4, nodesep={nodesep:.2f}, ranksep={ranksep:.2f}, bgcolor="white",')
    w(f'         splines=spline]')
    w(f'  node  [fontname="Helvetica", fontsize=11, shape=plaintext]')
    w(f'  edge  [fontname="Helvetica", fontsize=10]')
    w('')

    # ── trigger node ──────────────────────────────────────────────────────────
    if trigger_table:
        w('  // ── trigger ─────────────────────────────────────────────────────')
        w(f'  TRIGGER [label=<<TABLE BORDER="2" CELLBORDER="0" CELLPADDING="5" '
          f'BGCOLOR="{C_TRIGGER_FILL}" COLOR="{C_TRIGGER_BORD}">'
          f'<TR><TD><FONT COLOR="{C_TRIGGER_BORD}"><B>&#9889; {trigger_table} inserted</B>'
          f'</FONT></TD></TR></TABLE>>, shape=plaintext]')
        w('')

    # ── schema nodes ──────────────────────────────────────────────────────────
    # Each column row: [narrow port_w cell][attr name — with formula annotation][narrow port_e cell]
    w('  // ── schema layer ──────────────────────────────────────────────────')
    for table in sorted(involved_tables):
        all_cols     = table_cols.get(table, [])
        border_color = C_CONSTRAINT if table in constraint_tbls else C_TABLE_FILL
        border_width = 3 if table in constraint_tbls else 1

        # Reorder so shared columns come first, then each subtype group's
        # columns together (in first-seen admin.yaml order) — this is what
        # makes the tinted-row grouping visually contiguous instead of
        # scattered through the column list.
        shared_cols = [c for c in all_cols if (table, c) not in col_group]
        cols = list(shared_cols)
        for discrim_key in group_order.get(table, []):
            cols += [c for c in all_cols if col_group.get((table, c)) == discrim_key]

        # header spans all 3 columns
        col_rows = (f'<TR>'
                    f'<TD COLSPAN="3" BGCOLOR="{C_TABLE_FILL}">'
                    f'<FONT COLOR="{C_TABLE_FONT}"><B> {table} </B></FONT>'
                    f'</TD></TR>')

        # build calling= name lookup for annotation: derive -> function name
        calling_map = {r["derive"]: r["calling"].split(".")[-1]
                       for r in rules if r["type"] == "formula" and r.get("calling")}

        # build "feeds" lookup: col -> list of (seq, derived_col_short)
        # so plain input cols can show "→ amount (2)" inline
        feeds_map = defaultdict(list)
        for seq_r, r in enumerate(chain_rules, 1):
            if r["type"] == "formula":
                dst = r["derive"]
                dst_short = _col(dst)
                plain_intra_deps = [
                    d for d in r["deps"]
                    if _cls(d) == _cls(dst) and d != dst
                    and d not in {r2["derive"] for r2 in rules if r2["type"] in ("sum","count","formula")}
                ]
                for dep in plain_intra_deps:
                    feeds_map[dep].append((seq_r, dst_short))

        prev_group = None
        for c in cols:
            port   = _port(f"{table}.{c}")
            port_w = port + "_w"
            port_e = port + "_e"

            # STI subtype grouping: insert a thin divider row when entering a
            # new (or the first) subtype group, and tint this row's cell.
            this_group = col_group.get((table, c))
            if this_group != prev_group and this_group is not None:
                divider_label = this_group.replace('=', ': ')
                divider_tint  = group_tint.get((table, this_group), C_COL_FILL)
                col_rows += (
                    f'<TR><TD BGCOLOR="{border_color}"></TD>'
                    f'<TD BGCOLOR="{divider_tint}" CELLPADDING="2">'
                    f'<FONT COLOR="{C_SUBTYPE_LABEL}" POINT-SIZE="9"><B> {divider_label} </B></FONT></TD>'
                    f'<TD BGCOLOR="{border_color}"></TD></TR>'
                )
            prev_group = this_group
            row_fill = group_tint.get((table, this_group), C_COL_FILL) if this_group else C_COL_FILL

            # formula annotation — prefer "= _func(row)" for calling= rules,
            # fall back to "= f(a, b)" for inline lambdas with few deps
            ann = ""
            full_col = f"{table}.{c}"
            # find matching formula rule for this column
            formula_rule = next((r for r in rules
                                 if r["type"] == "formula" and r["derive"] == full_col), None)
            if formula_rule and formula_rule.get("when"):              # 1.8: set on an event
                when = formula_rule["when"]
                one_value = re.match(r"^[A-Za-z_][A-Za-z0-9_]*\s*==\s*['\"]([^'\"]+)['\"]$", when)
                expr = "set on " + (one_value.group(1) if one_value else when)  # col == 'v' shows as v; legend has all
                if len(expr) > 30:
                    expr = expr[:27] + "..."
                ann = (f' <FONT COLOR="{C_FORMULA_ANN}" POINT-SIZE="9">{_html_escape(expr)}</FONT>')
            elif full_col in calling_map:
                fn = calling_map[full_col]
                ann = (f' <FONT COLOR="{C_FORMULA_ANN}" POINT-SIZE="9">'
                       f'= {fn}(row)</FONT>')
            elif formula_rule and formula_rule.get("expr"):
                expr = formula_rule["expr"]
                # cap length for readability
                if len(expr) > 30:
                    expr = expr[:27] + "..."
                ann = (f' <FONT COLOR="{C_FORMULA_ANN}" POINT-SIZE="9">'
                       f'= {_html_escape(expr)}</FONT>')
            elif (agg_rule := next((r for r in rules if r["type"] in ("sum", "count")
                                    and r["derive"] == full_col), None)):     # 1.7: sum / count reminder
                src_name = agg_rule["source"]
                expr = (f'sum({src_name})' if agg_rule["type"] == "sum" else f'count({src_name})')
                if len(expr) > 30:
                    expr = expr[:27] + "..."
                ann = (f' <FONT COLOR="{C_FORMULA_ANN}" POINT-SIZE="9">'
                       f'= {_html_escape(expr)}</FONT>')
            elif full_col in intra_formula:
                deps = intra_formula[full_col][:3]
                deps_str = ", ".join(deps)
                ann = (f' <FONT COLOR="{C_FORMULA_ANN}" POINT-SIZE="9">'
                       f'= f({deps_str})</FONT>')

            # input col feed annotation in right port cell: "→ amount (2)"
            feed_ann = ""
            if full_col in feeds_map:
                targets = feeds_map[full_col]
                feed_ann = "  ".join(f"&#8594;{dst}({seq_r})"
                                     for seq_r, dst in targets)

            col_rows += (
                f'<TR>'
                f'<TD PORT="{port_w}" WIDTH="6" HEIGHT="18" BGCOLOR="{C_PORT_FILL}"> </TD>'
                f'<TD PORT="{port}" ALIGN="LEFT" BGCOLOR="{row_fill}" CELLPADDING="3">'
                f'<FONT COLOR="{C_COL_FONT}"> {c} </FONT>{ann}</TD>'
                f'<TD PORT="{port_e}" WIDTH="6" HEIGHT="18" BGCOLOR="{C_PORT_FILL}"> </TD>'
                f'</TR>'
            )

        if not cols:
            col_rows += (f'<TR><TD></TD>'
                         f'<TD BGCOLOR="{C_COL_FILL}"><FONT COLOR="{C_COL_FONT}">  </FONT></TD>'
                         f'<TD></TD></TR>')

        label = (f'<<TABLE BORDER="{border_width}" CELLBORDER="0" CELLSPACING="0" '
                 f'COLOR="{border_color}">{col_rows}</TABLE>>')
        w(f'  {table} [label={label}, group=tables]')   # 1.6: group keeps the tables in one straight column

    # ── rank hints ────────────────────────────────────────────────────────────
    w('  // ── rank groupings ────────────────────────────────────────────────')
    if trigger_table:
        rank_groups[ranks.get(trigger_table, 0)].append('TRIGGER')
    first_event = None
    if event_rules:   # 1.6: the event column starts beside the table of its first event, to its right
        first_event = event_rules[0]
        first_sink = 'evt_' + re.sub(r'[^A-Za-z0-9_]', '_', first_event['calling'].split('.')[-1])
        if first_event['on'] in ranks:
            rank_groups[ranks[first_event['on']]].append(first_sink)

    max_rank = max(rank_groups.keys()) if rank_groups else 0
    for rank_level in sorted(rank_groups.keys()):
        members = rank_groups[rank_level]
        # TB layout: rank=min = top, rank=max = bottom.
        # Parents (rank 0) → top (min), deepest children/trigger → bottom (max).
        if rank_level == 0:
            kw = "min"        # parents at top
        elif rank_level == max_rank:
            kw = "max"        # trigger/children at bottom
        else:
            kw = "same"
        w(f'  {{ rank={kw}; {"; ".join(members)} }}')

    w('')

    # ── FK lines — very faint, passive (constraint=false) ─────────────────────
    if visible_fks:
        w('  // ── FK relationships ───────────────────────────────────────────')
        for (child, child_col, parent, parent_col) in visible_fks:
            w(f'  {child} -> {parent} [color="{C_FK}", style=solid, '
              f'arrowhead=none, arrowtail=crow, dir=both, '
              f'penwidth=0.7, constraint=false, weight=1]')
        w('')

    # ── trigger edge ──────────────────────────────────────────────────────────
    if trigger_table:
        w('  // ── trigger edge ──────────────────────────────────────────────')
        w(f'  TRIGGER -> {trigger_table} [color="{C_TRIGGER_BORD}", '
          f'style=bold, arrowhead=vee, penwidth=2, weight=10]')
        w('')

    # ── logic edges — number only on arrow, description in legend ─────────────
    w('  // ── logic edges ────────────────────────────────────────────────────')

    # Track intra-arc count per table so post-processor can stagger bulge distances
    intra_arc_index = defaultdict(int)   # table -> count of arcs emitted so far

    for seq, r in enumerate(chain_rules, 1):
        t = r["type"]

        if t == "copy":
            # LEFT side (_w): parent→child, hierarchy flow
            src_t  = _cls(r["source"])
            src_pw = _port(r["source"]) + "_w"
            dst_t  = _cls(r["derive"])
            dst_pw = _port(r["derive"]) + "_w"
            w(f'  {src_t}:{src_pw} -> {dst_t}:{dst_pw} '
              f'[label="{seq}", color="{C_FLOW}", fontcolor="{C_FLOW}", '
              f'arrowhead=vee, penwidth=1.8, weight=8]')

        elif t == "formula":
            # RIGHT side (_e): cross-table formula deps
            dst_t  = _cls(r["derive"])
            dst_pe = _port(r["derive"]) + "_e"
            derived_cols = {r2["derive"] for r2 in rules if r2["type"] in ("sum","count","formula")}
            cross_deps = [d for d in r["deps"] if _cls(d) != dst_t]
            intra_derived_deps = list(dict.fromkeys(
                d for d in r["deps"]
                if _cls(d) == dst_t and d != r["derive"] and d in derived_cols
            ))
            plain_intra = list(dict.fromkeys(
                d for d in r["deps"]
                if _cls(d) == dst_t and d != r["derive"] and d not in derived_cols
            ))
            intra_plain_single = [plain_intra[-1]] if plain_intra else []
            for dep in cross_deps:
                dep_t  = _cls(dep)
                dep_pe = _port(dep) + "_e"
                w(f'  {dep_t}:{dep_pe} -> {dst_t}:{dst_pe} '
                  f'[label="{seq}", color="{C_FLOW_LIGHT}", fontcolor="{C_FLOW_LIGHT}", '
                  f'arrowhead=vee, penwidth=1.5, style=dashed, weight=8]')
            # Derived and plain intra-table arcs:
            # Graphviz silently drops self-loop edges with constraint=false on spline layouts.
            # Instead we record them for the SVG post-processor to inject directly.
            # Format: "INTRA:<table>:<src_col>:<dst_col>:<seq>:<arc_idx>"
            if intra_derived_deps:
                dep     = intra_derived_deps[0]
                src_col = _col(dep)
                dst_col = _col(r["derive"])
                arc_idx = intra_arc_index[dst_t]
                intra_arc_index[dst_t] += 1
                w(f'  // INTRA:{dst_t}:{src_col}:{dst_col}:{seq}:{arc_idx}')

            if intra_plain_single:
                dep     = intra_plain_single[0]
                src_col = _col(dep)
                dst_col = _col(r["derive"])
                arc_idx = intra_arc_index[dst_t]
                intra_arc_index[dst_t] += 1
                w(f'  // INTRA:{dst_t}:{src_col}:{dst_col}:{seq}:{arc_idx}')

        elif t == "sum":
            # LEFT side (_w): child→parent, upward aggregation
            src_t  = _cls(r["source"])
            src_pw = _port(r["source"]) + "_w"
            dst_t  = _cls(r["derive"])
            dst_pw = _port(r["derive"]) + "_w"
            w(f'  {src_t}:{src_pw} -> {dst_t}:{dst_pw} '
              f'[label="{seq}", color="{C_FLOW}", fontcolor="{C_FLOW}", '
              f'arrowhead=vee, penwidth=2, style=dashed, weight=8]')

        elif t == "count":
            # LEFT side (_w): child table → parent _w, upward aggregation
            dst_t  = _cls(r["derive"])
            dst_pw = _port(r["derive"]) + "_w"
            src_t  = r["source"]
            w(f'  {src_t} -> {dst_t}:{dst_pw} '
              f'[label="{seq}", color="{C_FLOW}", fontcolor="{C_FLOW}", '
              f'arrowhead=vee, penwidth=2, style=dashed, weight=8, tailport=w]')

    # ── event nodes — clustered on right ──────────────────────────────────────
    if event_rules:
        w('')
        w('  // ── events (right cluster) ─────────────────────────────────────')
        w('  subgraph cluster_events {')
        w(f'    style=invis')   # invisible cluster border — just controls placement
        for r in event_rules:
            fn   = re.sub(r'[^A-Za-z0-9_]', '_', r['calling'].split('.')[-1])
            sink = 'evt_' + fn
            kind = (r['kind'].replace('after_flush_row_event', 'after_flush')
                             .replace('commit_row_event', 'commit')
                             .replace('early_row_event', 'early')
                             .replace('row_event', 'row'))
            w(f'    {sink} [label=<<TABLE BORDER="1" CELLBORDER="0" CELLPADDING="4" '
              f'BGCOLOR="{C_TRIGGER_FILL}" COLOR="{C_TRIGGER_BORD}">'
              f'<TR><TD><FONT COLOR="{C_EVENT}" POINT-SIZE="10">&#9889; {fn}</FONT>'
              f'<BR/><FONT COLOR="{C_EVENT}" POINT-SIZE="8">{r["on"]} {"Allocate" if kind == "allocate" else kind + " event"}</FONT>'   # 1.6: replaces the edge
              f'</TD></TR></TABLE>>, shape=plaintext]')
        sinks = list(dict.fromkeys('evt_' + re.sub(r'[^A-Za-z0-9_]', '_', r['calling'].split('.')[-1])
                                   for r in event_rules))
        for upper, lower in zip(sinks, sinks[1:]):   # 1.6: stack the events in a column, not a wide row
            w(f'    {upper} -> {lower} [style=invis, weight=2]')
        w('  }')
        if event_rules[0]['on'] in involved_tables:   # 1.6: keeps the column to the right of the tables
            w(f'  {event_rules[0]["on"]} -> {sinks[0]} [style=invis, weight=1]')
        for r in event_rules:
            fn   = re.sub(r'[^A-Za-z0-9_]', '_', r['calling'].split('.')[-1])
            sink = 'evt_' + fn
            kind = (r['kind'].replace('after_flush_row_event', 'after_flush')
                             .replace('commit_row_event', 'commit')
                             .replace('early_row_event', 'early')
                             .replace('row_event', 'row'))
            # 1.6: no edge from the table to its event (the event box names its table and kind): those edges
            # crossed every other line. Only what the event inserts is drawn.
            for inserted in r.get("inserts", []):   # 1.6: what the event creates (eg allocation rows)
                if inserted in involved_tables:
                    w(f'  {sink} -> {inserted} '
                      f'[label="inserts", color="{C_EVENT}", style=bold, '
                      f'arrowhead=vee, penwidth=1.4, fontcolor="{C_EVENT}", constraint=false]')

    # Legend removed — rule summary is in logic_flow_*.md instead

    w('}')
    return "\n".join(lines)


# ── Logic flow markdown builder ───────────────────────────────────────────────

def build_logic_flow_md(rules, files, project_name, svg_path, ranks,
                        requirement=None, svg_rel=None):
    """
    Build logic_flow_<project>[_<req>].md — a human-readable summary of the rule chain.

    Content:
      - Inline SVG diagram
      - Numbered rule summary (one line per rule)
        * Simple rules: natural expression  e.g. "balance = sum(amount_total where unshipped)"
        * calling= rules: func_name + first docstring line (or mechanical fallback)
      - Generation timestamp
    """
    from datetime import datetime

    import ast as _ast

    # Build a src lookup: func_name -> src text (for docstring scanning)
    # Also collect module-level docstrings as the NL requirements
    src_by_func = {}
    nl_specs = []   # list of (filename, docstring)
    for path, rel in files:
        src = _logic_src(path)
        for m in re.finditer(r'def\s+(\w+)\s*\(', src):
            src_by_func[m.group(1)] = src
        try:
            tree = _ast.parse(src)
            doc  = _ast.get_docstring(tree)
            if doc and doc.strip():
                nl_specs.append((path.stem, doc.strip()))
        except SyntaxError:
            pass

    # Causal ordering same as diagram
    sums_counts = [r for r in rules if r["type"] in ("sum","count")]
    sums_counts.sort(key=lambda r: -ranks.get(_cls(r["source"]), 0))
    chain = (
        [r for r in rules if r["type"] == "copy"] +
        [r for r in rules if r["type"] == "formula"] +
        sums_counts
    )
    events      = [r for r in rules if r["type"] == "event"]
    constraints = [r for r in rules if r["type"] == "constraint"]

    def short(dotted):
        parts = dotted.split('.')
        return parts[-1] if len(parts) > 1 else dotted

    def where_str(r):
        """Abbreviate where= clause for sum/count."""
        wc = r.get("where_cols", [])
        if wc:
            return f" where {', '.join(wc)}"
        return ""

    lines = []
    seq = 0

    for r in chain:
        seq += 1
        t = r["type"]
        if t == "copy":
            lines.append(f"{seq}. `{short(r['derive'])} = copy({short(r['source'])})`")
        elif t == "formula":
            calling = r.get("calling", "")
            expr    = r.get("expr", "")
            set_on  = f" set on {r['when']}" if r.get("when") else ""   # 1.8
            if calling:
                fn = calling.split(".")[-1]
                doc = _scan_function_docstring(src_by_func.get(fn, ""), fn)
                if not doc:
                    # mechanical fallback: list the key deps
                    deps = list(dict.fromkeys(short(d) for d in r["deps"]))[:4]
                    doc = f"derives {short(r['derive'])} from {', '.join(deps)}"
                lines.append(f"{seq}. `{short(r['derive'])} = {fn}(row){set_on}` — {doc}")
            elif expr:
                lines.append(f"{seq}. `{short(r['derive'])} = {expr}{set_on}`")
            else:
                deps = list(dict.fromkeys(short(d) for d in r["deps"]))[:3]
                lines.append(f"{seq}. `{short(r['derive'])} = f({', '.join(deps)})`")
        elif t == "sum":
            lines.append(f"{seq}. `{short(r['derive'])} = sum({short(r['source'])}{where_str(r)})`")
        elif t == "count":
            lines.append(f"{seq}. `{short(r['derive'])} = count({r['source']}{where_str(r)})`")

    for r in constraints:
        seq += 1
        lines.append(f"{seq}. constraint: `{r['entity']}`")

    for r in events:
        seq += 1
        fn   = r['calling'].split('.')[-1]
        kind = r['kind'].replace('_row_event','').replace('after_flush','after_flush')
        doc  = _scan_function_docstring(src_by_func.get(fn, ""), fn)
        suffix = f" — {doc}" if doc else ""
        lines.append(f"{seq}. `{r['on']}` → `{fn}` ({kind}){suffix}")

    # Assemble markdown
    title = f"Logic Flow — {project_name}"
    if requirement:
        title += f" [{requirement}]"

    svg_name = svg_rel if svg_rel else svg_path.name
    rule_block = "\n".join(lines) if lines else "_No rules found._"

    scope_note = ""
    if requirement:
        scope_note = f"\n> Scoped to requirement: **{requirement}**\n"

    # NL requirements section — one block per file that has a module docstring
    req_section = ""
    if nl_specs:
        parts = []
        for stem, doc in nl_specs:
            # skip generic/template files
            if "use_case" in stem or "declare_logic" in stem:
                continue
            parts.append(f"```\n{doc}\n```")
        if parts:
            req_section = "## Requirements\n\n" + "\n\n".join(parts) + "\n\n"

    rule_html = rule_block.replace("\n", "<br>\n")

    md = f"""# {title}
{scope_note}
<table>
<tr valign="top">
<td width="65%">

![logic flow]({svg_name})

</td>
<td width="35%">

### Rules

{rule_html}

</td>
</tr>
</table>

{req_section}---
_Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}_
"""
    return md


# ── SVG post-processor ────────────────────────────────────────────────────────

def _postprocess_svg(svg_path: Path, dot_path: Path = None):
    """
    Three fixes applied to the rendered SVG:

    1. Feed-annotation text ("→col(n)") — move outside node right edge.
       Graphviz renders HTML table cell content inside the bounding box; we
       shift these small labels just past the right border.

    2. Intra-table arcs (sentinel colour #445544) — replace the big Graphviz
       self-loop path with a tight bezier that curves within the node, going

    3. Viewbox crop — recompute viewBox/width/height from the actual drawn
       element bounds so excess Graphviz pad whitespace is eliminated.
       from the source row's right edge up to the dest row's right edge.
    """
    import xml.etree.ElementTree as ET
    import re as _re

    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')

    tree  = ET.parse(svg_path)
    root  = tree.getroot()
    SVG   = 'http://www.w3.org/2000/svg'
    INTRA = '#445544'

    # ── helper: bounding box of a node <g> from its polygons ─────────────────
    def node_bbox(g):
        xs, ys = [], []
        for poly in g.iter(f'{{{SVG}}}polygon'):
            for pair in poly.get('points', '').split():
                try:
                    x, y = pair.split(',')
                    xs.append(float(x)); ys.append(float(y))
                except ValueError:
                    pass
        if not xs:
            return None
        return min(xs), max(xs), min(ys), max(ys)   # x_min, x_max, y_min, y_max

    # ── collect node bboxes keyed by their title text ─────────────────────────
    node_boxes = {}   # table_name -> (x_min, x_max, y_min, y_max)
    for g in root.iter(f'{{{SVG}}}g'):
        if g.get('class') != 'node':
            continue
        bb = node_bbox(g)
        if bb is None:
            continue
        # first bold text is the table header
        for t in g.iter(f'{{{SVG}}}text'):
            txt = (t.text or '').strip()
            if txt:
                node_boxes[txt] = bb
                break

    # ── helper: row centre-y for a text label within a node ──────────────────
    def row_y_in_node(g, col_name):
        """Return the centre y of the row whose label matches col_name."""
        for t in g.iter(f'{{{SVG}}}text'):
            if (t.text or '').strip() == col_name:
                return float(t.get('y', 0))
        return None

    # ── build map: (src_col, dst_col) -> (src_y, dst_y, right_x) per node ─────
    # We need this to replace intra-arc paths.
    # We'll populate it lazily from the edge <title> elements.

    # ── 1. Move feed-annotation text outside node ─────────────────────────────
    moved_text = 0
    for g in root.iter(f'{{{SVG}}}g'):
        if g.get('class') != 'node':
            continue
        bb = node_bbox(g)
        if bb is None:
            continue
        x_min, x_max, y_min, y_max = bb
        for text_el in list(g.iter(f'{{{SVG}}}text')):
            full = (text_el.text or '') + ''.join((c.text or '') for c in text_el)
            if '→' not in full:
                continue
            text_el.set('x', str(round(x_max + 6, 2)))
            text_el.set('text-anchor', 'start')
            moved_text += 1

    # ── 2. Inject intra-table arcs directly into SVG ─────────────────────────
    # Graphviz silently drops self-loop edges with constraint=false on spline layouts.
    # We read INTRA directives from the .dot comments and inject SVG paths directly.

    # Build node geometry: table_name -> (right_x, {col_name -> mid_y})
    node_geom = {}
    for ng in root.iter(f'{{{SVG}}}g'):
        if ng.get('class') != 'node':
            continue
        tname = None
        for t in ng.iter(f'{{{SVG}}}text'):
            txt = (t.text or '').strip()
            if txt and not txt.startswith('=') and not txt.startswith('→'):
                tname = txt
                break
        if not tname:
            continue
        bb = node_bbox(ng)
        if not bb:
            continue
        right_x = bb[1]
        col_y = {}
        for t in ng.iter(f'{{{SVG}}}text'):
            txt = (t.text or '').strip()
            if txt and txt != tname and not txt.startswith('=') and not txt.startswith('→') and '.' not in txt:
                try:
                    col_y[txt] = float(t.get('y', 0))
                except ValueError:
                    pass
        node_geom[tname] = (right_x, col_y)

    # Parse INTRA directives from dot source
    intra_directives = []
    if dot_path and dot_path.exists():
        for line in dot_path.read_text(encoding='utf-8').splitlines():
            m = _re.match(r'\s*//\s*INTRA:(\w+):(\w+):(\w+):(\d+):(\d+)', line)
            if m:
                intra_directives.append((
                    m.group(1), m.group(2), m.group(3),
                    int(m.group(4)), int(m.group(5))
                ))

    # Find SVG graph group to inject into
    graph_g = next(
        (g for g in root.iter(f'{{{SVG}}}g') if g.get('class') == 'graph'),
        root
    )

    tightened = 0
    max_intra_x = 0.0   # track rightmost extent reached by injected arcs + labels
    for (table, src_col, dst_col, seq, arc_idx) in intra_directives:
        if table not in node_geom:
            continue
        right_x, col_y = node_geom[table]
        if src_col not in col_y or dst_col not in col_y:
            continue

        src_y = col_y[src_col]
        dst_y = col_y[dst_col]
        # dst (derived col) should be higher on screen = smaller y value

        base_x = right_x
        bulge  = 22 + arc_idx * 24   # stagger: 22, 46, 70 ... wider fan
        mid_y  = (src_y + dst_y) / 2

        d = (f'M{base_x},{src_y} '
             f'C{base_x+bulge},{src_y} '
             f'{base_x+bulge},{dst_y} '
             f'{base_x},{dst_y}')

        path_el = ET.SubElement(graph_g, f'{{{SVG}}}path')
        path_el.set('d', d)
        path_el.set('stroke', INTRA)
        path_el.set('stroke-width', '1.2')
        path_el.set('fill', 'none')

        s = 4
        poly_el = ET.SubElement(graph_g, f'{{{SVG}}}polygon')
        poly_el.set('points', f'{base_x},{dst_y} {base_x+s},{dst_y-s} {base_x+s},{dst_y+s}')
        poly_el.set('stroke', INTRA)
        poly_el.set('fill', INTRA)

        label_x = base_x + bulge + 3
        text_el = ET.SubElement(graph_g, f'{{{SVG}}}text')
        text_el.set('x', str(round(label_x, 1)))
        text_el.set('y', str(round(mid_y + 4, 1)))
        text_el.set('font-family', 'Helvetica,sans-Serif')
        text_el.set('font-size', '10')
        text_el.set('fill', INTRA)
        text_el.text = str(seq)

        # reserve room for the label text (~7pt per digit, generous for 1-2 digit seq numbers)
        max_intra_x = max(max_intra_x, label_x + 7 * len(str(seq)))

        tightened += 1

    # ── crop viewBox to remove Graphviz pad whitespace ────────────────────────

    # Graphviz pad=0.4in = 28.8pt on every side.  Crop it down to a small border
    # by shrinking the viewBox inward and reducing width/height to match.
    # We work in Graphviz's own coordinate system (no transform manipulation needed).
    try:
        orig_w = float(root.get('width',  '0').replace('pt',''))
        orig_h = float(root.get('height', '0').replace('pt',''))
        vb     = root.get('viewBox', '').split()
        if len(vb) == 4 and orig_w > 0 and orig_h > 0:
            vx, vy, vw, vh = float(vb[0]), float(vb[1]), float(vb[2]), float(vb[3])
            KEEP = 10.0   # pt border to keep on each side (was 28.8)
            TRIM = 28.8 - KEEP   # how much to trim per side
            new_vx = vx + TRIM
            new_vy = vy + TRIM
            new_vw = vw - 2 * TRIM
            new_vh = vh - 2 * TRIM
            # Injected intra-table arcs (and their labels) can extend past graphviz's
            # own right edge, since graphviz never laid them out — widen the canvas
            # to cover them instead of letting the crop clip them off.
            if max_intra_x > 0:
                needed_w = (max_intra_x - vx) + KEEP
                new_vw = max(new_vw, needed_w)
            if new_vw > 0 and new_vh > 0:
                root.set('viewBox', f'{new_vx:.2f} {new_vy:.2f} {new_vw:.2f} {new_vh:.2f}')
                root.set('width',  f'{new_vw:.0f}pt')
                root.set('height', f'{new_vh:.0f}pt')
    except (ValueError, AttributeError):
        pass

    tree.write(svg_path, encoding='unicode', xml_declaration=False)

    return moved_text, tightened


def _requirement_dir(project_dir: Path, requirement: str, files: list) -> Path:
    """ the folder that holds this requirement's requirements.md (1.9): requirements mirror the logic path, process
        included (logic_discovery/order_to_cash/place_order/check_credit.py -> docs/requirements/order_to_cash/place_order/,
        logic_discovery/order_to_cash/order_payment.py -> docs/requirements/order_to_cash/order_payment/).
        Without such a folder (older projects): docs/requirements/<requirement>/, as before. """
    req_root = project_dir / "docs" / "requirements"
    if len(files) == 1:
        rel = Path(files[0][1])
        parts = rel.parts
        if "logic_discovery" in parts:
            parents = Path(*parts[parts.index("logic_discovery") + 1:-1]) if len(parts) > parts.index("logic_discovery") + 2 else Path()
            for candidate in (req_root / parents / rel.stem, req_root / parents):
                if candidate != req_root and (candidate / "requirements.md").is_file():
                    return candidate
    return req_root / requirement


# ── main ──────────────────────────────────────────────────────────────────────

def generate(project_name: str, requirement: str = None, manager_root: Path = None):
    if manager_root is None:
        manager_root = Path.cwd()

    project_dir = manager_root / project_name
    if not project_dir.exists():
        print(f"ERROR: project not found: {project_dir}")
        sys.exit(1)

    fk_edges, fk_parents = parse_dbml(project_dir)
    subtypes = parse_admin_subtypes(project_dir)
    files = find_logic_files(project_dir, requirement)
    if not files:
        print(f"No logic files found matching '{requirement}'")
        sys.exit(0)

    rules = parse_rules(files)
    if not rules:
        print("No rules found.")
        sys.exit(0)

    dot_src = build_dot(rules, project_name, fk_edges, fk_parents, req_label=requirement, subtypes=subtypes)

    # ── output layout ──────────────────────────────────────────────────────────
    # Scoped:  docs/requirements/<requirement>/
    #            logic_flow_<requirement>.md        ← human-readable summary
    #            logic_diagrams/
    #              logic_diagram_<requirement>.svg
    #              logic_diagram_<requirement>.dot
    #
    # Full:    docs/requirements/
    #            logic_flow_<project>.md
    #            logic_diagrams/
    #              logic_diagram.svg
    #              logic_diagram.dot
    req_dir = project_dir / "docs" / "requirements"
    if requirement:
        req_dir = _requirement_dir(project_dir, requirement, files)
    diag_dir = req_dir / "logic_diagrams"
    diag_dir.mkdir(parents=True, exist_ok=True)

    suffix   = f"_{requirement}" if requirement else ""
    dot_path = diag_dir / f"logic_diagram{suffix}.dot"
    svg_path = diag_dir / f"logic_diagram{suffix}.svg"

    dot_path.write_text(dot_src, encoding="utf-8")

    result = subprocess.run(
        ["dot", "-Tsvg", str(dot_path), "-o", str(svg_path)],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"ERROR running dot:\n{result.stderr}")
        sys.exit(1)

    moved_text, tightened = _postprocess_svg(svg_path, dot_path)
    if moved_text or tightened:
        print(f"   (post-processed: {moved_text} feed labels moved, {tightened} arcs tightened)")

    # ── generate logic_flow md ────────────────────────────────────────────────
    involved_tables = tables_in_rules(rules)
    ranks = topo_rank(involved_tables, fk_parents, all_fk_parents=fk_parents)

    project_basename = Path(project_name).name   # strip any subdirectory prefix (e.g. "samples/data_modeling/demo_emp_types")
    flow_name = f"logic_flow_{requirement}.md" if requirement else f"logic_flow_{project_basename}.md"
    flow_path = req_dir / flow_name
    # SVG ref is relative from flow_path to svg_path
    svg_rel   = f"logic_diagrams/{svg_path.name}"
    flow_md = build_logic_flow_md(rules, files, project_name, svg_path,
                                   ranks, requirement=requirement,
                                   svg_rel=svg_rel)
    flow_path.write_text(flow_md, encoding="utf-8")
    print(f"   logic flow → {flow_path.relative_to(project_dir)}")

    print(f"✅  {svg_path}")
    print(f"   {len(rules)} rules across {len(files)} file(s)"
          + (f"  [filter: {requirement}]" if requirement else ""))
    return svg_path


def generate_each(project_name: str, manager_root: Path = None):
    """One scoped diagram per logic file (use case): generate() once per file stem.

    Skips system/ files and declare_logic.py, and carries on past a file with no rules
    (generate() exits in that case - caught here so one empty file doesn't end the run).
    """
    if manager_root is None:
        manager_root = Path.cwd()
    project_dir = manager_root / project_name
    if not project_dir.exists():
        print(f"ERROR: project not found: {project_dir}")
        sys.exit(1)
    stems = []
    for py, rel in find_logic_files(project_dir, None):
        if "/system/" in rel.replace("\\", "/") or py.name == "declare_logic.py":
            continue
        if py.stem not in stems:
            stems.append(py.stem)
    if not stems:
        print("No logic files found under logic/logic_discovery/")
        return []
    done = []
    for stem in stems:
        print(f"\n── {stem}")
        try:
            generate(project_name, stem, manager_root)
            done.append((stem, "diagram written"))
        except SystemExit:
            done.append((stem, "skipped - no rules"))
    print("\nSummary:")
    for stem, outcome in done:
        print(f"  {stem}: {outcome}")
    return done


if __name__ == "__main__":
    project_dir = Path(__file__).resolve().parents[2]       # <project>/docs/generators/logic_diagram_gv.py
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print("Usage: python docs/generators/logic_diagram_gv.py [<requirement> | --each]")
        sys.exit(0)
    if "--each" in args:
        generate_each(project_dir.name, manager_root=project_dir.parent)
    else:
        generate(project_dir.name, args[0] if args else None, manager_root=project_dir.parent)
