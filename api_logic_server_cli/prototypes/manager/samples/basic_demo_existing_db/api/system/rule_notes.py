"""
Adds what the rules say to admin.yaml, as it is sent to the Admin App (see ui/admin/admin_loader.py):

    - name: Balance
      info: "derived as sum(Order.AmountTotal where ShippedDate is None)"     each derived column: shown as a tip
      readonly: true                                                          sums, counts and most formulas: see below
      show_when: "isInserting == false"                                       hidden while adding a row: a rule or the database sets it
    - name: Dues
      show_when: 'record["EmployeeType"] == "Hourly" || record["Dues"] != null'      columns that are for one type only

readonly: the engine ignores a change to a sum, a count or a formula, so the app does not offer one.  Still open, as in the engine:
a formula that reads its own column (row.language or 'en'), a formula with a when_condition, and a copy (once the row is added).

Keys that the database generates are hidden while adding, too.  If you supply such a key yourself: show_when: ''

The one for Dues comes from a constraint, such as:  row.EmployeeType == 'Hourly' or row.Dues is None
A value that should not be there is still shown (the != null), so that people can see it, and clear it.

It reads the running rules, so it cannot be out of date.  Nothing is saved: ui/admin/admin.yaml is not changed.
An info, readonly or show_when in admin.yaml wins, even an empty one (info: '').
To see what the app gets: http://localhost:5656/ui/admin/admin.yaml (the lines added here end with "# from the rules")

admin.yaml is sent before anyone signs in, so these notes are public, as the table and column names already are.
To turn them off: APILOGICPROJECT_ADMIN_RULE_NOTES = false (config/default.env)
"""
import ast
import functools
import json
import logging
import os
import re
import sys
from pathlib import Path

import safrs
import sqlalchemy
import yaml
import logic_bank.logic_bank      # first: LogicBank's modules import each other, and fail if a rule type is loaded before it
from logic_bank.rule_bank import rule_bank_withdraw
from logic_bank.rule_bank.rule_bank import RuleBank
from logic_bank.rule_type.constraint import AbstractConstraint
from logic_bank.rule_type.copy import Copy
from logic_bank.rule_type.count import Count
from logic_bank.rule_type.formula import Formula
from logic_bank.rule_type.sum import Sum

app_logger = logging.getLogger(__name__)

MAX_NOTE = 240


class _WithoutRow(ast.NodeTransformer):
    """ row.ShippedDate -> ShippedDate, models.SysConfig -> SysConfig, logic_row.is_inserted() -> is_inserted() """
    def __init__(self, row_name: str):
        self.dropped = (row_name, "models", "logic_row")

    def visit_Attribute(self, node):
        self.generic_visit(node)
        if isinstance(node.value, ast.Name) and node.value.id in self.dropped:
            return ast.Name(id=node.attr, ctx=ast.Load())
        return node


@functools.lru_cache(maxsize=None)
def _parsed(file_name: str):
    return ast.parse(Path(file_name).read_text(encoding="utf-8"))


def _expression(value) -> str:
    """ the text of a condition or formula - a lambda, a string or a function.  None if there is no source to read """
    if isinstance(value, str):
        return _shown(ast.parse(value.strip(), mode="eval").body, "row")
    if not callable(value):
        return None
    code = getattr(value, "__code__", None)
    if code is None or code.co_name != "<lambda>":
        return _one_line_function(code) or getattr(value, "__name__", None)
    found = _lambda(code)
    if found is None:
        return None
    args = found.args.args
    return _shown(found.body, args[0].arg if args else "row")


def _lambda(code):
    """ the lambda this code was compiled from, or None if that is not certain """
    found = [each for each in ast.walk(_parsed(code.co_filename))
             if isinstance(each, ast.Lambda) and each.lineno == code.co_firstlineno]
    if len(found) > 1:      # several on one line, eg where= and when_condition=: the one that compiles to the same code
        def same(each):
            made = eval(compile(ast.Expression(each), "same", "eval"), {}).__code__
            return (made.co_code, made.co_names, made.co_consts) == (code.co_code, code.co_names, code.co_consts)
        found = [each for each in found if not each.args.defaults and not each.args.kw_defaults and same(each)]
    if not found or len({ast.dump(each) for each in found}) > 1:
        return None
    return found[0]


def _function(code):
    """ the function this code was compiled from, or None """
    found = [each for each in ast.walk(_parsed(code.co_filename)) if isinstance(each, ast.FunctionDef)
             and each.name == code.co_name and code.co_firstlineno in (each.lineno, *(it.lineno for it in each.decorator_list))] if code else []
    return found[0] if len(found) == 1 and found[0].args.args else None


