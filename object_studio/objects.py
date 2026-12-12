"""Read and write a data-only, Python 2.7-compatible fixture catalog."""

import ast
from collections import Counter
from pathlib import Path
import re

from .catalog import Catalog, SCHEMA, valid_alias
from .export import python_literal
from .export_fields import field_inventory, project_record


ROW_FIELDS = ("alias", "label", "fixture", "window", "tab", "panel", "role")
SELECTION_FORMAT = "object-studio-field-selection"
# These Unicode characters also create line breaks in editors and str.splitlines().
LINE_BREAK_ESCAPES = {ord(char): "\\u{:04x}".format(ord(char)) for char in "\x85\u2028\u2029"}


def project_name(value):
    name = value.strip()
    if (not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", name)
            or re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])", name)):
        raise ValueError("Proje adı küçük bir harfle başlamalı. En çok 40 ASCII harf, rakam veya alt çizgi kullanın.")
    return name


def row_literal(row):
    fields = [name for name in ROW_FIELDS if name in row]
    fields.extend(sorted(row.keys() - set(fields)))
    literal = ", ".join("{}: {}".format(python_literal(name), python_literal(row[name])) for name in fields)
    return ("{" + literal + "}").translate(LINE_BREAK_ESCAPES)


def objects_file(name, records, fields=None):
    stem = project_name(name) + "_objects"
    if not records:
        raise ValueError("Önce örnek penceresini tarayın veya kayıtlı bir katalog açın.")
    rows = sorted(records, key=lambda row: (
        row["fixture"], row["window"], row.get("tab_order", []), row["tab"],
        row.get("layout_order", []), row["label"], row["alias"]))
    if fields is not None:
        fields = sorted(set(fields) & field_inventory(records).keys())
        if not fields:
            raise ValueError("Select at least one available export field.")
    lines = [
        "# Object Studio fixture observations. This module contains data only.",
        "# locator is a candidate selector. Read availability and ambiguous before matching.",
        "# observation contains snapshot-only paths, geometry and native provider properties.",
        "# Supported values retain their source. Missing fields were not observed in this capture.",
        "# Field contract and offline development notes are in docs/objects_format.md.",
        "# OBJECTS indexes the component variables below for catalog readers.",
        "",
    ]
    if fields is not None:
        lines[1:4] = ["# Selective export. Only selected_fields are included.",
                      "# Unavailable keys on individual components are omitted without defaults."]
    use_alias = fields is None or ("alias",) in fields
    counts = Counter(row["alias"] for row in rows) if use_alias else Counter()
    names = []
    fallback = 0
    for row in rows:
        identifier = row["alias"] if use_alias else ""
        if not valid_alias(identifier) or counts[identifier] != 1:
            while True:
                fallback += 1
                identifier = "component_{:03d}".format(fallback)
                if identifier not in counts:
                    break
        names.append(identifier)
        payload = row if fields is None else project_record(row, fields)
        lines.append("{} = {}".format(identifier, row_literal(payload)))
    document = "u'format': u{!r}, u'schema': {}, ".format(
        "object-studio-fixtures" if fields is None else SELECTION_FORMAT, SCHEMA)
    if fields is not None:
        document += "u'selected_fields': {}, ".format(
            python_literal([list(path) for path in fields]).translate(LINE_BREAK_ESCAPES))
    lines.extend(("", "OBJECTS = {" + document + "u'components': ["))
    lines.extend("    {},".format(identifier) for identifier in names)
    lines.extend(("]}", ""))
    return {Path(stem + ".sikuli") / (stem + ".py"): "\n".join(lines).encode("utf-8")}


def load_objects(path):
    if path.suffix.lower() == ".json":
        return Catalog.load(path)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        assignments = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                assignments.setdefault(node.targets[0].id, []).append(node)
        definitions = assignments.get("OBJECTS", [])
        if len(definitions) != 1:
            raise ValueError("OBJECTS veri tanımı bulunamadı veya yineleniyor.")
        definition = definitions[0]
        if not isinstance(definition.value, ast.Dict):
            raise ValueError("OBJECTS dosyası geçerli bir veri kataloğu içermiyor.")
        document = {}
        for field, value in zip(definition.value.keys, definition.value.values):
            name = ast.literal_eval(field)
            if name == "components" and isinstance(value, ast.List):
                document[name] = [component_literal(entry, assignments, definition.lineno) for entry in value.elts]
            else:
                document[name] = ast.literal_eval(value)
        if document.get("format") == SELECTION_FORMAT:
            raise ValueError("This file contains selected fields. Open a full Objects catalog instead.")
        return Catalog.from_document(document)
    except (SyntaxError, TypeError) as error:
        raise ValueError("OBJECTS dosyası geçerli bir veri kataloğu içermiyor.") from error


def component_literal(entry, assignments, index_line):
    if isinstance(entry, ast.Name):
        matches = assignments.get(entry.id, [])
        if len(matches) != 1 or matches[0].lineno >= index_line:
            raise ValueError("Bileşen değişkeni bulunamadı veya yineleniyor.")
        entry = matches[0].value
    return ast.literal_eval(entry)
