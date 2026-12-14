"""Editable function definitions and source-only Python 2.7 exports."""

import ast
from hashlib import sha256
import re

from .drafts import TYPES, catalog_targets, draft_types
from .catalog import key, valid_alias


READ = {"get": ("property_name='value'", "return session.get(target, property_name)"),
        "get_region": ("", "return session.component_region(target)")}
CHECK = {"check": ("field, expected, seconds=2",
                   "return session.assert_matches(target, field, expected, seconds=seconds)")}
CLICK = {"click": ("", "return session.click(target)")}
STATE = {"check_selected": ("expected=True, seconds=2",
                           "return session.assert_matches(target, 'selected', expected, seconds=seconds)"),
         "get_selected": ("", "return session.get(target, 'selected')")}
SELECT = {"select": ("option", "return session.select(target, option)"),
          "get_options": ("", "return session.get(target, 'options')"),
          "get_selection": ("", "return session.get(target, 'selection')"),
          "find_in_list": ("text, partial=False", """options = session.get(target, 'options')
if partial:
    return [option for option in options if text in option]
return [option for option in options if option == text]""")}
WRITE = {"set": ("value", "return session.set(target, value)")}
_TYPES = {
    "textbox": dict(WRITE, delete=("", "return session.clear(target)"),
                    copy=("", "return session.copy(target)"),
                    paste=("text", "return session.paste(target, text)")),
    "tab": dict(STATE, select=(
        "seconds=2", "session.activate_tab(target)\nreturn session.expect(target, 'selected', True, seconds)['matched']")),
    "button": CLICK,
    "radio_button": dict(CLICK, **STATE),
    "checkbox": dict(CLICK, **STATE, select=("", "return session.check(target)"),
                     unselect=("", "return session.uncheck(target)")),
    "switch_button": dict(CLICK, **STATE, **WRITE),
    "combobox": SELECT,
    "comboboxlist": SELECT,
    "combobox_item": SELECT,
    "list": dict(SELECT, copy=("", "return session.copy(target)")),
    "tree": dict(SELECT, expand=("branch", "return session.expand(target, branch)"),
                 collapse=("branch", "return session.collapse(target, branch)")),
    "table": {"get_cell": ("row, column", "return session.cell(target, row, column)"),
              "check_row": ("expected, seconds=2",
                            "return session.assert_matches(target, 'table_row', expected, seconds=seconds)")},
    "slider": WRITE,
    "spinbox": dict(WRITE, increment=("", "return session.increment(target)"),
                    decrement=("", "return session.decrement(target)")),
    "date": WRITE,
    "unit_button": SELECT,
    "window": {"open": ("opener=None, seconds=5", "return session.open_scoped_window(target, opener, seconds)"),
               "is_opened": ("", "return session.window_present(target)"),
               "close": ("", "return session.close_scoped_window(target)")},
}
MUTATIONS = {"set", "paste", "delete", "click", "select", "unselect", "expand", "collapse",
             "increment", "decrement", "open", "close"}
SCOPE = "window_name=None, contains=False, region=None"
HEADER = "# -*- coding: utf-8 -*-\n# Object Studio function drafts for Python 2.7 and SikuliX\n\n"


def default_source(kind, record=None):
    changes = _TYPES.get(kind, {})
    if kind == "unit_button" and record and record["role"] == "button":
        changes = CLICK
    operations = dict(READ, **CHECK)
    field = {"tab": "selected", "radio_button": "selected", "checkbox": "selected",
             "switch_button": "selected", "list": "selection", "combobox": "selection",
             "comboboxlist": "selection", "combobox_item": "selection", "tree": "selection",
             "table": "cells", "window": "window_title"}.get(kind, "value")
    operations["get"] = ("property_name=" + repr(field), READ["get"][1])
    operations.update(changes)
    props = record["properties"] if record else {}
    if props.get("enabled", {}).get("value") is False or props.get("read_only", {}).get("value") is True:
        operations = {name: block for name, block in operations.items() if name not in MUTATIONS}
    return "\n\n".join(
        "def {}_{}(session, target{}):\n{}".format(
            name, kind, ", " + args if args else "", "\n".join("    " + line for line in body.splitlines()))
        for name, (args, body) in operations.items()) + "\n"


