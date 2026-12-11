"""Read and write a data-only, Python 2.7-compatible fixture catalog."""

import ast
from pathlib import Path
import re

from .catalog import Catalog, SCHEMA
from .export import python_literal


def project_name(value):
    name = value.strip()
    if (not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", name)
            or re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])", name)):
        raise ValueError("Proje adı küçük bir harfle başlamalı. En çok 40 ASCII harf, rakam veya alt çizgi kullanın.")
    return name


def formatted(value, indent):
    margin = " " * indent
    if isinstance(value, dict) and value:
        # Keeping a simple status/value packet on one line makes provider fields easy to scan.
        packet = "status" in value and not isinstance(value.get("value"), (dict, list))
        if not packet:
            fields = ["{}    {}: {},".format(margin, python_literal(field), formatted(item, indent + 4))
                      for field, item in sorted(value.items())]
            return "{\n" + "\n".join(fields) + "\n" + margin + "}"
    if isinstance(value, list) and any(isinstance(item, (dict, list)) for item in value):
        items = ["{}    {},".format(margin, formatted(item, indent + 4)) for item in value]
        return "[\n" + "\n".join(items) + "\n" + margin + "]"
    return python_literal(value)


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
        "OBJECTS = {",
        "    u'format': u'object-studio-fixtures',",
        "    u'schema': {},".format(SCHEMA),
        "    u'components': [",
    ]
    lines.extend("        {},".format(formatted(row, 8)) for row in rows)
    lines.extend(("    ],", "}", ""))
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
