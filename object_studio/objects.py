"""Read and write a data-only, Python 2.7-compatible fixture catalog."""

import ast
from collections import Counter
import json
from pathlib import Path
import re

from .catalog import Catalog, SCHEMA, key, valid_alias
from .export import Preview, python_literal
from .export_fields import CORE_FIELDS, core_record, field_inventory, project_record, with_option_names


ROW_FIELDS = ("alias", "label", "fixture", "window", "tab", "panel", "role")
SELECTION_FORMAT = "object-studio-field-selection"
LINE_WIDTH = 100
LARGE_LITERAL = "_OBJECT_DATA"
CHUNK_SIZE = 8192
# These Unicode characters also create line breaks in editors and str.splitlines().
LINE_BREAK_ESCAPES = {ord(char): "\\u{:04x}".format(ord(char)) for char in "\x85\u2028\u2029"}


def project_name(value):
    name = value.strip()
    if (not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", name)
            or re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])", name)):
        raise ValueError("Proje adı küçük bir harfle başlamalı. En çok 40 ASCII harf, rakam veya alt çizgi kullanın.")
    return name


def escaped_literal(value):
    return python_literal(value).translate(LINE_BREAK_ESCAPES)


def escaped_chunks(value, width, encode):
    fragment = []
    used = 0
    for character in value:
        token = encode(character)
        if fragment and used + len(token) > width:
            yield "".join(fragment)
            fragment = []
            used = 0
        fragment.append(token)
        used += len(token)
    if fragment:
        yield "".join(fragment)


def append_literal(lines, value, depth=0, prefix="", suffix=",", fields=None):
    indent = "    " * depth
    start = indent + prefix
    inner = indent + "    "
    if isinstance(value, dict) and value:
        lines.append(start + "{")
        for field in fields if fields is not None else sorted(value):
            key_text = escaped_literal(field) + ": "
            if len(inner + key_text) > LINE_WIDTH - 12:
                append_literal(lines, field, depth + 1, suffix=":")
                key_text = ""
            append_literal(lines, value[field], depth + 1, key_text)
        lines.append(indent + "}" + suffix)
        return
    if isinstance(value, list) and value:
        if len(value) <= 8 and all(not isinstance(item, (dict, list)) for item in value):
            compact = start + escaped_literal(value) + suffix
            if len(compact) <= LINE_WIDTH:
                lines.append(compact)
                return
        lines.append(start + "[")
        for item in value:
            append_literal(lines, item, depth + 1)
        lines.append(indent + "]" + suffix)
        return
    literal = escaped_literal(value)
    if isinstance(value, str) and len(start + literal + suffix) > LINE_WIDTH:
        lines.append(start + "(")
        encoding = lambda character: escaped_literal(character)[2:-1]
        chunks = escaped_chunks(value, max(8, LINE_WIDTH - len(inner) - 3), encoding)
        lines.extend(inner + 'u"' + part + '"' for part in chunks)
        lines.append(indent + ")" + suffix)
    else:
        lines.append(start + literal + suffix)


def check_script(record, field, expected, seconds, mode="session"):
    """Generate a Python 2.7/Jython check without embedding a captured session."""
    locator = record["locator"]
    if record.get("ambiguous") or locator.get("fixture") not in ("qt", "javafx", "swing"):
        raise ValueError("Bu seçici için test kodu oluşturulamıyor.")
    if mode not in ("standalone", "session", "catalog"):
        raise ValueError("Unknown check script mode")
    standalone = mode == "standalone"
    lines = []
    if standalone:
        if locator["window"] != "Settings Window":
            raise ValueError("İkincil pencere için mevcut oturumu kullanın.")
        lines.extend([
            "# -*- coding: utf-8 -*-", "import os", "import sys", "",
            'root = os.environ.get("OBJECT_STUDIO_CHECKOUT") or os.getcwd()',
            'if not os.path.isfile(os.path.join(root, "object_studio", "fixture_client.py")):',
            '    raise RuntimeError("Set OBJECT_STUDIO_CHECKOUT to the Object Studio folder.")',
            "sys.path.insert(0, root)", "from object_studio.fixture_client import Fixture", "",
            'with Fixture(root, "{}") as session:'.format(locator["fixture"]),
        ])
    body = []
    append_literal(body, expected, prefix="expected = ", suffix="")
    if mode == "catalog":
        if not valid_alias(record["alias"]):
            raise ValueError("Bu seçici için test kodu oluşturulamıyor.")
        body.append("target = objects." + record["alias"])
    else:
        append_literal(body, {"alias": record["alias"], "locator": locator, "role": record["role"]},
                       prefix="target = ", suffix="")
    body.append("observed = session.assert_matches(target, {}, expected, seconds={})".format(
        escaped_literal(field), int(seconds)))
    if standalone:
        body.append('print("PASS %r: %r" % (target["alias"], observed))')
    lines.extend(("    " if standalone else "") + line for line in body)
    return "\n".join(lines) + "\n"


def append_large_record(lines, name, block):
    # Jython compiles a module to JVM bytecode with a limit per method and constant.
    # Text fragments keep those limits independent of the displayed nesting.
    lines.append("{} = {}((".format(name, LARGE_LITERAL))
    lines.append("    u'''\\")
    used = 0
    escapes = {"\\": "\\\\", "'": "\\'"}
    for line in block:
        if used and used + len(line) + 1 > CHUNK_SIZE:
            lines.extend(("''',", "    u'''\\"))
            used = 0
        used += len(line) + 1
        parts = list(escaped_chunks(line, LINE_WIDTH - 1, lambda char: escapes.get(char, char)))
        lines.extend(part + "\\" for part in parts[:-1])
        lines.append(parts[-1] if parts else "")
    lines.extend(("''',", "))"))