def _one_line_function(code) -> str:
    """ what a function returns, if that is all it does: return X, or result = X, return result """
    function = _function(code)
    if function is None:
        return None
    body = function.body[1:] if ast.get_docstring(function) else function.body
    if not body or not isinstance(body[-1], ast.Return) or body[-1].value is None:
        return None
    result = body[-1].value
    if len(body) == 2 and isinstance(body[0], ast.Assign) and isinstance(result, ast.Name) \
            and [getattr(each, "id", None) for each in body[0].targets] == [result.id]:
        result = body[0].value
    elif len(body) != 1:
        return None
    return _shown(result, function.args.args[0].arg)


def _shown(node, row_name: str) -> str:
    return re.sub(r"\s+", " ", ast.unparse(_WithoutRow(row_name).visit(ast.parse(ast.unparse(node), mode="eval").body)))


def _describe(rule) -> str:
    def condition(word: str, value) -> str:
        if value is None or value == "":
            return ""
        try:
            text = _expression(value)
        except (OSError, SyntaxError, ValueError):
            text = None
        return f" {word} {text or '(see the rule)'}"

    if isinstance(rule, Sum):
        return f"sum({rule._child_class}.{rule._child_summed_field}{condition('where', rule._where)})"
    if isinstance(rule, Count):
        return f"count({rule._child_class}{condition('where', rule._where)})"
    if isinstance(rule, Copy):
        return f"copy({rule._parent_class_name}.{rule._from_column})"
    if rule._function is not None:
        try:
            simple = _one_line_function(getattr(rule._function, "__code__", None))
        except (OSError, SyntaxError, ValueError):
            simple = None
        doc = (getattr(rule._function, "__doc__", None) or "").strip().split("\n")[0].strip()
        text = simple or f"{rule._function.__name__}()" + (f": {doc}" if doc else "")
    else:
        text = condition("", rule._as_exp or rule._as_expression).strip()
    return text + condition("when", rule._when_condition)


def _column(node, row_name: str) -> str:
    return node.attr if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == row_name else None


def _type_test(node, row_name: str):
    """ row.type == 'hourly', or row.type in ('hourly', 'temporary') -> ("type", ["hourly", ...]) """
    if not isinstance(node, ast.Compare) or len(node.ops) != 1 or not _column(node.left, row_name):
        return None
    right = node.comparators[0]
    values = [right] if isinstance(node.ops[0], ast.Eq) else right.elts if isinstance(node.ops[0], ast.In) and hasattr(right, "elts") else []
    if not values or not all(isinstance(each, ast.Constant) and isinstance(each.value, (str, int)) for each in values):
        return None
    return _column(node.left, row_name), [each.value for each in values]


def _must_be_empty(node, row_name: str):
    """ row.Dues is None, row.order_count == 0, or several with "and" -> {"Dues": "null", "order_count": "0"}.  None: anything else """
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And):
        parts = [_must_be_empty(each, row_name) for each in node.values]
        return None if None in parts else {name: empty for part in parts for name, empty in part.items()}
    if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.comparators[0], ast.Constant):
        name, value = _column(node.left, row_name), node.comparators[0].value
        if name and value is None and isinstance(node.ops[0], (ast.Is, ast.Eq)):
            return {name: "null"}
        if name and type(value) in (int, float) and value == 0 and isinstance(node.ops[0], ast.Eq):
            return {name: "0"}
    return None


def _for_one_type(constraint):
    """ row.type == 'hourly' or row.Dues is None -> ("type", ["hourly"], {"Dues": "null"}).  Any other form: None, so nothing is hidden """
    code = getattr(constraint._as_condition, "__code__", None)
    if constraint._when_condition is not None or code is None:
        return None
    found = _lambda(code)
    if found is None or not found.args.args or not isinstance(found.body, ast.BoolOp) or not isinstance(found.body.op, ast.Or):
        return None
    row_name = found.args.args[0].arg
    tests, empties = [], []
    for each in found.body.values:
        empty = _must_be_empty(each, row_name)           # first: row.order_count == 0 looks like a type test, too
        test = None if empty else _type_test(each, row_name)
        (tests if test else empties).append(test or empty)
    if not tests or len(empties) != 1 or not empties[0] or len({name for name, _ in tests}) != 1 or tests[0][0] in empties[0]:
        return None
    return tests[0][0], [value for _, values in tests for value in values], empties[0]


