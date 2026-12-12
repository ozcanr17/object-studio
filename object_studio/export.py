import difflib
import json
import os
import shutil
import tempfile
from pathlib import Path

from .catalog import SCHEMA, Catalog, option_names, property_value, snake_case


LIBRARY = Path("components_lib.sikuli")
CATALOG = LIBRARY / "components.json"
PYTHON = LIBRARY / "components_lib.py"
CLIENT = LIBRARY / "fixture_client.py"
EXAMPLE = Path("examples/fixture_example.py")
BEGIN = b"# >>> Object Studio generated fixture definitions"
END = b"# <<< Object Studio generated fixture definitions"


def python_literal(value):
    if isinstance(value, str):
        return "u" + json.dumps(value, ensure_ascii=False)
    if isinstance(value, dict):
        return "{" + ", ".join("{}: {}".format(python_literal(k), python_literal(v))
                               for k, v in sorted(value.items())) + "}"
    if isinstance(value, list):
        return "[" + ", ".join(map(python_literal, value)) + "]"
    return repr(value)


def definitions(records, choices=(), project=False):
    rows = sorted(records, key=lambda record: record["alias"])
    option_rows = []
    for record, names in choices:
        ambiguous = set(record["properties"].get("ambiguous_options", {}).get("value", []))
        props = record["properties"]
        combo = record
        if props.get("options", {}).get("status") != "supported":
            combo = dict(record, properties=dict(props, options=property_value(list(names), "supported")))
        named_options = option_names(combo)
        for name in names:
            if name in ambiguous:
                raise ValueError("Multiple observed options share the label '{}'.".format(name))
            if record["role"] == "combobox" and name not in named_options:
                raise ValueError("No unique Python identifier for option '{}'.".format(name))
            alias = named_options.get(name) or "{}_item_{}".format(record["alias"], snake_case(name))
            option_rows.append({"alias": alias, "component": record["alias"], "label": name})
    option_rows.sort(key=lambda entry: entry["alias"])
    issues = Catalog().issues(rows, [entry["alias"] for entry in option_rows])
    if not rows:
        issues.append("Select at least one fixture component.")
    if issues:
        raise ValueError("\n".join(issues))
    document = {"format": "object-studio-fixtures", "schema": SCHEMA,
                "components": rows, "options": option_rows}
    code = ["# Declarative definitions for the bundled synthetic fixtures.", ""]
    for row in rows:
        definition = {field: row[field] for field in ("label", "locator", "source")}
        code.append("{} = {}".format(row["alias"], python_literal(definition)))
    for option in option_rows:
        code.append("{} = {}".format(option["alias"], python_literal(option)))
    code.extend(("", "fixture_catalog = [" + ", ".join(row["alias"] for row in rows) + "]", ""))
    files = {
        PYTHON: "\n".join(code).encode("utf-8"),
        CATALOG: (json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8"),
    }
    if project:
        files[CLIENT] = Path(__file__).with_name("fixture_client.py").read_bytes()
        files[EXAMPLE] = (
            "# Example test function for a synthetic fixture oracle.\n\n"
            "def describe_component(component):\n"
            "    return (component[u'locator'][u'window'], component[u'label'])\n\n"
            "def assert_fixture_label(component, expected_label):\n"
            "    assert component[u'label'] == expected_label\n\n"
            "if __name__ == '__main__':\n"
            "    import os, sys\n"
            "    script = globals().get('__file__') or sys.argv[0]\n"
            "    project = os.path.dirname(os.path.dirname(os.path.abspath(script)))\n"
            "    sys.path.insert(0, os.path.join(project, 'components_lib.sikuli'))\n"
            "    from components_lib import fixture_catalog\n"
            "    from fixture_client import Fixture\n"
            "    checkout = sys.argv[1] if len(sys.argv) == 2 else os.environ.get('OBJECT_STUDIO_CHECKOUT')\n"
            "    if not checkout:\n"
            "        raise SystemExit('Provide the Object Studio checkout as the argument.')\n"
            "    fixtures = sorted(set(component[u'locator'][u'fixture'] for component in fixture_catalog))\n"
            "    for kind in fixtures:\n"
            "        if kind not in ('qt', 'swing'):\n"
            "            continue\n"
            "        with Fixture(checkout, kind) as fixture:\n"
            "            print('{}: {} components'.format(kind, len(fixture.components())))\n"
        ).encode("utf-8")
    return files


def managed_python(old, content):
    if old is None:
        return b"# -*- coding: utf-8 -*-\n" + BEGIN + b"\n" + content + END + b"\n"
    lines = old.splitlines(True)
    starts = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == BEGIN]
    ends = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == END]
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError("The existing Python file needs one intact Object Studio generated section.")
    newline = b"\r\n" if lines[starts[0]].endswith(b"\r\n") else b"\n"
    return b"".join(lines[:starts[0] + 1]) + content.replace(b"\n", newline) + b"".join(lines[ends[0]:])


def read_file(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def stage(path, payload):
    with tempfile.NamedTemporaryFile(dir=str(path.parent), prefix=".object-studio-", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        except BaseException:
            handle.close()
            temporary.unlink()
            raise
    return temporary


class Preview:
    def __init__(self, root, files, create_only=()):
        self.root = root.resolve()
        self.files = {}
        for relative, content in sorted(files.items()):
            target = self.root / relative
            if target.resolve() != target:
                raise ValueError("Use an export destination without redirected files.")
            before = read_file(target)
            if relative in create_only:
                if before is not None:
                    content = before
            elif relative.suffix == ".py":
                content = managed_python(before, content)
            elif before is not None:
                Catalog.load(target)
            self.files[target] = (before, content)

    def diff(self):
        chunks = []
        for path, (before, after) in self.files.items():
            relative = path.relative_to(self.root).as_posix()
            if before == after:
                chunks.append("Unchanged · {}\n".format(relative))
                continue
            chunks.extend(difflib.unified_diff(
                (before or b"").decode("utf-8").splitlines(True),
                after.decode("utf-8").splitlines(True), relative if before is not None else "/dev/null", relative))
        return "".join(chunks)

    def write(self):
        self.root.mkdir(parents=True, exist_ok=True)
        lock = self.root / ".object-studio-export.lock"
        try:
            descriptor = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise ValueError("An export is already in progress in this directory.")
        os.close(descriptor)
        staged, backups, committed = {}, {}, []
        try:
            for path, (before, after) in self.files.items():
                if path.resolve() != path or read_file(path) != before:
                    raise ValueError("File changed since preview: {}".format(path.name))
                if before == after:
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                staged[path] = stage(path, after)
                if before is not None:
                    shutil.copymode(str(path), str(staged[path]))
                    backup = stage(path, before)
                    named_backup = backup.with_name(path.name + "." + backup.name.split("-")[-1] + ".bak")
                    os.replace(str(backup), str(named_backup))
                    backups[path] = named_backup
            for path, temporary in staged.items():
                if read_file(path) != self.files[path][0]:
                    raise ValueError("File changed since preview: {}".format(path.name))
                os.replace(str(temporary), str(path))
                committed.append(path)
        except BaseException:
            for path in reversed(committed):
                if path in backups:
                    os.replace(str(backups[path]), str(path))
                else:
                    path.unlink()
            raise
        finally:
            for temporary in staged.values():
                if temporary.exists():
                    temporary.unlink()
            lock.unlink()
        return list(backups.values())