def objects_file(name, records, fields=None, *, core=False):
    stem = project_name(name) + "_objects_lib"
    return {Path(stem + ".sikuli") / (stem + ".py"): objects_content(records, fields, core=core)}


def objects_content(records, fields=None, *, core=False):
    if not records:
        raise ValueError("Önce bir pencere tarayın veya kayıtlı bir katalog açın.")
    def visual_order(row):
        order = (row["fixture"], row["window"], row.get("tab_order", []), row["tab"], row.get("layout_order", []))
        # A reopened core catalog already stores components in screen order.
        return order if core else order + (row["label"], row["alias"])

    rows = sorted(records, key=visual_order)
    if fields is not None:
        if core:
            raise ValueError("Core and custom export scopes cannot be combined.")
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
    if core:
        lines[1:4] = ["# Core profile: identity, locator and current state.",
                      "# Paths and runtime IDs remain snapshot-only. Check locator ambiguity before matching."]
    elif fields is not None:
        lines[1:4] = ["# Selective export. Only selected_fields are included.",
                      "# Unavailable keys on individual components are omitted without defaults."]
    # Field projection changes the dictionary, never its public Python name.
    counts = Counter(row["alias"] for row in rows)
    names = []
    blocks = []
    fallback = 0
    for row in rows:
        identifier = row["alias"]
        if not valid_alias(identifier) or counts[identifier] != 1:
            while True:
                fallback += 1
                identifier = "component_{:03d}".format(fallback)
                if identifier not in counts:
                    break
        names.append(identifier)
        if core:
            payload = core_record(row)
        else:
            row = with_option_names(row)
            payload = row if fields is None else project_record(row, fields)
        first_fields = [field for field in ROW_FIELDS if field in payload]
        ordered = first_fields + sorted(payload.keys() - set(first_fields))
        block = []
        append_literal(block, payload, suffix="", fields=ordered)
        blocks.append(block)
    large = (sum(map(len, blocks)) > 1800
             or sum(len(line) for block in blocks for line in block) > 48 * 1024)
    if large:
        lines.extend(("# Large catalogs store the same readable literals in bounded text fragments for Jython.",
                      "from ast import literal_eval as _OBJECT_STUDIO_EVAL",
                      "",
                      "def {}(parts):".format(LARGE_LITERAL),
                      "    return _OBJECT_STUDIO_EVAL(u''.join(parts))",
                      ""))
    for identifier, block in zip(names, blocks):
        if large:
            append_large_record(lines, identifier, block)
        else:
            lines.append("{} = {}".format(identifier, block[0]))
            lines.extend(block[1:])
        lines.append("")
    lines.append("OBJECTS = {")
    append_literal(lines, "object-studio-fixtures" if fields is None else SELECTION_FORMAT, 1, "u'format': ")
    append_literal(lines, SCHEMA, 1, "u'schema': ")
    if core:
        append_literal(lines, "core", 1, "u'profile': ")
    if core or fields is not None:
        append_literal(lines, [list(path) for path in (CORE_FIELDS if core else fields)],
                       1, "u'selected_fields': ")
    lines.append("    u'components': [")
    lines.extend("        {},".format(identifier) for identifier in names)
    lines.extend(("    ],", "}", ""))
    return "\n".join(lines).encode("utf-8")


def load_objects(path):
    return Catalog.from_document(catalog_document(path, path.read_bytes()))


def catalog_document(path, content):
    if path.suffix.lower() == ".json":
        return json.loads(content.decode("utf-8-sig"))
    try:
        tree = ast.parse(content.decode("utf-8-sig"), filename=str(path))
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
            raise ValueError("This file contains selected fields. Open an Objects catalog exported with Core or All fields.")
        return document
    except (SyntaxError, TypeError) as error:
        raise ValueError("OBJECTS dosyası geçerli bir veri kataloğu içermiyor.") from error


def preview_catalog_save(path, original, records):
    path = path.resolve()
    document = catalog_document(path, original)
    if path.suffix.lower() == ".json":
        previous = document["components"]
        old_aliases = Counter(row["alias"] for row in previous)
        new_keys = Counter(key(row) for row in records)
        new_names = {key(row): row["alias"] for row in records}
        renamed = {row["alias"]: new_names[key(row)] for row in previous
                   if old_aliases[row["alias"]] == 1 and new_keys[key(row)] == 1}
        if isinstance(document.get("options"), list):
            for option in document["options"]:
                if isinstance(option, dict) and isinstance(option.get("component"), str):
                    option["component"] = renamed.get(option["component"], option["component"])
        document["components"] = records
        content = (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    else:
        content = objects_content(records, core=document.get("profile") == "core")
    preview = Preview(path.parent, {Path(path.name): content})
    if preview.files[path][0] != original:
        raise ValueError("Katalog dosyası açıldıktan sonra değişti. Dosyayı yeniden açın.")
    return preview


def component_literal(entry, assignments, index_line):
    if isinstance(entry, ast.Name):
        matches = assignments.get(entry.id, [])
        if len(matches) != 1 or matches[0].lineno >= index_line:
            raise ValueError("Nesne değişkeni bulunamadı veya yineleniyor.")
        entry = matches[0].value
    if (isinstance(entry, ast.Call) and isinstance(entry.func, ast.Name)
            and entry.func.id == LARGE_LITERAL and len(entry.args) == 1 and not entry.keywords):
        parts = ast.literal_eval(entry.args[0])
        if not isinstance(parts, tuple) or not all(isinstance(part, str) for part in parts):
            raise ValueError("OBJECTS dosyası geçerli bir veri kataloğu içermiyor.")
        entry = ast.parse("".join(parts), mode="eval").body
    return ast.literal_eval(entry)
