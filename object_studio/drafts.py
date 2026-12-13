"""Editable Python 2.7 / Jython examples. No actions run when importing a draft."""

from collections import Counter, defaultdict

from .catalog import display_role, key, unit_target, valid_alias


def technical_type(role):
    return {"tabitem": "tab", "radio": "radio_button", "toggle": "switch_button"}.get(role, role)


def draft_types(record):
    kind = technical_type(display_role(record))
    yield kind if kind in TYPES else "custom"
    if kind in ("combobox", "comboboxlist"):
        yield "combobox_item"
    if unit_target(record) and kind != "unit_button":
        yield "unit_button"


def catalog_targets(records):
    """Use only stable, unambiguous exported names. Never pick a first match."""
    counts = Counter(r["alias"] for r in records)
    locators = Counter(key(r) for r in records)
    targets = defaultdict(dict)
    for record in records:
        name = record["alias"]
        if (not valid_alias(name) or counts[name] != 1 or record.get("ambiguous")
                or locators[key(record)] != 1 or not record.get("locator")):
            continue
        for kind in draft_types(record):
            targets[kind][name] = record
    return targets


# Required inputs precede optional actions. All writes are opt-in.
_selection = ("expected, choose=None", """# expected is a list, e.g. [u"Books"]. Use [] for no selection.
if choose is not None:
    session.select(target, choose)
return session.assert_matches(target, "selection", expected, seconds=seconds)""")
_numeric = ("expected, new_value=None", """if new_value is not None:
    session.set_value(target, new_value)
return session.assert_matches(target, "value", expected, seconds=seconds)""")
_checked = ("expected, click=False", """if click:
    session.click(target)
return session.assert_matches(target, "selected", expected, seconds=seconds)""")
_read_value = ("expected", 'return session.assert_matches(target, "value", expected, seconds=seconds)')
_region = ("property_name=None", """if property_name is not None:
    return session.get(target, property_name, timeout=seconds)
return session.component_region(target, timeout=seconds)""")
_blocks = {
    "window": ("", 'return session.window_region(target["locator"]["window"], timeout=seconds)'),
    "group": _region,
    "tab": ("expected, activate=False", """if activate:
    session.switch(target["locator"]["tab"])
return session.assert_matches(target, "selected", expected, seconds=seconds)"""),
    "textbox": ("expected, text=None, clear=False", """if clear:
    session.clear(target)
if text is not None:
    session.set_text(target, text)
return session.assert_matches(target, "value", expected, seconds=seconds)"""),
    "label": _read_value,
    "button": ("enabled=True, click=False", """state = session.assert_matches(target, "enabled", enabled, seconds=seconds)
if click and state is True:
    session.click(target)
return state"""),
    "checkbox": ("expected, change=False", """if change:
    session.set_checked(target, expected)
return session.assert_matches(target, "selected", expected, seconds=seconds)"""),
    "radio_button": _checked,
    "switch_button": _checked,
    "combobox": _selection,
    "comboboxlist": ("expected, choose=None", """# Match the complete option text. expected is a list.
if choose is not None:
    options = session.get(target, "options", timeout=seconds)
    if options.count(choose) != 1:
        raise AssertionError("Expected one matching option: %r" % choose)
    session.select(target, choose)
return session.assert_matches(target, "selection", expected, seconds=seconds)"""),
    "combobox_item": ("option, choose=False", """options = session.get(target, "options", timeout=seconds)
if options.count(option) != 1:
    raise AssertionError("Expected one matching option: %r" % option)
if choose:
    session.select(target, option)
    return session.assert_matches(target, "selection", [option], seconds=seconds)
return option"""),
    "list": ("expected, choose=None, copy=False", """# expected is a list. Copy requires exactly one selected item.
if choose is not None:
    session.select(target, choose)
actual = session.assert_matches(target, "selection", expected, seconds=seconds)
return session.copy(target) if copy else actual"""),
    "table": ("expected_row", """# Example: {"ID": "3", "Quantity": "15"} on the same row.
return session.assert_matches(target, "table_row", expected_row, seconds=seconds)"""),
    "tree": ("expected, branch=None, choose=None, collapse=False", """# Use full paths from session.get(target, "options"). expected is a list.
if branch is not None:
    session.expand(target, branch)
try:
    if choose is not None:
        session.select(target, choose)
    return session.assert_matches(target, "selection", expected, seconds=seconds)
finally:
    if branch is not None and collapse:
        session.collapse(target, branch)"""),
    "slider": _numeric,
    "spinbox": ("expected, new_value=None, step=None", """if step is not None:
    if new_value is not None or step not in ("increment", "decrement"):
        raise ValueError("Choose one step or a new value")
    session.operate(target, step)
elif new_value is not None:
    session.set_value(target, new_value)
return session.assert_matches(target, "value", expected, seconds=seconds)"""),
    "date": _numeric,
    "unit_button": _selection,
    "canvas": _region,
    "textarea": _read_value,
}

# Providers may expose only a bounding rectangle for these roles.
for _role in ("cell", "menu", "menuitem", "listitem", "header", "image", "link", "hyperlink",
              "treeitem", "split_button", "custom", "document", "progressbar"):
    _blocks[_role] = _region

TYPES = tuple(_blocks)


def draft(kind, record=None, *, per_object=False):
    args, code = _blocks[kind]
    extras = ""
    if kind in ("radio_button", "switch_button"):
        extras = "change=False"
        code = """if change and click:
    raise ValueError("Choose a desired state or a click")
if change:
    session.set_checked(target, expected)
""" + code
    elif kind == "slider":
        extras = "tolerance=None"
        code = code.replace('return session.assert_matches', '''if tolerance is not None:
    actual = session.assert_all(target, {"value": expected}, seconds=seconds, tolerances={"value": tolerance})
    return actual["value"]
return session.assert_matches''')
    if kind == "unit_button" and record and record["role"] == "button":
        args, code = _blocks["button"]
    if record:
        props = record["properties"]
        if kind in ("textbox", "slider", "date", "spinbox") and props.get("read_only", {}).get("value") is True:
            args, code = _read_value
        if props.get("enabled", {}).get("value") is False:
            args, code = _region
        if code in (_read_value[1], _region[1]):
            extras = ""
    params = ["session", "target" if record is None else "objects"]
    if args:
        params.append(args)
    params.append("seconds=2")
    if extras:
        params.append(extras)
    alias = None
    if record is not None:
        alias = record["alias"]
        if not valid_alias(alias) or record.get("ambiguous") or kind not in draft_types(record):
            raise ValueError("Invalid catalog binding")
    name = alias if per_object and alias is not None else kind
    lines = ["def check_{}({}):".format(name, ", ".join(params))]
    if alias is not None:
        lines.append("    target = objects." + alias)
    lines.extend("    " + line for line in code.splitlines())
    return "\n".join(lines) + "\n"


def draft_module(kinds, bindings):
    return _module(draft(kind, bindings.get(kind)) for kind in kinds)


def catalog_draft_module(records):
    """Generate one check per unambiguous catalog component."""
    targets = catalog_targets(records)
    blocks = []
    for record in records:
        kind = next(draft_types(record))
        if record["alias"] in targets.get(kind, {}):
            blocks.append(draft(kind, record, per_object=True))
    return _module(blocks), len(blocks), len(records) - len(blocks)


def _module(blocks):
    return ("# -*- coding: utf-8 -*-\n# Python 2.7 / SikuliX - Object Studio\n"
            "# Pass an open Fixture session and a target or the exported <project>_objects_lib module.\n"
            "# See docs/sikulix_automation.md for supported providers and inputs.\n\n"
            + "\n\n".join(blocks))
