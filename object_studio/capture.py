from collections import Counter
import base64
import datetime
import json
from math import isfinite
import os
from pathlib import Path
import re
import shutil
import site
import subprocess
import sys
import tempfile
import time
import uuid

from .catalog import (FIXTURE_TABS, NAMING_SCOPE, PROVIDER_ID_FIELDS, default_alias, generic_label,
                      is_qt_tab_scroll, key, observed, property_value)


ROOT = Path(__file__).resolve().parent.parent
MODEL_SOURCE = "Local fixture model"
FX_SOURCE = "JavaFX fixture model"
FX_PRELOADER = "JavaFX inventory preloader"
FX_SCENE_SOURCE = "JavaFX scene graph"
SUFFIX = {"qt": "Qt", "swing": "Swing", "awt": "AWT", "gtk": "GTK", "javafx": "JavaFX"}
NESTED_FIXTURE_TABS = ("Advanced › Defaults", "Advanced › Profiles")
CHROME = {"pane", "separator", "scrollbar", "scroll bar", "thumb", "titlebar", "statusbar",
          "menu bar", "root pane", "glass pane", "layered pane", "filler", "viewport", "scroll pane", "unknown"}
ROLES = {
    "push button": "button", "check box": "checkbox", "radio button": "radio",
    "radiobutton": "radio", "toggle button": "toggle", "text": "label", "edit": "textbox", "entry": "textbox",
    "spinbutton": "spinbox", "spin button": "spinbox", "spinner": "spinbox", "spin box": "spinbox",
    "combo box": "combobox", "page tab": "tabitem",
    "page tab list": "tab", "dataitem": "cell", "table cell": "cell", "datagrid": "table",
    "list item": "listitem", "menu item": "menuitem",
    "tree view": "tree", "tree table": "tree", "tree item": "treeitem",
    "heading": "label", "list box": "list", "grouping": "group", "static": "label",
}


TAB_CONTAINERS = ("panel", "pane", "group", "filler", "layered_pane", "section", "property_page")


def adapter():
    if sys.platform == "win32":
        from .platforms import windows
        return windows
    if sys.platform.startswith("linux"):
        from .platforms import atspi
        return atspi
    raise RuntimeError("This host has no fixture accessibility adapter.")


def fixture_java(prefer_bundle=False):
    name = "java.exe" if os.name == "nt" else "java"
    override = os.environ.get("OBJECT_STUDIO_JAVA_HOME")
    if override:
        java = Path(override).resolve() / "bin" / name
        if not java.is_file():
            raise RuntimeError("OBJECT_STUDIO_JAVA_HOME does not point to a Java runtime.")
        return java
    runtime = Path(os.environ.get("OBJECT_STUDIO_RUNTIME_DIR", str(ROOT / ".runtime")))
    bundled = runtime / "java" / "bin" / name
    if prefer_bundle and bundled.is_file():
        return bundled
    if os.environ.get("JAVA_HOME"):
        java = Path(os.environ["JAVA_HOME"]) / "bin" / name
        if not java.is_file():
            raise RuntimeError("JAVA_HOME does not point to a Java runtime.")
        return java
    candidates = sorted((ROOT / ".tools/java11").glob("*/bin/java.exe")) if os.name == "nt" else []
    java = candidates[-1] if candidates else shutil.which("java")
    if not java and bundled.is_file():
        return bundled
    if not java:
        raise RuntimeError("Java 11 is required to launch the Java samples.")
    return Path(java)


class FixtureSession:
    def __init__(self, kind, quiet=False, *, directory=None, native_only=False):
        if kind not in SUFFIX or (kind == "gtk" and not sys.platform.startswith("linux")):
            raise ValueError("Unavailable fixture for this host.")
        self.kind = kind
        self.titles = ["Settings Window · " + SUFFIX[kind]]
        if kind in ("qt", "swing"):
            self.titles.append("Secondary Window · " + SUFFIX[kind])
        self.java = None
        self.inspector_directory = None
        self.inspector_path = None
        self.action_path = None
        self.uses_fixture_model = (not native_only and kind == "javafx"
                                   and os.environ.get("OBJECT_STUDIO_JAVAFX_NATIVE") != "1")
        self.preloader = self.uses_fixture_model and os.environ.get("OBJECT_STUDIO_JAVAFX_PRELOADER") == "1"
        environment = None
        if kind == "javafx":
            runtime = Path(os.environ.get("OBJECT_STUDIO_RUNTIME_DIR", str(ROOT / ".runtime")))
            sdk = runtime / "javafx/lib"
            dev_sdk = ROOT / ".tools/javafx" / ("windows" if os.name == "nt" else "linux") / "lib"
            if not (sdk / "javafx.controls.jar").is_file():
                sdk = dev_sdk
            if os.environ.get("OBJECT_STUDIO_JAVAFX_LIB"):
                sdk = Path(os.environ["OBJECT_STUDIO_JAVAFX_LIB"])
            native = sdk / "libglass.so" if sys.platform.startswith("linux") else sdk.parent / "bin/glass.dll"
            if not (sdk / "javafx.controls.jar").is_file() or not native.is_file():
                if sys.platform.startswith("linux"):
                    raise RuntimeError("JavaFX çalışma ortamı eksik. Linux arşivini açın ve bash setup-linux.sh --check çalıştırın."
                                       "\n" + str(sdk))
                raise RuntimeError("JavaFX runtime is missing. Open the platform archive or set OBJECT_STUDIO_RUNTIME_DIR.")
            self.java = fixture_java(prefer_bundle=True)
            local = ROOT / "playground/java/build/fx-playground.jar"
            jar = local if local.is_file() else runtime / "javafx/playground.jar"
            command = [str(self.java), "--module-path", str(sdk), "--add-modules", "javafx.controls"]
            if self.preloader:
                companion = jar.with_name("inventory-preloader.jar")
                if not jar.is_file() or not companion.is_file():
                    raise RuntimeError("Missing inventory lab or preloader JAR. See docs/offline_setup.md.")
                command.extend(("-Djavafx.preloader=InventoryPreloader", "-cp",
                                os.pathsep.join((str(jar), str(companion))), "FxPlayground"))
            elif self.uses_fixture_model and os.environ.get("OBJECT_STUDIO_DRAFT_LAB") == "1":
                gallery = jar.with_name("draft-gallery.jar")
                if not gallery.is_file():
                    raise RuntimeError("Missing test gallery JAR. Use the matching offline package.")
                command.extend(("-cp", os.pathsep.join((str(jar), str(gallery))), "DraftPlayground"))
            elif jar.is_file():
                command.extend(("-cp", str(jar), "FxPlayground"))
            else:
                compiler = self.java.with_name("javac.exe" if os.name == "nt" else "javac")
                if not compiler.is_file():
                    raise RuntimeError("The JavaFX sample requires a JDK with javac.")
                command.append(str(ROOT / "playground/java/src/FxPlayground.java"))
        elif kind in ("swing", "awt"):
            jar = ROOT / "playground/java/build/playground.jar"
            if not jar.is_file():
                raise RuntimeError("Build the Swing fixture with playground/java/build first.")
            self.java = fixture_java(prefer_bundle=sys.platform.startswith("linux") and not os.environ.get("JAVA_HOME"))
            options = ["-Djavax.accessibility.assistive_technologies="
                       "com.sun.java.accessibility.AccessBridge"] if os.name == "nt" else []
            class_path = [str(jar)]
            if sys.platform.startswith("linux"):
                configured = os.environ.get("OBJECT_STUDIO_JAVA_ATK_DIR")
                bridge = Path(configured).resolve() if configured else ROOT / ".tools/java-atk/lib"
                wrapper, library = bridge / "java-atk-wrapper.jar", bridge / "libatk-wrapper.so"
                if wrapper.is_file() and library.is_file():
                    options += ["-Djavax.accessibility.assistive_technologies=org.GNOME.Accessibility.AtkWrapper",
                                "-Djava.library.path=" + str(bridge)]
                    class_path.append(str(wrapper))
                    environment = os.environ.copy()
                    existing = environment.get("LD_LIBRARY_PATH")
                    environment["LD_LIBRARY_PATH"] = os.pathsep.join(filter(None, (str(bridge), existing)))
                elif configured:
                    raise RuntimeError("Java ATK Wrapper requires java-atk-wrapper.jar and libatk-wrapper.so in the configured folder.")
            command = [str(self.java)] + options + ["-cp", os.pathsep.join(class_path),
                                                    "AwtPlayground" if kind == "awt" else "Playground"]
        else:
            executable = sys.executable
            if kind == "qt" and sys.platform.startswith("linux"):
                environment = os.environ.copy()
                environment.setdefault("QT_LINUX_ACCESSIBILITY_ALWAYS_ON", "1")
            if os.name == "nt" and sys.prefix != sys.base_prefix:
                # A Windows venv launcher spawns another PID. Launch the actual
                # interpreter and pass the active environment's package path.
                executable = sys._base_executable
                environment = os.environ.copy()
                environment["PYTHONPATH"] = os.pathsep.join(site.getsitepackages())
            command = [executable, str(ROOT / "playground" / kind / "playground.py")]
        if native_only:
            # The lab audit must not inherit a data or action channel from a parent.
            environment = environment if environment is not None else os.environ.copy()
            environment.pop("OBJECT_STUDIO_FIXTURE_DATA", None)
            environment.pop("OBJECT_STUDIO_FIXTURE_ACTION", None)
        elif kind in ("qt", "swing") or self.uses_fixture_model:
            environment = environment if environment is not None else os.environ.copy()
            if directory is None:
                self.inspector_directory = tempfile.TemporaryDirectory(prefix="object-studio-fixture-")
                directory = Path(self.inspector_directory.name)
            self.action_path = directory / "action.req"
            if self.preloader:
                # Leave the original application's publisher and command handler off.
                environment.pop("OBJECT_STUDIO_FIXTURE_ACTION", None)
                environment.pop("OBJECT_STUDIO_FIXTURE_DATA", None)
                environment["OBJECT_STUDIO_INVENTORY_SESSION"] = str(directory)
                self.inspector_path = directory / "preloader.json"
            else:
                environment["OBJECT_STUDIO_FIXTURE_ACTION"] = str(self.action_path)
                if kind == "qt" or self.uses_fixture_model:
                    self.inspector_path = directory / "model.json"
                    environment["OBJECT_STUDIO_FIXTURE_DATA"] = str(self.inspector_path)
        try:
            self.stderr = tempfile.TemporaryFile() if self.java is not None else None
            self.process = subprocess.Popen(command, cwd=str(ROOT), env=environment, stderr=self.stderr,
                                            stdout=subprocess.DEVNULL if quiet else None)
        except OSError:
            if self.inspector_directory:
                self.inspector_directory.cleanup()
            if self.stderr:
                self.stderr.close()
            raise
        self.pid = self.process.pid

    def check(self):
        if self.process.poll() is not None:
            if self.stderr and not self.stderr.closed:
                self.stderr.seek(0)
                detail = self.stderr.read(2000).decode("utf-8", "replace").strip()
                if detail:
                    raise RuntimeError(SUFFIX[self.kind] + ": " + detail)
            raise RuntimeError("The selected fixture exited. Launch a new session.")

    def close(self):
        uia_reader = getattr(self, "uia_reader", None)
        if uia_reader is not None:
            uia_reader.close()
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        if self.inspector_directory:
            self.inspector_directory.cleanup()
        if self.stderr and not self.stderr.closed:
            self.stderr.close()


