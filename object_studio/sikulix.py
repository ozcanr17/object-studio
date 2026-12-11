"""Build a portable SikuliX example around exported synthetic fixture selectors."""

from collections import Counter
from pathlib import Path
import re

from .capture import record_actions
from .catalog import snake_case
from .export import CATALOG, definitions, python_literal


TEMPLATES = Path(__file__).with_name("templates")
ROLE_WORDS = {"radio": "radio_button", "toggle": "toggle_button"}
VERBS = {"read": "read", "text": "set_text", "clear": "clear", "click": "click",
         "select": "select", "check": "check", "uncheck": "uncheck", "value": "set_value",
         "cell": "get_cell"}


def sikulix_name(value):
    name = value.strip()
    if (not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", name)
            or re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])", name)):
        raise ValueError("Proje adı küçük bir ASCII harfiyle başlamalı ve en çok 40 harf, rakam veya alt çizgi içermeli. Windows’a ayrılan adlar kullanılamaz.")
    return name


def image_references(records):
    result = {}
    references = set()

    def reference(base):
        filename = base + ".png"
        suffix = 2
        while filename in references:
            filename = "{}_{}.png".format(base, suffix)
            suffix += 1
        references.add(filename)
        return filename

    for record in records:
        alias, role = record["alias"], record["role"]
        word = ROLE_WORDS.get(role, snake_case(role) or "component")
        base = alias if alias.endswith("_" + word) else alias + "_" + word
        values = record["properties"].get("options", {}).get("value", [])
        counts = Counter(values)
        result[alias] = {
            "role": role, "component": reference(base),
            "options": [{"label": value, "image": reference(base + "_item_" + (snake_case(value) or "option"))}
                        for value in dict.fromkeys(values) if counts[value] == 1],
        }
    return result


def wrappers(components):
    names, code = set(), []
    scope = "window=None, exact=True, region=None, timeout=None"
    arguments = "window=window, exact=exact, region=region, timeout=timeout"
    for alias, component in sorted(components.items()):
        for action in component["actions"]:
            name = VERBS[action] + "_" + alias
            if name in names:
                raise ValueError("Üretilen fonksiyon adı çakışıyor · " + name)
            names.add(name)
            head, tail = "", ""
            if action in ("text", "select", "value"):
                head, tail = "value, ", "value=value, "
            elif action == "read":
                head, tail = "property_name=None, ", "property_name=property_name, "
            elif action == "cell":
                head, tail = "row, column, ", "row=row, column=column, "
            code.append("def {name}(session, {head}{scope}):\n"
                        "    return run_action(session, {alias!r}, {action!r}, {tail}{arguments})\n\n".format(
                            name=name, alias=alias, action=action, head=head, scope=scope,
                            tail=tail, arguments=arguments))
    return "\n\n" + "".join(code)


def block_literal(value, depth=0):
    indent = "    " * depth
    nested_indent = indent + "    "
    if isinstance(value, dict) and value:
        lines = ["{}{}: {},".format(nested_indent, python_literal(key), block_literal(item, depth + 1))
                 for key, item in sorted(value.items())]
        return "{\n" + "\n".join(lines) + "\n" + indent + "}"
    if isinstance(value, list) and any(isinstance(item, dict) for item in value):
        lines = ["{}{},".format(nested_indent, python_literal(item)) for item in value]
        return "[\n" + "\n".join(lines) + "\n" + indent + "]"
    return python_literal(value)


def sikulix_project(project_name, records):
    name = sikulix_name(project_name)
    records = sorted(records, key=lambda row: row["alias"])
    catalog = definitions(records)[CATALOG]
    if any(row["fixture"] not in ("qt", "swing") or row["window"] not in ("Settings Window", "Secondary Window")
           for row in records):
        raise ValueError("SikuliX projesi yerel Qt ve Swing örnek pencereleri için üretilebilir.")
    components = {}
    for row in records:
        actions = list(record_actions(row, with_tab_navigation=True))
        if "read" in actions and row["role"] == "table" and row["properties"].get("cells", {}).get("status") == "supported":
            actions.append("cell")
        components[row["alias"]] = {field: row[field] for field in ("label", "locator", "source")}
        components[row["alias"]]["actions"] = actions
    if not any(entry["actions"] for entry in components.values()):
        raise ValueError("Desteklenen işlemi olan bir Qt veya Swing bileşeni seçin.")

    def bundle(stem):
        return Path(stem + ".sikuli") / (stem + ".py")

    def source(file):
        return (TEMPLATES / file).read_text(encoding="utf-8")

    generated = "{}\n\nCOMPONENTS = {}{}".format(
        source("sikulix_gen.py").rstrip(), block_literal(components), wrappers(components))
    editable = "# -*- coding: utf-8 -*-\nPROJECT_NAME = {!r}\n\n{}".format(name, source("sikulix_lib.py"))
    runner = "PROJECT_NAME = {!r}\n\n{}".format(name, source("sikulix_run.py"))
    image = ("# Reference names for optional manual fixture snapshots.\n"
             "# Live operations use the exported fixture selectors.\n\n"
             "IMAGE_REFERENCES = {}\n".format(block_literal(image_references(records))))
    gen_path = bundle(name + "_lib_gen")
    return {
        bundle(name): runner.encode("utf-8"),
        bundle(name + "_image_lib"): image.encode("utf-8"),
        bundle(name + "_lib"): editable.encode("utf-8"),
        gen_path: generated.encode("utf-8"),
        gen_path.parent / "fixture_client.py": Path(__file__).with_name("fixture_client.py").read_bytes(),
        gen_path.parent / "components.json": catalog,
    }
