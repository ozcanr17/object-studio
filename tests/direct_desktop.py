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


def check_actions(session, title):
    cancelled = Event()

    def get(label, roles):
        rows = capture.scan(session, title, cancelled)[0]
        matches = [record for record, _, _ in rows if record["label"] == label and record["role"] in roles
                   and record["availability"] == "observed"]
        assert len(matches) == 1, (label, roles, len(matches))
        return matches[0]

    def read(record, field):
        return record["properties"][field]["value"]

    name = get("Name", ("textbox",))
    enabled = get("Enabled", ("checkbox",))
    apply = get("Apply", ("button",))
    roles = ("label", "textbox")
    ran = []
    for record, operation, field, expected in (
        (name, "text", "value", "Native test"),
        (name, "clear", "value", ""),
        (name, "text", "value", "Sample"),
        (enabled, "uncheck", "selected", False),
        (enabled, "check", "selected", True),
        (apply, "click", None, None),
    ):
        record = get(record["label"], (record["role"],))
        if operation not in capture.available_actions(session, record):
            print("UNAVAILABLE", session.kind, record["label"], operation, flush=True)
            continue
        capture.perform_action(session, record, operation, expected if operation == "text" else "", cancelled)
        if field:
            assert read(get(record["label"], (record["role"],)), field) == expected
        else:
            wait_for(lambda: "Sample" in read(get("Status", roles), "value"))
        ran.append(operation)
    print("PASS native actions" if ran else "READ ONLY in this lab", session.kind, ", ".join(ran), flush=True)


def check_collections(session, title):
    cancel = Event()

    def scan():
        return capture.scan(session, title, cancel)[0]

    def show_tab(label):
        bounds, = [bounds for row, bounds, _ in scan() if row["role"] == "tabitem" and row["label"] == label and bounds]
        point = (int(bounds[0] + bounds[2] / 2), int(bounds[1] + bounds[3] / 2))
        pointer_click(point, session)
        QTest.qWait(250)

    try:
        show_tab("Lists")
        items, = [row for row, _, _ in scan() if row["role"] == "list" and row["label"] == "Inventory List"
                  and row["properties"].get("visible", {}).get("value")]
        if "select" in capture.available_actions(session, items):
            option = items["properties"]["options"]["value"][1]
            capture.perform_action(session, items, "select", option, cancel)
            actual, = [row for row, _, _ in scan() if capture.key(row) == capture.key(items)]
            assert option in actual["properties"]["selection"]["value"], actual["properties"]["selection"]
            print("PASS list selection", session.kind, flush=True)
        else:
            print("UNAVAILABLE list selection", session.kind, flush=True)
        show_tab("Appearance")
        scale, = [row for row, _, _ in scan() if row["role"] == "slider" and row["label"] == "Preview scale"]
        if "value" in capture.available_actions(session, scale):
            try:
                capture.perform_action(session, scale, "value", "999999", cancel)
            except ValueError as error:
                assert "range" in str(error)
            except RuntimeError as error:
                assert "range" in str(error)
            else:
                raise AssertionError("Out-of-range input accepted")
            capture.perform_action(session, scale, "value", "115", cancel)
            actual, = [row for row, _, _ in scan() if capture.key(row) == capture.key(scale)]
            assert actual["properties"]["value"]["value"] == 115
            print("PASS numeric range and update", session.kind, flush=True)
        else:
            print("UNAVAILABLE numeric range", session.kind, flush=True)
    finally:
        show_tab("General")