def available_actions(session, record, with_tab_navigation=False):
    if (not session or not record or record["fixture"] != session.kind
            or session.process.poll() is not None):
        return ()
    if getattr(session, "independent", False):
        return adapter().lab_actions(record, record_actions(record))
    if not session.action_path:
        return tuple(action for action in record_actions(record) if action == "read")
    return record_actions(record, with_tab_navigation)


def record_actions(record, with_tab_navigation=False):
    """Return the operations evidenced by a captured Qt or Swing record."""
    if record["fixture"] not in ("qt", "swing", "awt", "javafx") or record.get("ambiguous"):
        return ()
    tab = record["tab"].split(" › ", 1)[0]
    hidden_tab = (with_tab_navigation and record["availability"] == "hidden"
                  and record["window"] == "Settings Window" and tab in FIXTURE_TABS[record["fixture"]])
    props = record["properties"]
    read_fields = ("value", "selected", "selection", "options", "cells", "rendered_colors", "window_title", "region")
    if record["role"] == "button":
        read_fields += ("enabled",)
    readable = ("read",) if any(props.get(name, {}).get("status") == "supported"
                                for name in read_fields) else ()
    if record["fixture"] == "javafx" and record["source"] not in (FX_SOURCE, FX_PRELOADER):
        # A read takes another provider snapshot and never needs a clickable point.
        return readable if record["availability"] == "observed" else ()
    if not hidden_tab and (record["availability"] != "observed" or props.get("visible", {}).get("value") is not True):
        return ()
    if record["fixture"] == "awt":
        return readable
    if record["role"] == "tabitem":
        return (("open_tab",) if hidden_tab or props.get("enabled", {}).get("value") is True else ()) + readable
    if props.get("enabled", {}).get("value") is not True:
        return readable
    role = record["role"]
    if role == "textbox" and props.get("read_only", {}).get("value") is False:
        verification = ("verify",) if "apply_confirmation" in props and "read" in readable else ()
        return ("text", "clear") + readable + verification
    if role == "spinbox" and props.get("read_only", {}).get("value") is not True:
        steps = ("increment", "decrement") if record["fixture"] != "swing" else ()
        return ("value",) + steps + readable
    if role in ("slider", "date") and props.get("read_only", {}).get("value") is not True:
        return ("value",) + readable
    if role == "checkbox":
        return ("click", "check", "uncheck") + readable
    if role in ("button", "radio", "toggle"):
        return ("click",) + readable
    if role == "tree" and props.get("options", {}).get("value"):
        return ("select", "expand", "collapse") + readable
    if role in ("combobox", "list") and props.get("options", {}).get("value"):
        return ("select",) + readable
    return readable


def wait_for_applied(session, title, record, expected, timeout, cancelled):
    return wait_for_property(session, title, record, "applied_value", expected, timeout, cancelled,
                             require_confirmed=True)


def check_fields(record, *, extended=False):
    props = record["properties"]
    candidates = ("value", "selected", "selection", "measurement_unit", "display_text", "foreground", "background",
                  "border", "validation_state")
    if record["role"] == "button":
        candidates += ("enabled",)
    if extended:
        candidates += ("enabled", "visible", "read_only", "options", "options_coverage", "headers", "rows", "columns")
    candidates = dict.fromkeys(candidates)
    fields = [name for name in candidates if props.get(name, {}).get("status") == "supported"]
    if props.get("apply_confirmation") and record["role"] == "textbox":
        fields.append("applied_value")
    if record["role"] == "table" and table_columns(props):
        fields.append("table_row")
    return fields


def table_columns(props):
    if props.get("table_visible", {}).get("value") is not True:
        return []
    if not all(props.get(field, {}).get("status") == "supported" for field in ("headers", "cells")):
        return []
    headers = props["headers"]["value"]
    counts = Counter(headers)
    return [header for header in headers if counts[header] == 1]


def check_observation(record, field, expected):
    props = record["properties"]
    if field == "selected" and record["role"] == "tabitem":
        visibility = props.get("visible", {})
        selected = props.get("selected", {})
        if visibility.get("value") is False and selected.get("value") is True:
            # A hidden tab can retain its local selection even while its parent is closed.
            return property_value(status="unknown", source=selected.get("source", record["source"]))
    if field != "table_row":
        return props.get(field, {})
    if not expected or not set(expected).issubset(table_columns(props)):
        return {}
    headers = props["headers"]["value"]
    columns = {headers.index(header): header for header in expected}
    rows = {}
    for cell in props["cells"]["value"]:
        if cell["column"] in columns:
            rows.setdefault(cell["row"], {})[columns[cell["column"]]] = cell["label"]
    complete = [row for row in rows.values() if len(row) == len(expected)]
    if not complete:
        return {}
    closest = max(complete, key=lambda row: sum(row[name] == value for name, value in expected.items()))
    return property_value(closest, "supported", props["cells"].get("source", record["source"]))


