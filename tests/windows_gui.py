"""A real Windows desktop smoke test using only the harness fixtures."""
import os
from pathlib import Path
import sys
import sys
import tempfile
from threading import Event
from unittest.mock import patch

from PyQt5 import QtCore as C, QtWidgets as W
from PyQt5.QtTest import QTest

from object_studio import capture
from object_studio.catalog import key
from object_studio.export import CATALOG, EXAMPLE, PYTHON
from object_studio.ui import Studio


def wait_until(predicate, timeout=12000):
    for _ in range(timeout // 25):
        if predicate():
            return
        QTest.qWait(25)
    raise AssertionError("Timed out waiting for the desktop capture")


def click(widget):
    assert widget.isEnabled(), widget.text()
    QTest.mouseClick(widget, C.Qt.LeftButton)


def native_click(session, title, target):
    platform = capture.adapter()
    raw, _ = platform.snapshot(session, title, Event())
    matches = [row for row in raw if row["label"] == target[0] and
               row["role"] == target[1] and row["rect"] and
               row["props"]["visible"].get("value") is True]
    assert len(matches) == 1, target
    x, y, width, height = matches[0]["rect"]
    handle = platform.windows(session)[title]
    platform.show_window(session, title)
    QTest.qWait(100)
    cursor = (int(x + width / 2), int(y + height / 2))
    platform.user32.SetCursorPos(*cursor)
    assert platform.owner(handle) == session.pid
    assert platform.pick_scope(session, cursor)[0] == title
    platform.user32.mouse_event(2, 0, 0, 0, 0)
    QTest.qWait(125)
    platform.user32.mouse_event(4, 0, 0, 0, 0)
    QTest.qWait(125)


def accept_destination(studio, destination):
    with patch.object(W.QFileDialog, "getExistingDirectory", return_value=str(destination)):
        click(studio.destination_button)


def records(studio, tab="", role="", title=""):
    return [row for row in studio.catalog.records if
            (not tab or row["tab"] == tab) and (not role or row["role"] == role) and
            (not title or row["label"] == title)]


def show_studio(studio):
    studio.raise_()
    studio.activateWindow()
    QTest.qWait(150)


def capture_image(studio, evidence, name):
    show_studio(studio)
    assert studio.isVisible()
    assert studio.grab().save(str(evidence / name))


def main():
    assert os.name == "nt"
    C.QCoreApplication.setAttribute(C.Qt.AA_EnableHighDpiScaling)
    C.QCoreApplication.setAttribute(C.Qt.AA_UseHighDpiPixmaps)
    app = W.QApplication([])
    app.setStyle("Fusion")
    evidence = Path(".evidence").resolve()
    evidence.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        destination = Path(temporary)
        studio = Studio(C.QSettings(str(destination / "settings.ini"), C.QSettings.IniFormat))
        scaled_layout = "--scaled-layout" in sys.argv
        expected = C.QSize(1180, 620) if scaled_layout else C.QSize(1280, 720)
        studio.resize(expected)
        studio.show()
        QTest.qWait(150)
        assert studio.size() == expected
        for widget in (studio.fixture, studio.project_button, studio.tree, studio.alias, studio.write_button):
            top = widget.mapTo(studio, C.QPoint(0, 0))
            assert studio.rect().contains(C.QRect(top, widget.size())), widget.objectName()
        if scaled_layout:
            screen = app.primaryScreen()
            print("Desktop logical geometry: {} × {}, device pixel ratio: {}".format(
                screen.geometry().width(), screen.geometry().height(), screen.devicePixelRatio()))
            assert screen.devicePixelRatio() >= 1.5
            assert studio.size().width() <= screen.availableGeometry().width()
            assert studio.size().height() <= screen.availableGeometry().height()
            capture_image(studio, evidence, "windows-scale-150.png")
            studio.close()
            print("PASS GUI-02 · real window at 150% Qt scaling and readable toolbar/inspector geometry")
            return

        sessions = []
        try:
            click(studio.launch)
            qt = studio.session
            sessions.append(qt)
            title = qt.titles[0]
            platform = capture.adapter()
            wait_until(lambda: bool(platform.windows(qt)))
            click(studio.scan_button)
            wait_until(lambda: studio.job is None)
            assert studio.source == "real · Windows UI Automation", studio.validation.toPlainText()
            assert records(studio, "General", "textbox", "Name")[0]["properties"]["value"]["value"] == "Sample"
            assert not records(studio, "Advanced")
            assert records(studio, "General", "checkbox", "Enabled")[0]["properties"]["selected"]["value"] is True
            print("PASS CAP-02/MOD-03 · native Qt UIA tree, textbox value, selection and lazy tab availability")

            studio.search.setText("Name")
            studio.role.setCurrentIndex(studio.role.findData("textbox"))
            assert len(studio.items) == 1
            studio.select_key(key(records(studio, "General", "textbox", "Name")[0]))
            studio.alias.setFocus()
            studio.alias.selectAll()
            QTest.keyClicks(studio.alias, "fixture_sample_name")
            studio.search.clear()
            studio.role.setCurrentIndex(0)
            capture_image(studio, evidence, "windows-dark-1280.png")
            click(studio.theme_button)
            studio.columns.setSizes([270, 570, 335])
            capture_image(studio, evidence, "windows-light-1280.png")
            print("PASS GUI-01/GUI-02 · both themes, panel sizing, role filter, search and alias at 1280x720")

            show_studio(studio)
            click(studio.pick_button)
            native_click(qt, title, ("Enabled", "CheckBox"))
            wait_until(lambda: studio.job is None and not studio.pick_armed)
            assert studio.active_record and studio.active_record["label"] == "Enabled", studio.statusBar().currentMessage()
            print("PASS Pick Element · fixture-scoped desktop click and Inspector highlight")

            show_studio(studio)
            click(studio.pick_button)
            platform.show_window(qt, title)
            wait_until(lambda: studio.pick_has_fixture)
            show_studio(studio)
            wait_until(lambda: not studio.pick_armed)
            assert "canceled" in studio.statusBar().currentMessage().lower()
            click(studio.scan_button)
            studio.cancel()
            wait_until(lambda: studio.job is None)
            assert "canceled" in studio.statusBar().currentMessage().lower()
            studio.window_choice.setCurrentText(qt.titles[1])
            click(studio.scan_button)
            wait_until(lambda: studio.job is None)
            assert "closed" in studio.validation.toPlainText()
            studio.window_choice.setCurrentText(title)
            print("PASS GUI-03 · background scan cancellation and visible unavailable-window error")

            show_studio(studio)
            click(studio.live_button)
            wait_until(lambda: studio.job is None)
            native_click(qt, title, ("Lists", "TabItem"))
            wait_until(lambda: studio.live_catalog and
                       any(row["label"] == "Inventory List" for row in studio.live_catalog.records))
            native_click(qt, title, ("Inventory List", "List"))

            def option_count():
                return next(len(row["properties"]["options"]["value"]) for row in studio.live_catalog.records
                            if row["label"] == "Inventory List" and row["role"] == "list")

            for _ in range(24):
                count = option_count()
                if count == 64:
                    break
                pointer, _ = platform.point()
                assert platform.pick_scope(qt, pointer)[0] == title
                platform.user32.mouse_event(0x800, 0, 0, 0xFFFFFF88, 0)
                QTest.qWait(170)
                studio.live_tick()
                wait_until(lambda: option_count() > count)
            native_click(qt, title, ("Validation", "TabItem"))
            wait_until(lambda: studio.live_catalog and
                       any(row["label"] == "Numeric Value" for row in studio.live_catalog.records))
            disabled = next(row for row in studio.live_catalog.records if row["label"] == "Disabled Field"
                            and row["role"] == "textbox")
            assert disabled["properties"]["enabled"]["value"] is False
            native_click(qt, title, ("Graphics", "TabItem"))
            wait_until(lambda: studio.live_catalog and
                       any(row["role"] == "canvas" for row in studio.live_catalog.records))
            canvas = next(row for row in studio.live_catalog.records if row["role"] == "canvas")
            assert canvas["properties"]["shapes"]["status"] == "unsupported"
            native_click(qt, title, ("Advanced", "TabItem"))
            wait_until(lambda: studio.live_catalog and
                       len([row for row in studio.live_catalog.records if row["tab"] == "Advanced"
                            and row["role"] == "textbox" and row["label"] == "Name"]) == 2)
            native_click(qt, title, ("Remove / Recreate", "Button"))
            wait_until(lambda: any(row["panel"] == "Panel B" and row["role"] == "textbox" and
                                   row["availability"] == "unavailable" for row in studio.live_catalog.records))
            native_click(qt, title, ("Remove / Recreate", "Button"))
            wait_until(lambda: any(row["panel"] == "Panel B" and row["role"] == "textbox" and
                                   row["availability"] == "observed" for row in studio.live_catalog.records))
            native_click(qt, title, ("General", "TabItem"))
            native_click(qt, title, ("Open Secondary Window", "Button"))
            wait_until(lambda: studio.live_catalog and
                       any(row["window"] == "Secondary Window" for row in studio.live_catalog.records))
            show_studio(studio)
            click(studio.live_button)
            assert studio.live_pending is not None and "Added" in studio.validation.toPlainText()
            click(studio.merge_button)
            wait_until(lambda: studio.job is None)
            general_names = records(studio, "General", "textbox", "Name")
            assert len(general_names) == 1, [row["locator"] for row in general_names]
            assert records(studio, "General", "textbox", "Name")[0]["alias"] == "fixture_sample_name"
            assert {row["panel"] for row in records(studio, "Advanced", "textbox", "Name")} == {"Panel A", "Panel B"}
            assert any(row["label"] == "Name" and row["window"] == "Secondary Window" for row in records(studio))
            known_list = records(studio, "Lists", "list", "Inventory List")[0]
            options = known_list["properties"]["options"]["value"]
            assert len(options) == 64 and options[-1] == "Örnek 64 · Long multi word inventory option"
            table = records(studio, "Lists", "table", "Inventory Table")[0]["properties"]
            assert table["rows"]["value"] == 40 and table["columns"]["value"] == 4
            assert any(cell["label"] == "Inventory Item 40" for cell in table["cells"]["value"])
            print("PASS CAP-03/04/MOD-01/02 · Live Capture, repeat navigation, Unicode options, scopes and merge")

            studio.window_choice.setCurrentText(title)
            studio.select_key(key(known_list))
            studio.inspector.setCurrentWidget(studio.options)
            studio.options.item(63).setSelected(True)
            studio.mode.setCurrentIndex(studio.mode.findData("options"))
            click(studio.preview_button)
            accept_destination(studio, destination)
            assert "Örnek 64" in studio.code.toPlainText()
            assert not (destination / PYTHON).exists()
            with patch.object(W.QMessageBox, "question", return_value=W.QMessageBox.Yes):
                click(studio.write_button)
            assert (destination / CATALOG).is_file()
            assert "Örnek 64" in (destination / PYTHON).read_text(encoding="utf-8")
            studio.mode.setCurrentIndex(studio.mode.findData("all_options"))
            click(studio.preview_button)
            assert "_item_ornek_01" in studio.code.toPlainText() and "_item_ornek_64" in studio.code.toPlainText()
            studio.mode.setCurrentIndex(0)
            studio.select_key(key(records(studio, "General", "textbox", "Name")[0]))
            click(studio.export_button)
            assert "fixture_sample_name" in studio.code.toPlainText()
            extra = records(studio, "General", "button", "Reset")[0]
            for node, row in studio.items.values():
                if row is extra:
                    node.setSelected(True)
            assert len(studio.selected_records()) == 2
            click(studio.export_button)
            assert "qt_settings_window_general_reset_button" in studio.code.toPlainText()
            studio.mode.setCurrentIndex(studio.mode.findData("window"))
            click(studio.preview_button)
            assert "fixture_sample_name" in studio.code.toPlainText() and studio.preview is None
            click(studio.project_button)
            accept_destination(studio, destination)
            assert studio.preview, studio.validation.toPlainText()
            capture_image(studio, evidence, "windows-project-preview.png")
            with patch.object(W.QMessageBox, "question", return_value=W.QMessageBox.Yes):
                click(studio.write_button)
            assert (destination / EXAMPLE).is_file()
            assert list((destination / PYTHON.parent).glob("*.bak"))
            print("PASS EXP-01/02/04 · single, multi, window, selected options and project export through GUI")

            studio.fixture.setCurrentIndex(studio.fixture.findData("swing"))
            click(studio.launch)
            swing = studio.session
            sessions.append(swing)
            wait_until(lambda: bool(platform.windows(swing)))
            studio.scan_window()
            wait_until(lambda: studio.job is None)
            assert "Java Access Bridge" in studio.source, studio.validation.toPlainText()
            assert records(studio, "General", "textbox", "Name")[-1]["properties"]["value"]["value"] == "Sample"
            assert any(row["fixture"] == "swing" and row["availability"] == "hidden" for row in records(studio))
            assert not any(row["fixture"] == "swing" and row["tab"] == "Advanced" for row in records(studio))
            swing_list = next(row for row in studio.catalog.records if row["fixture"] == "swing" and
                              row["role"] == "list" and row["label"] == "Inventory List")
            assert len(swing_list["properties"]["options"]["value"]) == 64
            swing_table = next(row for row in studio.catalog.records if row["fixture"] == "swing" and row["role"] == "table")
            assert len(swing_table["properties"]["cells"]["value"]) == 160
            swing_name = next(row for row in studio.catalog.records if row["fixture"] == "swing" and
                              row["role"] == "textbox" and row["label"] == "Name")
            studio.select_key(key(swing_name))
            capture_image(studio, evidence, "windows-swing-accessibility.png")
            click(studio.repository_button)
            assert {"qt", "swing"} <= {row["fixture"] for _, row in studio.items.values()}
            print("PASS WIN-01/02 LAB-03 CAP-05 · real Swing Java Access Bridge with hidden and yet undiscovered states")
        finally:
            studio.close()
            for session in sessions:
                session.close()
            app.processEvents()


if __name__ == "__main__":
    main()