def check_report(studio, directory, kind):
    report = studio.scan_report
    entries = report.entries()
    assert report.passes >= 2 and report.seconds > 0 and studio.report_button.isEnabled()
    assert len(entries) == len(studio.catalog.records)
    name = next(i for i, entry in enumerate(entries) if entry.name == "Name" and entry.role == "textbox")
    checked = []

    def inspect_dialog():
        dialog = W.QApplication.activeModalWidget()
        try:
            assert dialog is not None
            table = dialog.findChild(W.QTableWidget)
            filters = dialog.findChild(W.QListWidget)
            filters.setCurrentRow(1)
            checked.append(sum(not table.isRowHidden(i) for i in range(len(entries))))
            filters.setCurrentRow(0)
            table.setCurrentCell(name, 0)
            if directory:
                directory.mkdir(exist_ok=True, parents=True)
                checked.append(dialog.grab().save(str(directory / ("report-" + kind + ".png"))))
            go = next(b for b in dialog.findChildren(W.QPushButton) if b.objectName() == "primary")
            assert go.isEnabled(), "report entry did not resolve to one catalog record"
            go.click()
        except Exception as error:
            checked.append(str(error))
            if dialog:
                dialog.reject()

    C.QTimer.singleShot(150, inspect_dialog)
    studio.report_button.click()
    assert checked == [report.counts()["unique"]] + ([True] if directory else []), checked
    assert studio.active_record["label"] == "Name" and studio.inspector.currentWidget() is studio.properties
    assert studio.detail_status.toolTip()
    print("PASS report", kind, len(entries), dict(report.counts()), report.passes, round(report.seconds, 3), flush=True)


def check(session, app, directory, actions=False):
    title = session.titles[0]
    wait_for(lambda: capture.session_windows(session).get(title))
    source = "real · Linux AT-SPI"
    if sys.platform == "win32":
        source = "real · Windows " + ("Java Access Bridge" if session.java_bridge else "UI Automation")
        capture.adapter().show_window(session, title)
    if actions:
        check_actions(session, title)
        if session.kind == "qt":
            check_collections(session, title)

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
                    platform = capture.adapter()
                    platform.show_window(session, title)
                    if platform.clicked_window(point)[0] != session.pid:
                        # Windows can deny foreground activation after a long scan.
                        # Raise only our verified lab, without forcing focus or moving it.
                        handle = platform.fixture_handle(session, title)
                        platform.user32.SetWindowPos(handle, 0, 0, 0, 0, 0, 0x13)
                QTest.qWait(220)
                target = clicked_target(point)
                assert target, "The lab field is covered or no longer at its measured position"
                selected, window = target
                assert selected.id == session.id and window == title
                studio.arm_pick(live=live)
                pointer_click(point, session)
                wait_for(lambda: not studio.pick_armed and studio.session and studio.session.id == session.id)
                if live:
                    wait_for(lambda: studio.live_seen and studio.scan_report.passes >= 2)
                    assert any(row["role"] == "textbox" and row["label"] == "Name" for row in studio.catalog.records)
                    studio.stop_live()
                    wait_for(lambda: studio.job is None)
                    check_report(studio, directory, session.kind)
                else:
                    wait_for(lambda: studio.job is None)
                    assert studio.active_record and studio.active_record["label"] == "Name", studio.statusBar().currentMessage()
                assert studio.source == source, studio.source
            if actions:
                if "text" in studio.record_actions(studio.active_record):
                    for value in ("Inspector edit", "Sample"):
                        studio.action_text.setPlainText(value)
                        QTest.keyClick(studio.action_text, C.Qt.Key_Return)
                        assert studio.job is not None
                        wait_for(lambda: studio.job is None)
                        assert studio.active_record["properties"]["value"]["value"] == value
                studio.start_action(studio.active_record, "expand", "not a branch")
                wait_for(lambda: studio.job is None)
                assert "İşlem tamamlanamadı." in studio.action_feedback.text()
                assert "İşlem tamamlanamadı." in studio.log.toPlainText()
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
    parser.add_argument("--actions", action="store_true")
    args = parser.parse_args()
    session = IndependentLab(args.kind, args.pid)
    assert not any(target.pid == args.pid for target in registered_targets())
    assert all(getattr(session, attr) is None for attr in ("action_path", "inspector_path", "reader_socket"))
    app = W.QApplication([])
    app.setStyle("Fusion")
    try:
        check(session, app, args.evidence, args.actions)
        session.check()
    finally:
        session.close()


if __name__ == "__main__":
    main()
