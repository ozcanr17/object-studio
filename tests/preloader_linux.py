"""CentOS/X11 smoke for the optional preloader, using only our own launched lab."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Event

from PyQt5 import QtCore as C, QtWidgets as W
from PyQt5.QtTest import QTest

from object_studio import capture
from object_studio.fixture_registry import registered_targets
from object_studio.ui import Studio
from tests.sample_smoke import click_name, wait_for


def exercise(studio, session, evidence):
    title = session.titles[0]
    assert session.preloader and session.inspector_path.name == "preloader.json"
    assert not session.inspector_path.with_name("model.json").exists()
    wait_for(session.inspector_path.exists)
    window = subprocess.check_output(["xdotool", "search", "--all", "--onlyvisible", "--pid",
                                      str(session.pid), "--name", "Settings Window"]).splitlines()
    assert len(window) == 1, window
    subprocess.check_call(["xdotool", "windowmove", window[0], "950", "140"])
    QTest.qWait(450)
    click_name(studio, session, True)
    assert studio.source == capture.FX_PRELOADER
    print("PASS Live", studio.source, len(studio.live_seen))
    studio.set_target(None)
    click_name(studio, session, False)
    assert studio.active_record["source"] == capture.FX_PRELOADER
    print("PASS Pick", studio.active_record["alias"])

    def rows():
        return [row for row, _, _ in capture.scan(session, title, Event())[0]]

    def get(name, tab="General"):
        row, = [r for r in rows() if r["label"] == name and r["tab"] == tab and r["role"] != "tabitem"]
        assert row["source"] == capture.FX_PRELOADER
        return row

    def value(name, tab="General", field="value"):
        return get(name, tab)["properties"][field]["value"]

    def done():
        wait_for(lambda: studio.job is None)
        QTest.qWait(60)

    def act(name, action, argument="", tab="General"):
        record = get(name, tab)
        assert action in studio.record_actions(record), (name, action, studio.record_actions(record))
        studio.start_action(record, action, argument)
        done()

    def page(tab):
        record, = [r for r in rows() if r["role"] == "tabitem" and r["tab"] == tab]
        studio.start_action(record, "open_tab", "")
        done()
        assert tab in capture.scan(session, title, Event())[1], (tab, studio.statusBar().currentMessage())

    studio.action_text.setPlainText('Çağrı "42"')
    QTest.mouseClick(studio.action_button, C.Qt.LeftButton)
    done()
    assert value("Name") == 'Çağrı "42"', studio.statusBar().currentMessage()
    act("Apply", "click")
    wait_for(lambda: value("Status") == 'Applied: Çağrı "42"')
    act("Status", "read")
    assert 'Çağrı "42"' in studio.summary_text.text()
    assert "text" not in studio.record_actions(get("Status"))
    act("Name", "clear")
    assert value("Name") == ""
    act("Enabled", "uncheck")
    assert value("Enabled", field="selected") is False
    act("Enabled", "check")
    assert value("Enabled", field="selected") is True
    act("Extended", "click")
    assert value("Extended", field="selected") is True
    act("Live preview", "click")
    assert value("Live preview", field="display_text") == "Active"
    act("Preview scale", "value", "125")
    assert value("Preview scale") == 125
    act("Font Size", "increment")
    assert value("Font Size") == 13
    act("Review Date", "value", "2027-03-14")
    assert value("Review Date") == "2027-03-14"
    print("PASS edit, Apply feedback, clear, read-only, checkbox, radio, switch, slider, spinner and date")
    page("Lists")
    act("Category", "select", "Tools", "Lists")
    assert value("Category", "Lists", "selection") == ["Tools"]
    options = value("Inventory Option", "Lists", "options")
    assert len(options) == 40
    act("Inventory Option", "select", options[-1], "Lists")
    assert value("Inventory Option", "Lists", "selection") == [options[-1]]
    act("Inventory List", "select", options[34], "Lists")
    # The echo field has no LabelFor or accessible name in the unmodified scene.
    echo, = [r for r in rows() if r["tab"] == "Lists" and r["role"] == "textbox"
             and r["properties"]["read_only"]["value"]]
    assert echo["properties"]["value"]["value"] == options[34]
    assert echo["properties"]["label_source"]["value"] == "class"
    act("Inventory Table", "read", tab="Lists")
    cells = value("Inventory Table", "Lists", "cells")
    assert len(cells) == 200 and cells[13]["label"] == "15"
    studio.resize(1280, 720)
    QTest.qWait(150)
    assert studio.grab().save(str(evidence / "inspector.png"))
    assert value("Find inventory item", "Lists", "label_source") == "prompt_text"
    act("Find inventory item", "text", "Inventory item 39", "Lists")
    assert value("Inventory Table", "Lists", "rows") == 1
    act("Find inventory item", "clear", tab="Lists")
    assert value("Inventory Table", "Lists", "rows") == 40
    print("PASS short and scrolling combos, list selection echo, 40x5 table and search")
    act("Hide Available column", "check", tab="Lists")
    assert len(value("Inventory Table", "Lists", "cells")) == 160
    page("Validation")
    assert "text" not in studio.record_actions(get("Disabled Field", "Validation"))
    act("Numeric Value", "text", "999", "Validation")
    assert value("Numeric Value", "Validation", "validation_state") == "invalid"
    act("Numeric Value", "text", "37", "Validation")
    assert value("Numeric Value", "Validation", "validation_state") == "valid"
    act("Apply", "click", tab="Validation")
    assert value("Numeric Value", "Validation", "validation_state") == "applied"
    print("PASS validation invalid, valid, applied")
    page("Advanced › Defaults")
    scope = "Advanced › Defaults"
    act("Mode", "text", "Edited", scope)
    assert value("Mode", scope) == "Edited" and value("Mode", "Advanced › Profiles") == "Profiles"
    path = "Node A › Computer 02 › Inventory App"
    act("Deployment Tree", "select", path, scope)
    assert value("Deployment Tree", scope, "selection") == [path]
    page("Temperature")
    act("Temperature Unit", "select", "°F", "Temperature")
    assert value("Temperature", "Temperature") == "68.00"
    act("Simulated temperature", "value", "30", "Temperature")
    assert value("Temperature progress", "Temperature") == 0.75
    assert not session.inspector_path.with_name("model.json").exists()
    print("PASS column visibility, nested tabs, tree path, temperature and unregistered progress", len(rows()))


def main(evidence):
    app = W.QApplication([])
    app.setStyle("Fusion")
    evidence.mkdir(parents=True, exist_ok=True)
    jar = capture.ROOT / "playground/java/build/fx-playground.jar"
    if not jar.is_file():
        jar = Path(os.environ["OBJECT_STUDIO_RUNTIME_DIR"]) / "javafx/playground.jar"
    before = sha256(jar.read_bytes()).hexdigest()
    os.environ["OBJECT_STUDIO_PYTHON"] = sys.executable
    with tempfile.TemporaryDirectory() as tmp:
        studio = Studio(C.QSettings(str(Path(tmp) / "test.ini"), C.QSettings.IniFormat))
        studio.show()
        # Also allow start.sh to create a private root bus and run its own child launcher.
        prior = {t.id for t in registered_targets()}
        process = subprocess.Popen(["bash", "open-javafx.sh", "--preloader"], cwd=str(capture.ROOT),
                                   start_new_session=True)
        try:
            def launched():
                if process.poll() is not None:
                    raise RuntimeError("Lab launcher exited")
                for t in registered_targets():
                    if t.preloader and t.id not in prior and os.getpgid(t.launcher_pid) == process.pid:
                        return t
            session = wait_for(launched)
            exercise(studio, session, evidence)
        finally:
            studio.close()
            if process.poll() is None:
                import signal
                os.killpg(process.pid, signal.SIGTERM)
            process.wait(timeout=10)
    assert sha256(jar.read_bytes()).hexdigest() == before
    print("PASS unchanged inventory JAR", before)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
