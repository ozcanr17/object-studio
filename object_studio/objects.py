"""Read and write a data-only, Python 2.7-compatible fixture catalog."""

import ast
from pathlib import Path
import re

from .catalog import Catalog, SCHEMA
from .export import python_literal


ROW_FIELDS = ("alias", "label", "fixture", "window", "tab", "panel", "role")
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
    return ("{" + literal + "},").translate(LINE_BREAK_ESCAPES)


def objects_file(name, records):
    stem = project_name(name) + "_objects"
    if not records:
        raise ValueError("Önce örnek penceresini tarayın veya kayıtlı bir katalog açın.")
    rows = sorted(records, key=lambda row: (
        row["fixture"], row["window"], row.get("tab_order", []), row["tab"],
        row.get("layout_order", []), row["label"], row["alias"]))
    lines = [
        "# Object Studio fixture observations. This module contains data only.",
        "# locator is a candidate selector. Read availability and ambiguous before matching.",
        "# observation contains snapshot-only paths, geometry and native provider properties.",
        "# Supported values retain their source. Missing fields were not observed in this capture.",
        "# Field contract and offline development notes are in docs/objects_format.md.",
        "",
        "OBJECTS = {{u'format': u'object-studio-fixtures', u'schema': {}, u'components': [".format(SCHEMA),
    ]
    lines.extend(row_literal(row) for row in rows)
    lines.extend(("]}", ""))
    return {Path(stem + ".sikuli") / (stem + ".py"): "\n".join(lines).encode("utf-8")}


def load_objects(path):
    if path.suffix.lower() == ".json":
        return Catalog.load(path)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        fields = [node.value for node in tree.body if isinstance(node, ast.Assign)
                  and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                  and node.targets[0].id == "OBJECTS"]
        if len(fields) != 1:
            raise ValueError("OBJECTS veri tanımı bulunamadı veya yineleniyor.")
        return Catalog.from_document(ast.literal_eval(fields[0]))
    except (SyntaxError, TypeError) as error:
        raise ValueError("OBJECTS dosyası geçerli bir veri kataloğu içermiyor.") from error