def snapshot_observation(snapshot, record, field, expected):
    locator = record["locator"]
    candidates = [row for row, _, _ in snapshot[0] if row["locator"] == locator]
    if len(candidates) > 1:
        raise RuntimeError("Nesne seçicisi bu hedefte tekil olarak doğrulanamadı.")
    if (field == "selected" and record["role"] == "tabitem" and record["window"] == "Settings Window"
            and record["tab"] in NESTED_FIXTURE_TABS):
        parent_path = record["tab"].rsplit(" › ", 1)[0]
        parents = [row for row, _, _ in snapshot[0] if row["role"] == "tabitem" and row["tab"] == parent_path
                   and row["fixture"] == record["fixture"] and row["window"] == record["window"]]
        if len(parents) == 1:
            parent = check_observation(parents[0], field, False)
            if parent.get("status") == "supported" and parent.get("value") is False:
                return parent
    return check_observation(candidates[0], field, expected) if candidates else {}


def prepare_expected(record, field, text):
    """Use the observed property type to interpret the expected value."""
    observed_value = record["properties"].get(field, {}).get("value")
    if field == "selection":
        if len(observed_value) > 1 and text.startswith("["):
            try:
                values = json.loads(text)
            except ValueError:
                values = None
            if isinstance(values, list) and all(isinstance(value, str) for value in values):
                return values
            raise ValueError("Birden fazla seçenek için JSON metin listesi girin.")
        return [text] if text else []
    if isinstance(observed_value, bool):
        normalized = text.strip().casefold().replace("ı", "i")
        if normalized in ("true", "evet", "on"):
            return True
        if normalized in ("false", "hayir", "off"):
            return False
        raise ValueError("Durum için True veya False girin.")
    if isinstance(observed_value, (int, float)):
        pattern = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
        number = text.strip()
        if field == "value" and record["role"] in ("slider", "spinbox"):
            number = number.replace(",", ".")
            pattern += r"(?:e[+-]?[0-9]+)?"
        if not re.fullmatch(pattern, number, re.IGNORECASE):
            raise ValueError("Geçerli bir sayı girin.")
        value = float(number) if "." in number or "e" in number.lower() else int(number)
        if isinstance(value, float) and not isfinite(value):
            raise ValueError("Geçerli bir sayı girin.")
        return value
    return text


class PropertyCheckTimeout(TimeoutError):
    def __init__(self, message, observation):
        super().__init__(message)
        self.observation = observation


def wait_for_property(session, title, record, field, expected, timeout, cancelled, *, require_confirmed=False):
    try:
        return wait_for_properties(session, title, record, {field: expected}, timeout, cancelled,
                                   require_confirmed=require_confirmed)[0]
    except PropertyCheckTimeout as error:
        raise PropertyCheckTimeout(str(error), error.observation.get(field))


def matches_property(evidence, expected, tolerance=None):
    if evidence.get("status") != "supported" or "value" not in evidence:
        return False
    actual = evidence["value"]
    if tolerance is not None:
        return type(actual) in (int, float) and abs(actual - expected) <= tolerance
    return isinstance(actual, bool) == isinstance(expected, bool) and actual == expected


def wait_for_properties(session, title, record, expected, timeout, cancelled, *, tolerances=None,
                        require_confirmed=False):
    """Verify all conditions in one observation of the same object."""
    deadline = time.monotonic() + timeout
    tolerances = tolerances or {}
    class VerificationScan:
        def is_set(self):
            return cancelled.is_set() or time.monotonic() >= deadline

        def wait(self, interval):
            return cancelled.wait(max(0, min(interval, deadline - time.monotonic()))) or self.is_set()

    verification = VerificationScan()
    last_observation = {}
    while not verification.is_set():
        try:
            snapshot = scan(session, title, verification)
        except InterruptedError:
            if verification.is_set():
                break
            raise
        evidence = {name: snapshot_observation(snapshot, record, name, value)
                    for name, value in expected.items()}
        confirmed = not require_confirmed
        if require_confirmed:
            candidate = next((row for row, _, _ in snapshot[0] if row["locator"] == record["locator"]), None)
            if candidate is None:
                raise RuntimeError("Nesne seçicisi bu hedefte tekil olarak doğrulanamadı.")
            state = candidate["properties"].get("apply_confirmation", {})
            confirmed = state.get("status") == "supported" and state.get("value") == "confirmed"
        last_observation = evidence
        if confirmed and all(matches_property(evidence[name], value, tolerances.get(name))
                             for name, value in expected.items()) and not verification.is_set():
            return snapshot, evidence
        verification.wait(0.20)
    if cancelled.is_set():
        raise InterruptedError("Capture canceled.")
    message = ("Beklenen değerin uygulandığı verilen sürede doğrulanamadı." if require_confirmed
               else "Beklenen değer süre dolmadan gözlenmedi.")
    raise PropertyCheckTimeout(message, last_observation)


def perform_action(session, record, action, value, cancelled, snapshot=None):
    title = record["window"] + " · " + SUFFIX[session.kind]
    if title not in session.titles:
        raise ValueError("İşlem için geçerli bir pencere seçin.")
    before, fresh = acquire_component(session, title, record, cancelled, snapshot)
    nested_navigation = (action == "open_tab" and fresh["role"] == "tabitem"
                         and getattr(session, "preloader", False)
                         and fresh["properties"]["enabled"].get("value") is True)
    if action not in available_actions(session, fresh, with_tab_navigation=nested_navigation):
        if fresh["properties"].get("enabled", {}).get("value") is False and action != "read":
            raise RuntimeError("Nesne uygulamada devre dışı.")
        if fresh["properties"].get("read_only", {}).get("value") is True and action in ("text", "clear", "value"):
            raise RuntimeError("Nesne uygulamada salt okunur.")
        raise RuntimeError("Uygulama bu nesnede seçilen işlemi şu anda desteklemiyor.")
    if action in ("select", "expand", "collapse") and fresh["properties"].get("options", {}).get("value", []).count(value) != 1:
        raise ValueError("Seçenek tekil olarak doğrulanamadı.")
    if action == "read":
        return before
    if getattr(session, "independent", False):
        return adapter().lab_action(session, title, fresh, action, value, cancelled)
    if action == "open_tab":
        open_fixture_tab(session, record["window"], record["tab"], cancelled)
        return None
    if action == "verify":
        seconds = int(value)
        if not 1 <= seconds <= 120:
            raise ValueError("Doğrulama için 1–120 saniye seçin.")
        return wait_for_applied(session, title, record, record["properties"]["value"]["value"], seconds, cancelled)
    if action == "value":
        if record["role"] in ("spinbox", "slider") and not re.fullmatch(r"-?[0-9]{1,9}", value):
            raise ValueError("Geçerli bir tam sayı girin.")
        if record["role"] == "date":
            try:
                if datetime.datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d") != value:
                    raise ValueError()
            except ValueError:
                raise ValueError("Tarihi YYYY-AA-GG biçiminde girin.")
    send_fixture_action(session, title, record["panel"], record["label"], record["role"],
                        action, value, cancelled, tab=fresh["tab"])
    return None


def acquire_component(session, title, record, cancelled, snapshot=None, *, activate_tab=False, navigate=True):
    """Refresh the exact selector, opening its known fixture tab when needed."""
    if record["fixture"] != session.kind or record.get("ambiguous"):
        raise RuntimeError("Nesne seçicisi bu hedefte tekil olarak doğrulanamadı.")
    if snapshot is None:
        snapshot = scan(session, title, cancelled)
    matches = [row for row, _, _ in snapshot[0] if key(row) == key(record)]
    if len(matches) > 1:
        raise RuntimeError("Nesne seçicisi bu hedefte tekil olarak doğrulanamadı.")
    needs_tab = activate_tab or not matches or (
        record.get("role", record["locator"].get("role")) != "tabitem" and
        matches[0]["properties"].get("visible", {}).get("value") is not True)
    if navigate and needs_tab and record["tab"] and record["tab"] not in snapshot[1] and session.action_path:
        open_fixture_tab(session, record["window"], record["tab"], cancelled)
        deadline = time.monotonic() + 1.2
        while True:
            snapshot = scan(session, title, cancelled)
            matches = [row for row, _, _ in snapshot[0] if key(row) == key(record)]
            if (len(matches) > 1 or (matches and matches[0]["properties"]["visible"].get("value") is True)
                    or time.monotonic() >= deadline):
                break
            if cancelled.wait(0.05):
                raise InterruptedError("Capture canceled.")
    if not matches:
        raise RuntimeError("The control is no longer available. Open its tab and capture again.")
    if len(matches) != 1 or matches[0].get("ambiguous"):
        raise RuntimeError("Nesne seçicisi bu hedefte tekil olarak doğrulanamadı.")
    return snapshot, matches[0]


