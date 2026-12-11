import os
from pathlib import Path
import shutil
import site
import subprocess
import sys

from .catalog import FIXTURE_TABS, observed, property_value


ROOT = Path(__file__).resolve().parent.parent
SUFFIX = {"qt": "Qt", "swing": "Swing", "gtk": "GTK"}
CHROME = {"pane", "separator", "scrollbar", "scroll bar", "thumb", "titlebar", "statusbar",
          "menu bar", "root pane", "glass pane", "layered pane", "filler", "viewport", "scroll pane", "unknown"}
ROLES = {
    "push button": "button", "check box": "checkbox", "radio button": "radio",
    "radiobutton": "radio", "toggle button": "toggle", "text": "label", "edit": "textbox",
    "spinbutton": "spinbox", "spin box": "spinbox", "combo box": "combobox", "page tab": "tabitem",
    "page tab list": "tab", "dataitem": "cell", "datagrid": "table", "list item": "listitem",
    "heading": "label", "list box": "list", "grouping": "group", "static": "label",
}


def adapter():
    if sys.platform == "win32":
        from .platforms import windows
        return windows
    if sys.platform.startswith("linux"):
        from .platforms import atspi
        return atspi
    raise RuntimeError("This host has no fixture accessibility adapter.")


class FixtureSession:
    def __init__(self, kind):
        if kind not in SUFFIX or (kind == "gtk" and not sys.platform.startswith("linux")):
            raise ValueError("Unavailable fixture for this host.")
        self.kind = kind
        self.titles = ["Settings Window · " + SUFFIX[kind]]
        if kind != "gtk":
            self.titles.append("Secondary Window · " + SUFFIX[kind])
        self.java = None
        environment = None
        if kind == "swing":
            jar = ROOT / "playground/java/build/playground.jar"
            if not jar.is_file():
                raise RuntimeError("Build the Swing fixture with playground/java/build first.")
            if os.environ.get("JAVA_HOME"):
                java = Path(os.environ["JAVA_HOME"]) / "bin" / ("java.exe" if os.name == "nt" else "java")
            else:
                candidates = sorted((ROOT / ".tools/java11").glob("*/bin/java.exe")) if os.name == "nt" else []
                java = candidates[-1] if candidates else shutil.which("java")
            if not java:
                raise RuntimeError("Java 11 is required for the Swing fixture.")
            self.java = Path(java)
            options = ["-Djavax.accessibility.assistive_technologies="
                       "com.sun.java.accessibility.AccessBridge"] if os.name == "nt" else []
            command = [str(java)] + options + ["-jar", str(jar)]
        else:
            executable = sys.executable
            if os.name == "nt" and sys.prefix != sys.base_prefix:
                # A Windows venv launcher spawns another PID. Launch the actual
                # interpreter and pass the active environment's package path.
                executable = sys._base_executable
                environment = os.environ.copy()
                environment["PYTHONPATH"] = os.pathsep.join(site.getsitepackages())
            command = [executable, str(ROOT / "playground" / kind / "playground.py")]
        self.process = subprocess.Popen(command, cwd=str(ROOT), env=environment)
        self.pid = self.process.pid

    def check(self):
        if self.process.poll() is not None:
            raise RuntimeError("The selected fixture exited. Launch a new session.")

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()


def normalize(raw, fixture, window, source):
    tabs = FIXTURE_TABS[fixture]
    selected = {row["label"] for row in raw if row["label"] in tabs and
                row["props"].get("selected", {}).get("value") is True and
                row["role"].lower() in ("tabitem", "page tab")}
    active = next(iter(selected)) if len(selected) == 1 else ""
    if len(active) == 0:
        candidates = {row["label"] for row in raw if row["label"] in tabs and
                      row["role"].lower() in ("pane", "panel", "group", "filler") and
                      row["props"].get("visible", {}).get("value") is True}
        active = next(iter(candidates)) if len(candidates) == 1 else ""
    scope = {}
    observations = []
    choices_by_id, table_cells = {}, {}
    coverage = {""}
    if active:
        coverage.add(active)
    for index, row in enumerate(raw):
        native_role = row["role"].lower()
        role = ROLES.get(native_role, native_role.replace(" ", "_"))
        label, props = row["label"], row["props"]
        tab, panel, ancestors, list_id, table_id, ignored = scope.get(
            row["parent"], ("", "", [], None, None, False))
        descendant_ignored = ignored or native_role in ("scrollbar", "scroll bar", "spin box", "spinbutton")
        if label in tabs and role in ("tabitem", "panel", "pane", "group", "filler"):
            tab = label
        if label in ("Panel A", "Panel B", "Details"):
            panel = label
        if role in ("listitem", "label") and list_id is not None and label:
            choices_by_id[list_id].append((label, props.get("visible", {}).get("value")))
        if role in ("combobox", "list"):
            if list_id is None:
                list_id = index
                choices_by_id[list_id] = []
        if role == "table":
            table_id = index
            table_cells[table_id] = []
        elif table_id is not None and label:
            table_cells[table_id].append({"label": label, "role": role,
                                           "row": props.get("row", {}).get("value"),
                                           "column": props.get("column", {}).get("value")})
        scope[index] = (tab, panel, ancestors + ([label] if label and role in
                                               ("table", "list", "combobox") else []), list_id, table_id,
                        descendant_ignored)
        if index == 0 or ignored or (native_role in CHROME and label != "Geometry canvas"):
            continue
        if (role in ("window", "frame", "tab", "tabitem", "group", "panel") or
                (role == "custom" and not label) or (list_id != index and list_id is not None) or
                (table_id != index and table_id is not None)):
            continue
        if not tab and window.startswith("Settings Window") and row["parent"] > 0:
            tab = active
        if row["label"] == "Geometry canvas":
            role = "canvas"
        if native_role == "text" and "Java" in source:
            role = "textbox"
        item = dict(row, role=role, window=window.split(" · ")[0], tab=tab, panel=panel,
                    ancestors=ancestors, fixture_key=row.get("key", ""), properties=props)
        observations.append((index, item))
    results = []
    for index, item in observations:
        options = list(dict.fromkeys(choices_by_id.get(index, [])))
        if options:
            item["properties"]["options"] = property_value(
                [label for label, visible in options], "supported", source)
            item["properties"]["visible_options"] = property_value(
                [label for label, visible in options if visible is True], "supported", source)
            item["properties"]["options_coverage"] = property_value(status="unknown", source="Observed accessibility children")
        if table_cells.get(index):
            item["properties"]["cells"] = property_value(table_cells[index], "supported", source)
        results.append((observed(item, fixture, source), item.get("rect"), item["depth"]))
    return results, coverage


def scan(session, title, cancelled):
    platform = adapter()
    rows, source = platform.snapshot(session, title, cancelled)
    results, coverage = normalize(rows, session.kind, title, source)
    if not results:
        raise RuntimeError("The accessibility backend returned no fixture components.")
    return results, coverage, rows[0].get("rect"), source


def pick(results, point):
    x, y = point
    matches = []
    for record, rect, depth in results:
        if rect is None or record["availability"] == "hidden":
            continue
        left, top, width, height = rect
        if left <= x < left + width and top <= y < top + height:
            matches.append(((depth, -width * height), record))
    if not matches:
        raise ValueError("No accessible fixture element is present at this point.")
    rank = max(entry[0] for entry in matches)
    best = [record for score, record in matches if score == rank]
    if len(best) != 1:
        raise ValueError("Multiple accessible elements overlap this point. Scan the window to inspect them.")
    return best[0]