def _inputs(rule) -> set:
    """ the columns of its own row that a formula reads """
    value = rule._function or rule._as_expression
    code = getattr(value, "__code__", None)
    node = None if code is None else _lambda(code) if code.co_name == "<lambda>" else _function(code)
    if node is None or not node.args.args:
        return set()
    return {name for name in (_column(each, node.args.args[0].arg) for each in ast.walk(node)) if name}


def _add_types(rules: list, notes: dict):
    """ sets note["types"] = {type column: [values]}, and note["empty"] on the columns people enter, for one table """
    columns, relationships = set(), {}
    for each in rules:
        on_class = getattr(each, "_decl_meta", None)
        if hasattr(on_class, "__mapper__"):
            columns = {it.key for it in on_class.__mapper__.column_attrs}
            relationships = {it.key: [on_class.__mapper__.get_property_by_column(col).key for col in it.local_columns]
                             for it in on_class.__mapper__.relationships if it.direction.name == "MANYTOONE"}
    derived = {each._column for each in rules if isinstance(each, (Sum, Count, Copy, Formula))}
    empty_children = {}                                  # Order -> types, from: only commissioned employees have Orders
    for constraint in [each for each in rules if isinstance(each, AbstractConstraint)]:
        found = _for_one_type(constraint)
        if not found:
            continue
        type_column, values, empties = found
        for name, empty in empties.items():
            for column in relationships.get(name, [name]):
                note = notes.setdefault(column, {})
                types = note.setdefault("types", {})
                types[type_column] = [each for each in types.get(type_column, values) if each in values]
                if column not in derived:
                    note["empty"] = empty
                for count in rules:
                    if isinstance(count, Count) and count._column == column and not count._where:
                        empty_children[count._child_role_name] = types
    for each in rules:                                   # no children, so their sums are always 0
        if isinstance(each, (Sum, Count)) and each._child_role_name in empty_children:
            notes[each._column].setdefault("types", empty_children[each._child_role_name])
    type_columns = {name for note in notes.values() for name in note.get("types", {})}
    changed = True
    while changed:                                       # a formula that reads only one type's columns is for that type
        changed = False
        for each in rules:
            if isinstance(each, Formula) and "types" not in notes.get(each._column, {}):
                read = {column for name in _inputs(each) for column in relationships.get(name, [name])}
                read = [notes.get(name, {}).get("types") for name in read & columns - type_columns - {each._column}]
                if read and None not in read and all(types == read[0] for types in read):
                    notes[each._column]["types"] = read[0]
                    changed = True


def get_rule_notes() -> dict:
    """ {class name: {column: {"info": ..., "set_by_rule": ..., "types": ..., "empty": ...}}}, from the running rules """
    notes = {}
    for table_rules in RuleBank().orm_objects.values():
        for rule in table_rules.rules:
            if not isinstance(rule, (Sum, Count, Copy, Formula)):
                continue
            try:
                text, on_class = _describe(rule), rule._derive.class_
                names = [each.class_.__name__ for each in on_class.__mapper__.self_and_descendants]  # subtypes inherit rules
            except Exception as error:      # a note is never worth failing the app
                app_logger.warning(f"Admin App: no rule note for {getattr(rule, 'table', '')}.{getattr(rule, '_column', '')}: {error}")
                continue
            for name in names:
                note = notes.setdefault(name, {}).setdefault(rule._column, {})
                text_all = f"{note['info']}; or {text}" if "info" in note else f"derived as {text}"
                note["info"] = text_all if len(text_all) <= MAX_NOTE else text_all[:MAX_NOTE].rsplit(" ", 1)[0] + " ..."
                if isinstance(rule, Copy):               # an insert always copies, whatever was entered; later, it can be changed
                    note["set_by_rule"] = True
    for table_name, table_rules in RuleBank().orm_objects.items():
        for rule in rule_bank_withdraw.derivations_closed_to_callers(table_name):
            for name in [each for each in notes if each == table_name or rule._column in notes[each] and each in _subtypes(rule)]:
                notes[name].setdefault(rule._column, {}).update(set_by_rule=True, readonly=True)
        try:
            _add_types(table_rules.rules, notes.setdefault(table_name, {}))
        except Exception as error:
            app_logger.warning(f"Admin App: no fields by type for {table_name}: {error}")
    for name, column in _generated_keys().items():
        notes.setdefault(name, {}).setdefault(column, {})["set_by_rule"] = True
    return notes


def _subtypes(rule) -> list:
    return [each.class_.__name__ for each in rule._derive.class_.__mapper__.self_and_descendants]