def reveal_in_fixture(session, title, record, duration, cancelled):
    snapshot, fresh = acquire_component(session, title, record, cancelled, activate_tab=True)
    if fresh["properties"].get("visible", {}).get("value") is not True:
        raise RuntimeError("Nesne açık sekmede tekil ve görünür olarak doğrulanamadı.")
    label = fresh["tab"] if fresh["role"] == "tabitem" else fresh["label"]
    send_fixture_action(session, title, fresh["panel"], label, fresh["role"], "reveal", duration, cancelled, tab=fresh["tab"])
    return snapshot


def highlight_snapshot(session, title, record, cancelled):
    return acquire_component(session, title, record, cancelled, activate_tab=True)[0]


def open_fixture_tab(session, window, path, cancelled):
    if session.kind not in ("qt", "swing", "javafx") or not session.action_path:
        raise ValueError("Bu hedefte sekme açma desteklenmiyor.")
    title = window + " · " + SUFFIX[session.kind]
    if title != session.titles[0] or not isinstance(path, str):
        raise ValueError("Geçerli bir sekme seçin.")
    parts = path.split(" › ")
    gallery = (path == "Coverage" and session.kind in ("qt", "javafx")
               and os.environ.get("OBJECT_STUDIO_DRAFT_LAB") == "1")
    if not gallery and (parts[0] not in FIXTURE_TABS[session.kind] or
                        (len(parts) > 1 and path not in NESTED_FIXTURE_TABS)):
        raise ValueError("Uygulamada bu sekme yolu tanımlı değil.")
    send_fixture_action(session, title, "", path, "tabitem", "navigate", "", cancelled)


def send_fixture_action(session, title, panel, label, role, action, value, cancelled, *, tab=None):
    if cancelled.is_set():
        raise InterruptedError("Capture canceled.")
    session.check()
    request = session.action_path
    if request.exists():
        raise RuntimeError("Uygulama önceki işlemi henüz almadı.")
    token = uuid.uuid4().hex
    reply = request.with_name(token + ".reply")
    temporary = request.with_name(token + ".tmp")
    fields = (title, panel, label, role, action, value, token)
    if tab is not None and session.kind in ("qt", "javafx"):
        fields += (tab,)
    temporary.write_bytes(b"\n".join(base64.b64encode(part.encode("utf-8")) for part in fields) + b"\n")
    os.replace(str(temporary), str(request))
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        session.check()
        if reply.is_file():
            status = reply.read_text(encoding="utf-8").strip()
            reply.unlink()
            if status != "ok":
                raise RuntimeError("Uygulama işlemi reddetti. Nesneyi ve değeri kontrol edin.")
            return
        time.sleep(0.025)
    raise RuntimeError("İşlemin sonucu doğrulanamadı. Yeniden denemeden önce pencereyi tarayın.")


def tab_positions(raw):
    siblings = {}
    for index, row in enumerate(raw):
        if row["role"].lower() in ("tabitem", "page tab", "page_tab"):
            siblings.setdefault(row["parent"], []).append(index)
    positions = {}
    for indices in siblings.values():
        if all(raw[index].get("rect") for index in indices):
            indices.sort(key=lambda index: raw[index]["rect"][0])
        positions.update((index, order) for order, index in enumerate(indices))
    return positions


def apply_awt_data(item):
    description = item.get("native_properties", {}).get("description", {})
    data = description.get("value")
    if description.get("status") != "supported" or not isinstance(data, str):
        return
    props = item["properties"]
    parts = data.split(":")
    if len(parts) < 3:
        return
    kind, first, second = parts[:3]
    if kind == "os-awt-pixels" and item["role"] == "canvas":
        if (props.get("visible", {}).get("value") is True and len(parts) == 3
                and all(re.fullmatch(r"#[0-9a-f]{6}", color) for color in (first, second))):
            props["rendered_colors"] = property_value(
                {"Background": first, "Circle": second}, "supported", "AWT render buffer")
        return
    if kind != "os-awt":
        return
    for field, color in (("foreground", first), ("background", second)):
        if re.fullmatch(r"#[0-9a-f]{6}", color) and props.get(field, {}).get("status") != "supported":
            props[field] = property_value(color, "supported", "AWT AccessibleComponent")
    if item["role"] == "label" and len(parts) == 4:
        try:
            text = base64.b64decode(parts[3], validate=True).decode("utf-8")
        except ValueError:
            return
        props["value"] = property_value(text, "supported", MODEL_SOURCE)
    if item["role"] != "combobox" or len(parts) < 5:
        return
    try:
        index, count = int(parts[3]), int(parts[4])
        if count != len(parts) - 5 or not -1 <= index < count:
            return
        options = [base64.b64decode(text, validate=True).decode("utf-8") for text in parts[5:]]
    except ValueError:
        return
    props["options"] = property_value(options, "supported", "AWT Choice")
    props["selection"] = property_value([options[index]] if index >= 0 else [], "supported", "AWT Choice")
    props["options_coverage"] = property_value("complete", "supported", "AWT Choice")


def apply_collection_data(item, fixture):
    if fixture == "awt":
        apply_awt_data(item)
        return
    data = item.get("fixture_data") or ""
    if not data:
        return
    kind, _, payload = data.partition(":")
    try:
        content = json.loads(payload)
    except ValueError:
        return
    props = item["properties"]
    if kind == "os-options" and fixture == "qt" and item["role"] in ("list", "combobox"):
        if not isinstance(content, dict):
            return
        names, selected = content.get("items"), content.get("selected")
        if (not isinstance(names, list) or not all(isinstance(name, str) for name in names)
                or not isinstance(selected, list)
                or not all(type(i) is int and 0 <= i < len(names) for i in selected)):
            return
        props["options"] = property_value(names, "supported", MODEL_SOURCE)
        props["selection"] = property_value([names[i] for i in selected], "supported", MODEL_SOURCE)
        props["options_coverage"] = property_value("complete", "supported", MODEL_SOURCE)
        if item["role"] == "combobox" and content.get("scrollable_popup") is True:
            props["control_variant"] = property_value("comboboxlist", "supported", MODEL_SOURCE)
    elif kind == "os-tree" and fixture == "qt" and item["role"] == "tree":
        if isinstance(content, dict) and all(isinstance(content.get(field), list)
                and all(isinstance(path, str) for path in content[field])
                for field in ("options", "selection", "expanded")):
            props.update({field: property_value(content[field], "supported", MODEL_SOURCE)
                          for field in ("options", "selection", "expanded")})
            props["options_coverage"] = property_value("complete", "supported", MODEL_SOURCE)
    elif kind == "os-combobox-scrollable" and fixture == "swing" and item["role"] == "combobox" and content is True:
        props["control_variant"] = property_value("comboboxlist", "supported", MODEL_SOURCE)
    elif kind == "os-table" and fixture == "qt" and item["role"] == "table":
        if not isinstance(content, dict):
            return
        headers, rows = content.get("headers"), content.get("rows")
        if (not isinstance(headers, list) or not all(isinstance(header, str) for header in headers)
                or not isinstance(rows, list) or not all(isinstance(row, list) and len(row) == len(headers)
                and all(isinstance(cell, str) for cell in row) for row in rows)):
            return
        props.update(headers=property_value(headers, "supported", MODEL_SOURCE),
                     rows=property_value(len(rows), "supported", MODEL_SOURCE),
                     columns=property_value(len(headers), "supported", MODEL_SOURCE),
                     cells=property_value([dict(row=i, column=j, label=value, role="cell")
                                           for i, row in enumerate(rows) for j, value in enumerate(row)],
                                          "supported", MODEL_SOURCE))
        props["table_visible"] = property_value(True, "supported", MODEL_SOURCE)
    elif kind == "os-headers" and fixture == "swing" and item["role"] == "table":
        if (props.get("headers", {}).get("status") != "supported"
                and isinstance(content, list) and all(isinstance(header, str) for header in content)):
            props["headers"] = property_value(content, "supported", MODEL_SOURCE)
    elif kind == "os-value" and fixture == "qt" and item["role"] in ("spinbox", "date"):
        if isinstance(content, dict) and type(content.get("value")) in (str, int):
            props["value"] = property_value(content["value"], "supported", MODEL_SOURCE)
            if type(content.get("read_only")) is bool:
                props["read_only"] = property_value(content["read_only"], "supported", MODEL_SOURCE)
        elif type(content) in (str, int):
            props["value"] = property_value(content, "supported", MODEL_SOURCE)
    elif kind == "os-range" and fixture == "qt" and item["role"] in ("spinbox", "slider"):
        if isinstance(content, dict) and all(type(content.get(field)) is int for field in ("value", "minimum", "maximum")):
            props.update({field: property_value(content[field], "supported", MODEL_SOURCE)
                          for field in ("value", "minimum", "maximum")})
            if type(content.get("read_only")) is bool:
                props["read_only"] = property_value(content["read_only"], "supported", MODEL_SOURCE)
    elif kind in ("os-switch", "os-validation", "os-label") and fixture == "qt" and isinstance(content, dict):
        keys = {
            "os-switch": ("selected", "display_text", "foreground", "background"),
            "os-validation": ("value", "validation_state", "minimum", "maximum", "foreground", "border",
                              "apply_confirmation", "applied_value"),
            "os-label": ("value",),
        }
        props.update({field: property_value(content[field], "supported", MODEL_SOURCE)
                      for field in keys[kind] if field in content})