def definitions(kind, source):
    """Parse definitions without importing or evaluating editable code."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError) as error:
        raise ValueError("Line {}: {}".format(getattr(error, "lineno", "?"), getattr(error, "msg", str(error))))
    if not tree.body or any(not isinstance(node, ast.FunctionDef) for node in tree.body):
        raise ValueError("Use function definitions only.")
    lines = source.splitlines()
    names = set()
    for index, node in enumerate(tree.body):
        args = node.args
        names_in_signature = [arg.arg for arg in args.args]
        if (names_in_signature[:2] != ["session", "target"] or len(args.defaults) > len(args.args) - 2
                or args.vararg or args.kwarg or args.kwonlyargs or getattr(args, "posonlyargs", ())
                or any(arg.annotation for arg in args.args) or node.returns or node.decorator_list
                or {"window_name", "contains", "region", "objects"}.intersection(names_in_signature)):
            raise ValueError("Line {}: start with (session, target) and use ordinary parameters.".format(node.lineno))
        match = re.fullmatch(r"def (\w+)\((.*)\):[ \t]*", lines[node.lineno - 1])
        if not match or node.body[0].lineno == node.lineno or not re.fullmatch(r"[A-Za-z_]\w*", node.name, re.ASCII):
            raise ValueError("Line {}: place the signature on one line and indent the body.".format(node.lineno))
        for default in args.defaults:
            try:
                ast.literal_eval(default)
            except (ValueError, TypeError):
                raise ValueError("Line {}: use literal default values.".format(node.lineno))
        operation = node.name[:-len(kind) - 1] if node.name.endswith("_" + kind) else node.name
        if not operation or operation in names:
            raise ValueError("Duplicate function: " + node.name)
        names.add(operation)
        end = tree.body[index + 1].lineno - 1 if index + 1 < len(tree.body) else len(lines)
        body = "\n".join(lines[node.lineno:end]).rstrip()
        statement = lines[node.body[0].lineno - 1]
        indent = statement[:len(statement) - len(statement.lstrip())]
        yield operation, match.group(2).split(",", 2)[2].strip() if len(args.args) > 2 else "", body, indent


def object_draft_key(record):
    """Keep the draft with the technical selector when a Python alias changes."""
    return sha256(key(record).encode("utf-8")).hexdigest()


def render(kind, source=None, record=None, *, per_object=False, object_source=None):
    if record and (not valid_alias(record["alias"]) or record.get("ambiguous") or kind not in draft_types(record)):
        raise ValueError("Invalid catalog binding.")
    if source is None:
        source = default_source(kind, record)
    owner = record["alias"] if per_object else kind
    argument = "objects" if record else "target"
    target = "objects." + record["alias"] if record else "target"
    blocks = []
    functions = {item[0]: item for item in definitions(kind, source)}
    if object_source is not None:
        functions.update((item[0], item) for item in definitions(kind, object_source))
    for operation, args, body, indent in functions.values():
        parameters = ", ".join(part for part in ("session", argument, args, SCOPE) if part)
        blocks.append("def {}_{}({}):\n{}target = session.scope({}, window_name, contains, region)\n{}".format(
            operation, owner, parameters, indent, target, body))
    code = "\n\n".join(blocks) + "\n"
    try:
        compile(code, "<function draft>", "exec")
    except (SyntaxError, ValueError) as error:
        raise ValueError("Invalid generated function: " + str(error))
    return code


def function_module(kinds, bindings, sources=None, object_sources=None):
    sources = sources or {}
    object_sources = object_sources or {}
    return join_blocks(
        render(kind, sources.get(kind), bindings.get(kind),
               object_source=source_for_object(kind, bindings.get(kind), object_sources))
        for kind in kinds)


def source_for_object(kind, record, object_sources):
    if record and kind == next(draft_types(record)):
        return object_sources.get(object_draft_key(record))
    return None


def catalog_function_module(records, sources=None, object_sources=None):
    sources = sources or {}
    object_sources = object_sources or {}
    eligible = catalog_targets(records)
    blocks = []
    for record in records:
        kind = next(draft_types(record))
        if record["alias"] not in eligible.get(kind, {}):
            continue
        blocks.append(render(kind, sources.get(kind), record, per_object=True,
                             object_source=source_for_object(kind, record, object_sources)))
    return join_blocks(blocks), len(blocks), len(records) - len(blocks)


def join_blocks(blocks):
    blocks = list(blocks)
    names = set()
    for block in blocks:
        generated = [node.name for node in ast.parse(block).body]
        collision = names.intersection(generated)
        if collision:
            raise ValueError("Duplicate generated function: " + sorted(collision)[0])
        names.update(generated)
    return HEADER + "\n\n".join(blocks)