def _generated_keys() -> dict:
    """ {class name: column}, for the keys that the database generates.  If it is not certain, the key is left out, so it is shown """
    found = {}
    for module in [each for name, each in list(sys.modules.items()) if name.split(".")[0] == "database"]:
        for each in list(vars(module).values()):
            mapper = getattr(each, "__mapper__", None) if isinstance(each, type) else None
            if mapper is None or each.__name__ in found:
                continue
            key = getattr(mapper.local_table, "autoincrement_column", None)      # one integer column, not a foreign key
            try:
                if key is not None and _is_generated(mapper, key):
                    found[each.__name__] = mapper.get_property_by_column(key).key
            except Exception as error:
                app_logger.warning(f"Admin App: cannot tell if the database generates {each.__name__}.{key}: {error}")
    return found


def _is_generated(mapper, key) -> bool:
    bind = safrs.DB.session.get_bind(mapper=mapper)
    table = mapper.local_table
    if bind.dialect.name == "sqlite":                    # it generates a key declared INTEGER, but not INT or BIGINT
        with bind.connect() as connection:
            declared = connection.execute(sqlalchemy.text("select type from pragma_table_info(:table) where name = :key"),
                                          {"table": table.name, "key": key.name}).scalar()
        return str(declared).upper() == "INTEGER"
    columns = sqlalchemy.inspect(bind).get_columns(table.name, schema=table.schema)
    return any(each["name"] == key.name and (each.get("identity") or each.get("autoincrement") is True) for each in columns)


def _show_when(column: str, note: dict, names: dict, for_sra: bool) -> str:
    """ names: the resource's attributes, by lower case name (the API calls the column type: Type) """
    if any(name.lower() not in names for name in note.get("types", {})):
        note = {**note, "types": {}}                     # its type is not in admin.yaml, so the app does not have it
    tests = [[f'record["{names[name.lower()]}"] == {json.dumps(value)}' for value in values] for name, values in note.get("types", {}).items()]
    if for_sra:                                          # sra reads just one comparison, of names and values with letters only
        if len(tests) == 1 and len(tests[0]) == 1 and re.fullmatch(r'record\["[a-zA-Z]+"\] == "[a-zA-Z]+"', tests[0][0]):
            return tests[0][0]
        return "isInserting == false" if note.get("set_by_rule") else None
    tests = [each[0] if len(each) == 1 else f"({' || '.join(each)})" for each in tests]
    if note.get("set_by_rule"):
        tests.insert(0, "isInserting == false")
    text = " && ".join(tests)
    return f'{text} || record["{column}"] != {note["empty"]}' if tests and "empty" in note else text or None


def _child(node, key: str):
    if isinstance(node, yaml.MappingNode):
        return next((value for name, value in node.value if name.value == key), None)
    return None


@functools.lru_cache(maxsize=8)     # one or two per project: admin.yaml, and any other apps
def _add(content: str, for_sra: bool) -> str:
    """ inserts lines, rather than parse and rewrite: the rest of the file is sent exactly as it is """
    notes = get_rule_notes()
    resources = _child(yaml.compose(content, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)), "resources")
    if not notes or not isinstance(resources, yaml.MappingNode):
        return content
    inserts = {}
    for resource_name, resource in resources.value:
        type_name = _child(resource, "type")
        columns = notes.get(type_name.value if type_name is not None else resource_name.value)
        attributes = _child(resource, "attributes")
        if not columns or not isinstance(attributes, yaml.SequenceNode):
            continue
        names = {name.value.lower(): name.value for name in (_child(each, "name") for each in attributes.value) if name is not None}
        for attribute in attributes.value:
            name = _child(attribute, "name")
            if name is None or name.value not in columns or attribute.flow_style:
                continue
            indent = " " * attribute.value[0][0].start_mark.column
            note = columns[name.value]
            found = {"info": note.get("info"), "readonly": note.get("readonly"), "show_when": _show_when(name.value, note, names, for_sra)}
            inserts[name.end_mark.line] = [f"{indent}{key}: {json.dumps(text)}  # from the rules\n" for key, text in found.items()
                                           if text and _child(attribute, key) is None]
    lines = content.splitlines(keepends=True)
    for line in sorted(inserts, reverse=True):
        if not lines[line].endswith("\n"):
            lines[line] += "\n"
        lines[line + 1:line + 1] = inserts[line]
    return "".join(lines)


def add_rule_notes(content: str, for_sra: bool = False) -> str:
    """ return admin.yaml's content, with the rules' notes.  If anything goes wrong, the content as it was """
    if os.environ.get("APILOGICPROJECT_ADMIN_RULE_NOTES", "true").strip().lower() in ("false", "0", "no", "off"):
        return content
    try:
        return _add(content, for_sra)
    except Exception as error:
        app_logger.warning(f"Admin App: rule notes not added to admin.yaml: {error}")
        return content