def pair_labels(raw, observations, source, fixture):
    fields = {}
    labeled_by = {}
    signatures = {}
    for index, item in observations:
        if item.get("caption_id") and item["role"] != "label":
            labeled_by.setdefault(item["caption_id"], []).append(item)
        if item.get("native_signature") and item["role"] != "label":
            signatures.setdefault(tuple(item["native_signature"]), []).append(item)
        if item["role"] in ("textbox", "combobox", "spinbox", "date", "button", "checkbox", "radio",
                            "toggle", "list", "table", "slider") and item["label"]:
            scope = (item["tab"], item["panel"], item["label"])
            fields.setdefault(scope, []).append(item)
    matches = {}
    linked_fields = Counter()
    claimed = set()
    for index, caption in observations:
        if caption["role"] != "label" or not caption["label"]:
            continue
        related = [field for field in labeled_by.get(caption.get("runtime_id"), [])
                   if field["tab"] == caption["tab"]]
        if caption.get("relation_targets"):
            related = [field for signature in caption["relation_targets"] for field in signatures.get(tuple(signature), [])
                       if field["tab"] == caption["tab"]]
        if related or caption.get("relation_targets"):
            claimed.add(index)
            linked_fields.update(id(field) for field in related)
            if len(related) == 1:
                matches.setdefault(id(related[0]), []).append((index, caption, related[0], "provider_relation"))
    # Resolve explicit links first. Ambiguous links must not fall back to geometry.
    for index, caption in observations:
        if index in claimed or caption["role"] != "label" or not caption["label"]:
            continue
        scope = (caption["tab"], caption["panel"], caption["label"])
        candidates = []
        for field in fields.get(scope, []):
            if id(field) in linked_fields or field.get("caption_id"):
                continue
            parent = field["parent"]
            while parent >= 0 and parent != caption["parent"]:
                parent = raw[parent]["parent"]
            if parent < 0:
                continue
            cap, field_rect = caption.get("rect"), field.get("rect")
            if cap and field_rect:
                x, y, width, height = cap
                fx, fy, _, fh = field_rect
                if not (x + width <= fx + 2 and y < fy + fh and fy < y + height):
                    continue
            elif field["parent"] != caption["parent"] and ("Java" not in source or raw[caption["parent"]]["label"]):
                continue
            candidates.append(field)
        if len(candidates) == 1:
            matches.setdefault(id(candidates[0]), []).append((index, caption, candidates[0], "same_name_and_layout"))
    claimed.update(index for group in matches.values() for index, _, _, _ in group)
    # A label must be the sole nearby candidate, and the field its sole nearby target.
    nearby = {}
    editable = {}
    labels = Counter((item["tab"], item["panel"], item["role"], item["label"])
                     for _, item in observations if item["role"] != "label")
    for _, field in observations:
        if (id(field) not in matches and id(field) not in linked_fields and not field.get("caption_id")
                and field.get("rect") and field["properties"].get("visible", {}).get("value") is True
                and field["role"] in ("textbox", "spinbox", "date", "combobox", "slider")
                and (not field["label"].strip() or generic_label(field["label"])
                     or (fixture == "javafx" and field["role"] == "textbox" and
                         field["label"] == field["properties"].get("value", {}).get("value"))
                     or labels[field["tab"], field["panel"], field["role"], field["label"]] > 1)):
            editable.setdefault(field["parent"], []).append(field)
    for index, caption in observations:
        if index in claimed or caption["role"] != "label" or not caption["label"].strip():
            continue
        cap = caption.get("rect")
        if not cap or caption["properties"].get("visible", {}).get("value") is not True:
            continue
        x, y, width, height = cap
        for field in editable.get(caption["parent"], ()):
            if field["tab"] != caption["tab"] or field["panel"] != caption["panel"]:
                continue
            fx, fy, fw, fh = field["rect"]
            if min(width, height, fw, fh) <= 0:
                continue
            left = -2 <= fx - (x + width) <= 32 and abs((y + height / 2) - (fy + fh / 2)) <= 9
            above = (abs(fx - x) <= 4 and 0 <= fy - (y + height) <= 12 and width <= fw
                     and (not field["label"].strip() or generic_label(field["label"])))
            if left or above:
                nearby.setdefault(index, []).append((index, caption, field, "adjacent_same_container"))
    targets = Counter(id(entry[2]) for group in nearby.values() for entry in group)
    for group in nearby.values():
        if len(group) == 1 and targets[id(group[0][2])] == 1:
            matches[id(group[0][2])] = group
    removed = set()
    for field_id, group in matches.items():
        if len(group) != 1 or linked_fields[field_id] > 1:
            continue
        index, caption, field, method = group[0]
        field["properties"]["caption"] = property_value(caption["label"], "supported", source)
        field["properties"]["caption_method"] = property_value(method, "supported", source)
        field["caption_index"] = index
        cap, rect = caption.get("rect"), field.get("rect")
        if cap and rect:
            x, y = min(cap[0], rect[0]), min(cap[1], rect[1])
            right, bottom = max(cap[0] + cap[2], rect[0] + rect[2]), max(cap[1] + cap[3], rect[1] + rect[3])
            field["rect"] = [x, y, right - x, bottom - y]
        removed.add(index)
    return [(index, item) for index, item in observations if index not in removed]


def identity_candidates(records):
    options = []
    for record in records:
        locator = record["locator"]
        candidates = {"semantic": {field: locator[field] for field in ("tab", "panel", "role", "accessible_name",
                                                                       "ancestor_names")}}
        if locator.get("fixture_key"):
            candidates["fixture_key"] = locator["fixture_key"]
        observed_caption = record["properties"].get("caption", {})
        caption = observed_caption.get("value")
        if observed_caption.get("status") == "supported" and isinstance(caption, str) and caption.strip():
            candidates["scoped_caption"] = {"tab": record["tab"], "panel": record["panel"],
                                              "role": record["role"], "caption": caption}
        native = record["observation"].get("provider_properties", {})
        for field in PROVIDER_ID_FIELDS:
            prop = native.get(field, {})
            value = prop.get("value")
            if prop.get("status") == "supported" and isinstance(value, str) and value.strip():
                candidates[field] = value
        options.append([(field, value, json.dumps(value, sort_keys=True))
                        for field, value in sorted(candidates.items())])
    scopes = [tuple(record[field] for field in NAMING_SCOPE) for record in records]
    counts = Counter((field, encoded) for candidates in options for field, _, encoded in candidates)
    scope_counts = Counter((scope, field, encoded) for scope, candidates in zip(scopes, options)
                           for field, _, encoded in candidates)
    for record, scope, candidates in zip(records, scopes, options):
        record["identity_candidates"] = [
            {"field": field, "value": value, "matches_in_window_snapshot": counts[field, encoded],
             "matches_in_scope_snapshot": scope_counts[scope, field, encoded]}
            for field, value, encoded in candidates]
        record["alias"] = default_alias(record)


