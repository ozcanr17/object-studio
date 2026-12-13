"""Desktop probe for a synthetic lab opened directly with Python or Java."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event

from PyQt5 import QtCore as C, QtWidgets as W
from PyQt5.QtTest import QTest

from object_studio import capture
from object_studio.fixture_registry import IndependentLab, clicked_target, registered_targets
from object_studio.ui import Studio
from tests.sample_smoke import wait_for


def pointer_click(point, session):
    if sys.platform == "win32":
        platform = capture.adapter()
        platform.user32.SetCursorPos(*point)
        assert platform.clicked_window(point)[0] == session.pid
        platform.user32.mouse_event(2, 0, 0, 0, 0)
        QTest.qWait(100)
        platform.user32.mouse_event(4, 0, 0, 0, 0)
    else:
        from object_studio.platforms.x11_windows import window_at
        assert window_at(point).pid == session.pid
        subprocess.check_call(["xdotool", "mousemove", str(point[0]), str(point[1]), "click", "1"])


def check(session, app, directory):
    title = session.titles[0]
    wait_for(lambda: capture.session_windows(session).get(title))
    source = "real · Linux AT-SPI"
    if sys.platform == "win32":
        source = "real · Windows " + ("Java Access Bridge" if session.java_bridge else "UI Automation")

    def name(rows):
        items = [(row, bounds) for row, bounds, _ in rows
                 if row["label"] == "Name" and row["role"] == "textbox" and bounds
                 and row["properties"]["value"].get("value") == "Sample"]
        return items[0] if len(items) == 1 else None

    rows, _, _, observed = capture.scan(session, title, Event())
    assert observed == source, observed
    record, bounds = name(rows)
    field_source = source if sys.platform.startswith("linux") else (
        "Java Access Bridge" if session.java_bridge else "Windows UI Automation")
    assert record["properties"]["value"]["source"] == field_source
    x, y, width, height = bounds
    point = (int(x + width / 2), int(y + height / 2))

    with TemporaryDirectory() as temp:
        studio = Studio(C.QSettings(str(Path(temp) / "test.ini"), C.QSettings.IniFormat))
        studio.show()
        try:
            for live in (True, False):
                studio.set_target(None)
                studio.lower()
                if sys.platform == "win32":
                    capture.adapter().show_window(session, title)
                QTest.qWait(220)
                selected, window = clicked_target(point)
                assert selected.id == session.id and window == title
                studio.arm_pick(live=live)
                pointer_click(point, session)
                wait_for(lambda: not studio.pick_armed and studio.session and studio.session.id == session.id)
                if live:
                    wait_for(lambda: studio.live_seen)
                    assert any(row["role"] == "textbox" and row["label"] == "Name" for row in studio.catalog.records)
                    studio.stop_live()
                    wait_for(lambda: studio.job is None)
                else:
                    wait_for(lambda: studio.job is None)
                    assert studio.active_record and studio.active_record["label"] == "Name", studio.statusBar().currentMessage()
                assert studio.source == source, studio.source
            if directory:
                directory.mkdir(exist_ok=True, parents=True)
                studio.raise_()
                app.processEvents()
                assert studio.grab().save(str(directory / ("direct-" + session.kind + ".png")))
        finally:
            studio.close()
    print("PASS", session.kind, source, len(rows) - 1, "controls, Name=Sample, Live and Pick", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("qt", "javafx", "swing", "awt"))
    parser.add_argument("pid", type=int)
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    session = IndependentLab(args.kind, args.pid)
    assert not any(target.pid == args.pid for target in registered_targets())
    assert all(getattr(session, attr) is None for attr in ("action_path", "inspector_path", "reader_socket"))
    app = W.QApplication([])
    app.setStyle("Fusion")
    try:
        check(session, app, args.evidence)
        session.check()
    finally:
        session.close()


if __name__ == "__main__":
    main()