def collection_bounds(raw, index):
    """Clip virtual Java collection bounds to the exposed viewport and window."""
    bounds = raw[index].get("rect")
    parent = raw[index]["parent"]
    while bounds and parent >= 0:
        container = raw[parent]
        clip = container.get("rect")
        if clip and (parent == 0 or container["role"].lower() == "viewport"):
            x, y, width, height = bounds
            left, top = max(x, clip[0]), max(y, clip[1])
            right, bottom = min(x + width, clip[0] + clip[2]), min(y + height, clip[1] + clip[3])
            bounds = [left, top, right - left, bottom - top] if right > left and bottom > top else None
        parent = container["parent"]
    return bounds


def node_observation(raw, index, paths):
    row = raw[index]
    address = {"tree_path": list(paths[index])}
    if row.get("runtime_id"):
        address["runtime_id"] = row["runtime_id"]
    if row.get("native_path") is not None:
        address["native_path"] = row["native_path"]
        address["native_signature"] = row["native_signature"]
    properties = row.get("native_properties", {})
    object_path = properties.get("object_path", {})
    if object_path.get("status") == "supported" and object_path.get("value"):
        address["object_path"] = object_path["value"]
    return {"address": address, "native_role": row["role"], "label": row["label"],
            "provider_bounds": row.get("rect"), "provider_properties": properties}


def fixture_description(row):
    native = row.get("native_properties", {})
    return (row.get("help_text") or native.get("description", {}).get("value") or "")


def tooltip(row, source):
    description = fixture_description(row)
    if description.startswith("os-tooltip:"):
        return property_value(description.partition(":")[2], "supported", source)
    if row.get("fixture_tooltip"):
        return property_value(row["fixture_tooltip"], "supported", MODEL_SOURCE)
    return None


def normalize(raw, fixture, window, source):
    tabs = FIXTURE_TABS[fixture]
    positions = tab_positions(raw)
    qt_tabs = {}
    if fixture == "qt":
        for index in positions:
            bar = raw[index]["parent"]
            if bar >= 0 and ROLES.get(raw[bar]["role"].lower(), raw[bar]["role"].lower()) == "tab":
                qt_tabs.setdefault(raw[bar]["parent"], set()).add(raw[index]["label"])
    ranks = {}
    scope = {}
    observations = []
    choices_by_id, table_cells, option_totals = {}, {}, {}
    collection_nodes = {}
    sibling_counts = Counter()
    paths = {}
    pending_scalars = {}
    coverage = {""}
    for index, row in enumerate(raw):
        parent = row["parent"]
        paths[index] = paths[parent] + (sibling_counts[parent],) if parent >= 0 else ()
        sibling_counts[parent] += 1
        native_role = row["role"].lower()
        role = ROLES.get(native_role, native_role.replace(" ", "_"))
        label, props = row.get("fixture_label", row["label"]), dict(row["props"])
        hint = tooltip(row, source)
        if hint:
            props["tooltip"] = hint
        if label == "Geometry canvas":
            role = "canvas"
        if fixture == "qt" and role in ("button", "checkbox") and row.get("fixture_data", "").startswith("os-switch:"):
            role = "toggle"
        if fixture in ("qt", "swing") and label == "Delivery Date" and role in ("spinbox", "textbox"):
            role = "date"
        path, panel, ancestors, list_id, table_id, ignored = scope.get(
            row["parent"], ((), "", [], None, None, False))
        separate_window = index > 0 and role in ("window", "frame") and " · " in label
        descendant_ignored = (ignored or separate_window or role in ("spinbox", "date", "slider") or
                              native_role in ("scrollbar", "scroll bar") or
                              (fixture == "qt" and role == "tree" and row.get("fixture_data", "").startswith("os-tree:")))
        if role in ("spinbox", "date"):
            pending_scalars[index] = []
        elif ignored and props.get("value", {}).get("status") == "supported":
            parent = row["parent"]
            while parent >= 0 and parent not in pending_scalars:
                parent = raw[parent]["parent"]
            if parent in pending_scalars:
                pending_scalars[parent].append(props["value"]["value"])
        marker = fixture_description(row)
        marked_path = tuple(marker[len("os-tab-scope:"):].split(" › ")) if marker.startswith("os-tab-scope:") else ()
        marked_page = (fixture in ("qt", "javafx") and marked_path and marked_path[0] in tabs
                       and (not label or marked_path[-1] == label))
        parent_path = path
        if marked_page:
            path = marked_path
        elif role == "tabitem" and label:
            path += (label,)
            ranks[path] = positions.get(index, 0)
        elif role in TAB_CONTAINERS and label:
            top_page = not path and label in tabs
            container = row["parent"]
            while container >= 0 and container not in qt_tabs:
                container = raw[container]["parent"]
            if top_page or (label in qt_tabs.get(container, ()) and (not path or path[-1] != label)):
                path += (label,)
        tab = " › ".join(path)
        visible = props.get("visible", {}).get("value") is True
        selected_tab = role == "tabitem" and props.get("selected", {}).get("value") is True
        tab_panel = marked_page or role in TAB_CONTAINERS
        if tab and visible and (selected_tab or tab_panel):
            coverage.add(tab)
        named_group = bool(label and not marked_page and (marker == "os-group" or
                           (role == "group" and path == parent_path and index not in qt_tabs)))
        if named_group:
            role = "group"
        if named_group or label in ("Panel A", "Panel B", "Details"):
            panel = label
        if ((role in ("listitem", "menuitem") or (role == "label" and (fixture == "swing" or "Java" in source))) and
                list_id is not None and not ignored):
            choices_by_id[list_id].append((label, props.get("visible", {}).get("value"),
                                           props.get("selected", {}).get("value")))
            collection_nodes.setdefault(list_id, []).append(node_observation(raw, index, paths))
        if role in ("combobox", "list"):
            if list_id is None:
                list_id = index
                choices_by_id[list_id] = []
            if role == "list" and type(row.get("child_count")) is int:
                option_totals[list_id] = row["child_count"]
        if role == "table":
            table_id = index
            table_cells[table_id] = []
        elif table_id is not None and role == "cell":
            table_cells[table_id].append({"label": label, "role": role,
                                           "row": props.get("row", {}).get("value"),
                                           "column": props.get("column", {}).get("value")})
        if fixture == "javafx":
            parent_role = raw[parent]["role"].lower() if parent >= 0 else ""
            descendant_ignored = (descendant_ignored or role in ("tabitem", "textbox", "button")
                                  or (role == "label" and parent_role not in ("tabitem", "tab")))
        scope[index] = (path, panel, ancestors + ([label] if label and role in
                                                  ("table", "list", "combobox") else []), list_id, table_id,
                        descendant_ignored)
        if index == 0 or ignored or (native_role in CHROME and role not in ("canvas", "group")):
            continue
        if parent >= 0 and is_qt_tab_scroll(fixture, role, label, raw[parent]["role"]):
            continue
        if (marked_page or role in ("window", "frame", "tab", "panel") or
                (role == "group" and not named_group) or
                (role == "tabitem" and not label) or
                (role == "custom" and not label) or (list_id != index and list_id is not None) or
                (table_id != index and table_id is not None)):
            continue
        if native_role == "text" and "Java" in source:
            role = "textbox"
        item = dict(row, role=role, label=label, window=window.split(" · ")[0], tab=tab, panel=panel, tab_path=path,
                    ancestors=ancestors, fixture_key=row.get("key", ""), properties=props)
        if fixture == "swing" and marker.startswith(("os-headers:", "os-colors:", "os-combobox-scrollable:")):
            item.setdefault("fixture_data", marker)
        if "Java" in source and visible and role in ("list", "table"):
            item["rect"] = collection_bounds(raw, index)
        observations.append((index, item))

    results = []
    observations = pair_labels(raw, observations, source, fixture)
    observations.sort(key=lambda entry: (entry[1]["rect"][1] if entry[1].get("rect") else float("inf"), entry[0]))
    bands = {}
    for index, item in observations:
        rect = item.get("rect")
        if rect:
            band = bands.get(item["tab"])
            if band is None or rect[1] - band > 8:
                band = rect[1]
                bands[item["tab"]] = band
            item["layout_order"] = [0, band, rect[0], index]
        else:
            item["layout_order"] = [1, index]
        path = item["tab_path"]
    observations.sort(key=lambda entry: (entry[1]["tab"], entry[1]["layout_order"]))
    offsets = Counter()
    for index, item in observations:
        path = item["tab_path"]
        item["tab_order"] = [ranks.get(path[:i], 1000) for i in range(1, len(path) + 1)]
        item["layout_order"] = [offsets[path]]
        offsets[path] += 1
        props = item["properties"]
        if (fixture == "swing" and sys.platform.startswith("linux") and item["role"] == "combobox"
                and props.get("caption_method", {}).get("value") == "provider_relation"):
            # The Swing bridge can expose the selected option as the native name.
            item["label"] = props["caption"]["value"]
        if item["role"] == "date":
            for value in pending_scalars.get(index, []) + [props.get("value", {}).get("value")]:
                if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                    props["value"] = property_value(value, "supported", source)
                    break
        options = choices_by_id.get(index, [])
        if options:
            props["options"] = property_value([label for label, _, _ in options], "supported", source)
            props["visible_options"] = property_value(
                list(dict.fromkeys(label for label, visible, _ in options if visible is True)), "supported", source)
            props["options_coverage"] = (property_value("complete", "supported", source)
                                         if len(options) == option_totals.get(index)
                                         else property_value(status="unknown", source="Accumulated accessibility observations"))
            if fixture == "swing" and item["role"] == "combobox" and not props.get("selection", {}).get("value"):
                selected = [label for label, _, checked in options if checked is True]
                if len(selected) == 1:
                    props["selection"] = property_value(selected, "supported", source)
        if table_cells.get(index) and "cells" not in props:
            props["cells"] = property_value(table_cells[index], "supported", source)
        if item["role"] == "tree":
            # Some providers expose a table interface for hierarchical views.
            for field in ("rows", "columns", "cells", "headers", "cell_access", "table_visible"):
                props.pop(field, None)
        if item["role"] == "group" and item.get("rect") and props.get("visible", {}).get("value") is True:
            props["region"] = property_value(item["rect"], "supported", source)
        if item["role"] == "label" and item["label"].strip() and props.get("value", {}).get("status") != "supported":
            props["value"] = property_value(item["label"], "supported", "Accessible label")
        apply_collection_data(item, fixture)
        duplicates = [label for label, count in Counter(props.get("options", {}).get("value", [])).items() if count > 1]
        if duplicates:
            props["ambiguous_options"] = property_value(sorted(duplicates), "supported", source)
        observation = node_observation(raw, index, paths)
        parents = []
        parent = raw[index]["parent"]
        while parent >= 0:
            node = raw[parent]
            parents.append({"path": list(paths[parent]), "role": node["role"], "label": node["label"]})
            parent = node["parent"]
        observation.update(ancestors=list(reversed(parents)), bounds=item.get("rect"),
                           focused=raw[index].get("focused"), child_count=raw[index].get("child_count",
                                                                                       sibling_counts[index]))
        if "caption_index" in item:
            observation["caption"] = node_observation(raw, item["caption_index"], paths)
            hint = tooltip(raw[item["caption_index"]], source)
            if hint:
                props["caption_tooltip"] = hint
        if index in collection_nodes:
            observation["option_nodes"] = collection_nodes[index]
        item["observation"] = observation
        telemetry = item.get("fixture_data", "")
        if fixture in ("qt", "swing") and item["label"] == "Foreground sample" and item["tab"] == "Appearance":
            colors = re.fullmatch(r"os-colors:(#[0-9a-f]{6}),(#[0-9a-f]{6})", telemetry)
            if colors:
                for field, value in zip(("foreground", "background"), colors.groups()):
                    props[field] = property_value(value, "supported", MODEL_SOURCE)
        if fixture == "qt" and item["role"] == "canvas" and item["tab"] == "Graphics":
            if props.get("visible", {}).get("value") is True and telemetry.startswith("os-canvas:"):
                try:
                    samples = json.loads(telemetry[len("os-canvas:"):])
                except ValueError:
                    samples = None
                if (isinstance(samples, dict) and set(samples) == {"Background", "Circle", "Square", "Triangle"}
                        and all(isinstance(value, str) and re.fullmatch(r"#[0-9a-f]{6}", value)
                                for value in samples.values())):
                    props["rendered_colors"] = property_value(samples, "supported", "Rendered fixture canvas")
        results.append((observed(item, fixture, source), item.get("rect"), item["depth"]))
    verify_apply([record for record, _, _ in results], fixture)
    identity_candidates([record for record, _, _ in results])
    return results, coverage



def verify_apply(records, fixture):
    if fixture not in ("qt", "swing"):
        return
    general = [row for row in records if row["window"] == "Settings Window" and row["tab"] == "General"]
    name = [row for row in general if row["label"] == "Name" and row["role"] == "textbox"]
    status = [row for row in general if row["label"] == "Status" and row["role"] == "textbox"]
    if len(name) != 1 or len(status) != 1:
        return
    props = name[0]["properties"]
    draft = props["value"]
    evidence = status[0]["properties"]["value"]
    result = property_value(status="unknown", source="Fixture Apply confirmation")
    if draft.get("status") == evidence.get("status") == "supported":
        message = evidence["value"]
        if isinstance(message, str) and message.startswith("Applied: "):
            committed = message[len("Applied: "):]
            props["applied_value"] = property_value(committed, "supported", "Fixture Apply confirmation")
            state = "confirmed" if committed == draft["value"] else "pending"
            result = property_value(state, "supported", "Fixture Apply confirmation")
        elif message == "Ready":
            result = property_value("unconfirmed", "supported", "Fixture Apply confirmation")
    props["apply_confirmation"] = result


def scan(session, title, cancelled):
    if getattr(session, "uses_fixture_model", False):
        return scan_javafx_model(session, title, cancelled)
    platform = adapter()
    rows, source = platform.snapshot(session, title, cancelled)
    models = {}
    if session.inspector_path:
        try:
            models = json.loads(session.inspector_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        if title == session.titles[0] and isinstance(models, dict):
            controls = {"Inventory Option": "combobox", "Theme": "combobox",
                        "Inventory List": "list", "Inventory Table": "table", "Deployment Tree": "tree",
                        "Font Size": "spinbox", "Delivery Date": "spinbox", "Foreground sample": "label",
                        "Geometry canvas": "canvas", "Preview scale": "slider", "Toggle": "toggle",
                        "Numeric Value": "textbox", "Validation Status": "label"}
            matches = {}
            tooltips = models.get("tooltips")
            hints = {}
            if isinstance(tooltips, list):
                for entry in tooltips:
                    if isinstance(entry, list) and len(entry) == 3 and all(isinstance(value, str) for value in entry):
                        role, name, text = entry
                        hints[(role, name)] = text
            hint_matches = {}
            for row in rows:
                name = row["label"]
                native_role = row["role"].lower()
                role = "canvas" if name == "Geometry canvas" else ROLES.get(native_role, native_role)
                marker = fixture_description(row)
                if role == "combobox" and marker.startswith("os-control-name:"):
                    tagged_name = marker[len("os-control-name:"):]
                    if controls.get(tagged_name) == role:
                        name = tagged_name
                if name == "Toggle" and role in ("button", "checkbox"):
                    role = "toggle"
                if controls.get(name) == role and isinstance(models.get(name), str):
                    matches.setdefault(name, []).append(row)
                if (role, name) in hints:
                    hint_matches.setdefault((role, name), []).append(row)
            for name, candidates in matches.items():
                if len(candidates) == 1:
                    candidates[0]["fixture_data"] = models[name]
                    candidates[0]["fixture_label"] = name
            for identity, candidates in hint_matches.items():
                if len(candidates) == 1:
                    candidates[0]["fixture_tooltip"] = hints[identity]
    results, coverage = normalize(rows, session.kind, title, source)
    if (session.kind == "qt" and title == session.titles[0] and isinstance(models, dict)
            and os.environ.get("OBJECT_STUDIO_DRAFT_LAB") == "1" and models.get("active_tabs") == ["Coverage"]):
        # Only the test gallery publishes these dynamic widget/item rectangles.
        # Keep the source separate from the native AT-SPI/UIA observations.
        for item in models.get("coverage", []):
            props = {name: property_value(value, "supported", MODEL_SOURCE)
                     for name, value in item["fields"].items()}
            row = dict(window="Settings Window", tab="Coverage", label=item["label"],
                       role=item["role"], properties=props, fixture_key="gallery-" + item["role"],
                       observation={"bounds": item["bounds"]})
            results.append((observed(row, "qt", MODEL_SOURCE), item["bounds"], 1))
        coverage.add("Coverage")
    if not results and getattr(session, "independent", False):
        if sys.platform.startswith("linux") and session.kind == "javafx" and not session.java_bridge:
            raise RuntimeError("AT-SPI exposed only the JavaFX window. Try the accessible JavaFX lab.")
        raise RuntimeError("Only the window is accessible. The application must expose its controls.")
    if not results and not sys.platform.startswith("linux"):
        raise RuntimeError("The accessibility backend returned no fixture components.")
    if session.kind == "qt" and title == session.titles[0] and isinstance(models, dict):
        active_tabs = models.get("active_tabs")
        if (isinstance(active_tabs, list) and 1 <= len(active_tabs) <= 2
                and isinstance(active_tabs[0], str) and active_tabs[0] in FIXTURE_TABS["qt"]
                and (len(active_tabs) == 1 or active_tabs[1] in NESTED_FIXTURE_TABS
                     and active_tabs[1].startswith(active_tabs[0] + " › "))):
            for record, _, _ in results:
                if record["role"] == "tabitem":
                    record["properties"]["selected"] = property_value(record["tab"] in active_tabs,
                                                                      "supported", MODEL_SOURCE)
    bounds = rows[0].get("rect")
    version = models.get("app_version") if isinstance(models, dict) else None
    ids = models.get("window_ids") if isinstance(models, dict) else None
    window_id = ids.get(title) if isinstance(ids, dict) else None
    results.insert(0, (fixture_window_record(session, title, source, bounds, version, rows[0],
                                            window_id=window_id), bounds, 0))
    return results, coverage, bounds, source


def fixture_window_record(session, title, source, bounds, version=None, native=None, *, window_id=None):
    """Keep declared sample identity separate from the measured window bounds."""
    fields = {"window_title": property_value(title, "supported", source),
              "visible": property_value(True, "supported", source),
              "root_directory": property_value(str(ROOT), "supported", "Fixture launch settings"),
              "application_id": property_value("object_studio.{}_playground".format(session.kind),
                                               "supported", "Fixture launch settings"),
              "pid": property_value(session.pid, "supported", "Fixture launch settings")}
    id_source = "Local fixture window API"
    if os.name == "nt":
        window_id = native.get("window_id") if native else adapter().windows(session).get(title)
        id_source = "Win32"
    if type(window_id) is int and window_id > 0:
        fields["window_id"] = property_value(window_id, "supported", id_source)
        fields["window_pid"] = property_value(session.pid, "supported", id_source)
    else:
        fields["window_id"] = property_value(status="unknown", source=id_source)
        fields["window_pid"] = property_value(status="unknown", source=id_source)
    if isinstance(version, str) and version:
        fields["app_version"] = property_value(version, "supported", MODEL_SOURCE)
    else:
        fields["app_version"] = property_value(status="unknown")
    dimensions = ("window_x", "window_y", "window_width", "window_height")
    if bounds and len(bounds) == 4 and min(bounds[2:]) > 0:
        fields.update({name: property_value(value, "supported", source) for name, value in zip(dimensions, bounds)})
    else:
        fields.update({name: property_value(status="unavailable", source=source) for name in dimensions})
    observation = {"bounds": bounds}
    if native:
        observation.update(node_observation([native], 0, {0: ()}))
        if sys.platform.startswith("linux"):
            count = native.get("native_properties", {}).get("child_count")
            if count:
                fields["accessible_children"] = count
    window = observed(dict(window=title.split(" · ")[0], label=title, role="window", properties=fields,
                           observation=observation), session.kind, source)
    identity_candidates([window])
    return window


def session_windows(session, cancelled=None):
    if getattr(session, "reader_socket", None):
        return session.atspi_request("windows", cancelled=cancelled)
    if getattr(session, "uses_fixture_model", False):
        session.check()
        return {title: title for title in session.titles}
    windows = adapter().windows(session)
    if sys.platform.startswith("linux") and getattr(session, "independent", False) and not any(windows.values()):
        raise RuntimeError("AT-SPI cannot see the window. Use the same desktop and accessibility session.")
    return windows


def focus_fixture(session, title, cancelled):
    if title not in session.titles:
        return False
    platform = adapter()
    if os.name == "nt" or session.kind not in ("qt", "javafx") or not session.action_path:
        return not cancelled.is_set() and platform.show_window(session, title)
    send_fixture_action(session, title, "", title, "window", "focus", "", cancelled)
    deadline = time.monotonic() + 1
    while not cancelled.is_set() and time.monotonic() < deadline:
        if sys.platform.startswith("linux") and session.uses_fixture_model:
            # The synthetic JavaFX application has one Stage.
            active = platform.active_window(session)[0]
        else:
            active = platform.pick_scope(session)[0] == title
        if active:
            return True
        cancelled.wait(0.05)
    return False


def pick_scope(session, position=None):
    return adapter().pick_scope(session, position)


def scan_javafx_model(session, title, cancelled):
    if title not in session.titles:
        raise RuntimeError("Fixture window is closed, unavailable or ambiguous.")
    deadline = time.monotonic() + 8
    while not session.inspector_path.is_file():
        session.check()
        if cancelled.wait(0.05):
            raise InterruptedError("Capture canceled.")
        if time.monotonic() >= deadline:
            if getattr(session, "preloader", False):
                raise RuntimeError("No preloader data. Restart the inventory lab with --preloader.")
            raise RuntimeError("The JavaFX fixture did not publish its model.")
    session.check()
    rows = json.loads(session.inspector_path.read_text(encoding="utf-8"))
    provider = FX_PRELOADER if getattr(session, "preloader", False) else FX_SOURCE
    results, coverage = [], {""}
    bounds, version = None, None
    siblings = {"Profiles": 0, "Defaults": 1}
    for index, row in enumerate(rows):
        fields = row["fields"]
        if row["role"] == "window":
            bounds = fields.get("bounds")
            version = fields.get("app_version")
            continue
        parts = row["tab"].split(" › ") if row["tab"] else []
        control_bounds = fields.pop("bounds", None)
        if row["role"] == "group" and control_bounds is not None:
            fields["region"] = control_bounds
        top_level = FIXTURE_TABS["javafx"]
        order = ([top_level.index(parts[0]) if parts[0] in top_level else len(top_level)]
                 + [siblings.get(part, len(siblings)) for part in parts[1:]] if parts else [])
        source = FX_SCENE_SOURCE if row.get("scene_graph") is True else provider
        record = observed(dict(row, window="Settings Window", layout_order=[index], tab_order=order,
                               observation={"bounds": control_bounds},
                               properties={name: property_value(value, "supported", source)
                                           for name, value in fields.items()}), "javafx", source)
        if parts and fields["visible"] and row["role"] != "tabitem":
            coverage.add(parts[0])
            coverage.add(row["tab"])
        results.append((record, control_bounds, len(parts)))
    identity_candidates([record for record, _, _ in results])
    results.insert(0, (fixture_window_record(session, title, provider, bounds, version), bounds, 0))
    return results, coverage, bounds, provider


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
