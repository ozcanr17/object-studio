"""A real Windows desktop smoke test using only the harness fixtures."""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
from threading import Event
from time import perf_counter
from unittest.mock import patch

from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W
from PyQt5.QtTest import QTest

from object_studio import capture
from object_studio.catalog import display_role, key, observed, property_value
from object_studio.export import Preview
from object_studio.export_fields import CORE_FIELDS
from object_studio.field_picker import FieldPicker
from object_studio.objects import LARGE_LITERAL, LINE_WIDTH, load_objects, objects_file
from object_studio.ui import ALIAS_COLUMN, COLUMNS, DARK, CaptionBar, Studio


def wait_until(predicate, timeout=12000):
    for _ in range(timeout // 25):
        if predicate():
            return
        QTest.qWait(25)
    raise AssertionError("Timed out waiting for the desktop capture")


def click(widget):
    assert widget.isEnabled() and widget.isVisible(), widget.text()
    QTest.mouseClick(widget, C.Qt.LeftButton)


def switch_page(studio, page):
    tabs = studio.pages.tabBar()
    QTest.mouseClick(tabs, C.Qt.LeftButton, pos=tabs.tabRect(studio.pages.indexOf(page)).center())
    assert studio.pages.currentWidget() is page


def native_click(session, title, target):
    platform = capture.adapter()
    raw, _ = platform.snapshot(session, title, Event())
    matches = [row for row in raw if row["label"] == target[0] and
               row["role"] == target[1] and row["rect"] and
               row["props"]["visible"].get("value") is True]
    assert len(matches) == 1, target
    x, y, width, height = matches[0]["rect"]
    handle = platform.windows(session)[title]
    activated = platform.show_window(session, title)
    QTest.qWait(100)
    cursor = (int(x + width / 2), int(y + height / 2))
    platform.user32.SetCursorPos(*cursor)
    assert platform.owner(handle) == session.pid
    pointed, foreground = platform.pick_scope(session, cursor)
    assert pointed == title, (target, activated, cursor, handle, foreground, platform.pick_scope(session)[0])
    platform.user32.mouse_event(2, 0, 0, 0, 0)
    QTest.qWait(125)
    platform.user32.mouse_event(4, 0, 0, 0, 0)
    QTest.qWait(125)
    return cursor


def accept_destination(studio, destination):
    with patch.object(studio, "choose_folder", return_value=str(destination)):
        click(studio.destination_button)


def records(studio, tab="", role="", title=""):
    return [row for row in studio.catalog.records if
            (not tab or row["tab"] == tab) and (not role or row["role"] == role) and
            (not title or row["label"] == title)]


def component(studio, label, role, tab="General", window="Settings Window"):
    matches = [row for row in studio.catalog.records if row["fixture"] == studio.session.kind
               and (row["label"], row["role"], row["tab"], row["window"]) == (label, role, tab, window)]
    assert len(matches) == 1, (label, role, tab, window, len(matches))
    return matches[0]


def apply_action(studio, target, action, value=""):
    studio.select_key(key(target))
    if studio.details.isHidden():
        click(studio.details_button)
    assert studio.action_tools[action].isVisible(), (target["label"], target["properties"])
    assert not studio.action_tools[action].icon().isNull()
    if action in ("text", "value"):
        studio.action_text.setPlainText(value)
    if action == "select":
        index = studio.action_choice.findText(value)
        assert index >= 0, value
        studio.action_choice.setCurrentIndex(index)
    if action in ("text", "value", "select"):
        click(studio.action_button)
    else:
        tool = studio.action_tools[action]
        assert tool.isEnabled()
        QTest.mouseClick(tool, C.Qt.LeftButton)
    wait_until(lambda: studio.job is None)
    assert ("Okundu" if action == "read" else "İşlem uygulandı") in studio.action_feedback.text() or (
        (action == "read" and "Okunan değer" in studio.action_feedback.text()) or (
            action in ("text", "clear") and "Düzenlenen değer güncellendi" in studio.action_feedback.text())), studio.action_feedback.text()


def show_studio(studio):
    if "--scaled-layout" in sys.argv:
        # Layout checks use Qt key events and widget grabs, without desktop capture.
        W.QApplication.setActiveWindow(studio)
        QTest.qWait(100)
        return
    studio.raise_()
    studio.activateWindow()
    QTest.qWait(150)
    platform = capture.adapter()
    desktop = platform.user32
    handle = int(studio.winId())
    if desktop.GetForegroundWindow() == handle:
        return
    # The test can be launched from a hidden console. Grant input focus only to
    # this test window by clicking verified blank space in the client header.
    desktop.SetWindowPos.argtypes = (wintypes.HWND, wintypes.HWND, ctypes.c_int,
                                    ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT)
    desktop.ClientToScreen.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.POINT))
    assert platform.owner(handle) == os.getpid()
    desktop.SetWindowPos(handle, -1, 0, 0, 0, 0, 0x13)
    try:
        QTest.qWait(80)
        header = studio.findChild(CaptionBar)
        assert header is not None
        y = header.height() // 2
        location = next((C.QPoint(x, y) for x in range(header.width() - 16, 0, -4)
                         if header.childAt(x, y) is None), None)
        assert location is not None, "No blank space in the Studio header"
        point = header.mapTo(studio, location)
        scale = studio.devicePixelRatioF()
        target = wintypes.POINT(round(point.x() * scale), round(point.y() * scale))
        assert desktop.ClientToScreen(handle, ctypes.byref(target))
        assert desktop.GetAncestor(desktop.WindowFromPoint(target), 2) == handle
        desktop.SetCursorPos(target.x, target.y)
        desktop.mouse_event(2, 0, 0, 0, 0)
        desktop.mouse_event(4, 0, 0, 0, 0)
        wait_until(lambda: desktop.GetForegroundWindow() == handle, timeout=2000)
    finally:
        desktop.SetWindowPos(handle, -2, 0, 0, 0, 0, 0x13)


def capture_image(studio, evidence, name):
    if isinstance(studio, W.QMainWindow):
        show_studio(studio)
    else:
        W.QApplication.processEvents()
    assert studio.isVisible()
    assert studio.grab().save(str(evidence / name))


def assert_option_popup(studio, evidence):
    show_studio(studio)
    tool = studio.action_tools["select"]
    assert tool.isVisible() and tool.isEnabled()
    QTest.mouseClick(tool, C.Qt.LeftButton)
    choice = studio.action_choice
    view = choice.view()
    wait_until(view.isVisible, timeout=1000)
    assert choice.count() == 64
    viewport = view.viewport()
    visible_rows = sum(view.visualRect(choice.model().index(row, 0)).intersects(viewport.rect())
                       for row in range(choice.count()))
    assert 1 <= visible_rows <= 10, visible_rows
    scroll = view.verticalScrollBar()
    assert scroll.isVisible() and scroll.maximum() > scroll.minimum()
    screenshot = "windows-inspector-option-popup-{}.png".format(studio.session.kind)
    assert view.window().grab().save(str(evidence / screenshot))
    point = viewport.rect().center()
    event = G.QWheelEvent(C.QPointF(point), C.QPointF(viewport.mapToGlobal(point)),
                          C.QPoint(), C.QPoint(0, -120), C.Qt.NoButton,
                          C.Qt.NoModifier, C.Qt.NoScrollPhase, False)
    before = scroll.value()
    W.QApplication.sendEvent(viewport, event)
    wait_until(lambda: scroll.value() > before, timeout=1000)
    scroll.setValue(scroll.maximum())
    last = choice.model().index(choice.count() - 1, 0)
    QTest.qWait(360)
    QTest.mouseMove(viewport, view.visualRect(last).center())
    QTest.mouseClick(viewport, C.Qt.LeftButton, pos=view.visualRect(last).center())
    assert not view.isVisible() and choice.currentIndex() == last.row()
    click(studio.action_button)
    wait_until(lambda: studio.job is None)
    assert "İşlem uygulandı" in studio.action_feedback.text()


def assert_alias_style(studio, state, color):
    assert studio.alias.property("editState") == state
    assert studio.alias.palette().color(G.QPalette.Text).name() == color


def use_field_dialog(studio, interact):
    errors = []

    def interact_with_dialog():
        dialog = W.QApplication.activeModalWidget()
        try:
            interact(dialog, dialog.findChild(FieldPicker))
        except Exception as error:
            errors.append(error)
            if dialog:
                dialog.reject()

    C.QTimer.singleShot(100, interact_with_dialog)
    click(studio.edit_fields_button)
    if errors:
        raise errors[0]


def check_export_fields(studio, destination, listed, evidence):
    provider = "AutomationElementIdentifiers.AutomationIdProperty"
    paths = {("label",), ("properties", "options"), ("observation", "provider_properties", provider)}
    studio.field_mode.setCurrentIndex(studio.field_mode.findData("selected"))

    def choose(dialog, picker):
        rows = {path: row for path, row, _ in picker.entries}
        assert len(rows) >= 30
        assert ("label",) in picker.selection() and ("properties", "options") not in picker.selection()
        assert "özgün etiket" in rows[("label",)].toolTip(0)
        assert "otomasyon kimliği" in rows[("observation", "provider_properties", provider)].toolTip(0)
        click(picker.uncheck_visible)
        apply = dialog.findChild(W.QDialogButtonBox).button(W.QDialogButtonBox.Ok)
        assert not apply.isEnabled()
        picker.query.setText("automationid")
        assert not rows[("observation", "provider_properties", provider)].isHidden()
        assert rows[("label",)].isHidden()
        picker.query.clear()
        for path in sorted(paths):
            picker.tree.setCurrentItem(rows[path])
            QTest.keyClick(picker.tree, C.Qt.Key_Space)
        assert picker.selection() == paths and apply.isEnabled()
        assert dialog.grab().save(str(evidence / "windows-export-field-picker.png"))
        click(apply)

    use_field_dialog(studio, choose)
    assert studio.export_field_selection == paths
    with patch.object(studio, "prompt_text", return_value=("inventory_fields", True)):
        click(studio.preview_button)
    assert "object-studio-field-selection" in studio.code_payload
    assert "component_001 = " in studio.code_payload and listed["alias"] not in studio.code_payload
    accept_destination(studio, destination)
    with patch.object(studio, "confirm_dialog", return_value=True):
        click(studio.write_button)
    saved = destination / "inventory_fields_objects.sikuli" / "inventory_fields_objects.py"
    document = runpy.run_path(str(saved))["OBJECTS"]
    assert {tuple(path) for path in document["selected_fields"]} == paths
    record, = document["components"]
    assert record == {"label": "Inventory List", "properties": {"options": listed["properties"]["options"]},
                      "observation": {"provider_properties": {
                          provider: listed["observation"]["provider_properties"][provider]}}}
    studio.field_mode.setCurrentIndex(studio.field_mode.findData("all"))
    assert studio.export_files is None
    print("PASS selective objects export · nested provider field, keyboard checks, search and exact payload")


def check_catalog_review(studio, evidence):
    # Exercise duplicate names on an in-memory copy of the reopened fixture data.
    switch_page(studio, studio.components_page)
    wait_until(lambda: studio.review_button.isVisible())
    studio.field_mode.setCurrentIndex(studio.field_mode.findData("core"))
    first, second = studio.catalog.records[:2]
    second["alias"] = first["alias"]
    studio.rebuild()
    with patch.object(studio, "prompt_text", return_value=("review", True)):
        studio.prepare_export(mode_override="catalog")
    assert studio.export_review.isVisible()
    switch_page(studio, studio.components_page)
    studio.search.setText("no matching components")
    assert not studio.items

    def inspect():
        dialog = W.QApplication.activeModalWidget()
        category = dialog.findChild(W.QComboBox)
        category.setCurrentIndex(category.findData("duplicate_alias"))
        rows = dialog.findChild(W.QTableWidget)
        visible = [row for row in range(rows.rowCount()) if not rows.isRowHidden(row)]
        assert len(visible) >= 2
        rows.setCurrentCell(visible[1], 0)
        assert dialog.grab().save(str(evidence / "windows-catalog-review.png"))
        QTest.keyClick(rows, C.Qt.Key_Return)

    C.QTimer.singleShot(100, inspect)
    click(studio.review_button)
    assert studio.active_record is second and studio.search.text() == ""
    studio.alias.selectAll()
    QTest.keyClicks(studio.alias, "unique_review_name")
    click(studio.apply_alias_button)
    assert second["alias"] == "unique_review_name"
    assert not any(row is second and code == "duplicate_alias" for row, code in studio.findings)
    assert studio.export_files is None
    second["locator"] = dict(first["locator"])
    studio.rebuild()
    studio.switch_component_view()
    studio.select_row(next(i for i in range(studio.table.rowCount()) if studio.record_at(i) is second))
    with patch.object(studio, "prompt_text", return_value=("review", True)):
        click(studio.export_button)
    assert studio.export_findings and all(row is second for row, _ in studio.export_findings)

    def inspect_preview():
        dialog = W.QApplication.activeModalWidget()
        category = dialog.findChild(W.QComboBox)
        category.setCurrentIndex(category.findData("ambiguous"))
        dialog.accept()

    C.QTimer.singleShot(100, inspect_preview)
    click(studio.export_review)
    assert studio.active_record is second and studio.inspector.currentWidget() is studio.locator
    assert studio.record_actions(second) == () and not studio.reveal_button.isEnabled()
    print("PASS catalog review · filtered navigation and alias correction")


def check_names_and_save(studio, destination, evidence):
    row = observed({"window": "Settings Window", "role": "textbox", "label": "",
                    "properties": {"caption": property_value("Serial Number", "supported")}},
                   "qt", "synthetic test")
    row["alias"] = ""
    files = objects_file("reopened", [row], core=True)
    Preview(destination, files).write()
    path = destination / next(iter(files))
    original = path.read_bytes()
    with patch.object(studio, "open_catalog_path", return_value=str(path)):
        click(studio.open_button)
    assert {code for _, code in studio.findings} == {"missing_label", "missing_alias"}
    studio.select_key(key(row))
    assert studio.suggest_name_button.isVisible()
    click(studio.suggest_name_button)
    assert studio.active_record["display_label"] == "Serial Number"
    assert studio.active_record["alias"].endswith("_serial_number_textbox")
    assert not studio.findings and not studio.suggest_name_button.isVisible()
    assert key(studio.active_record) == key(row)
    assert studio.active_record["label"] == ""
    capture_image(studio, evidence, "windows-catalog-suggested-label.png")
    with patch.object(studio, "confirm_dialog", return_value=True):
        QTest.keyClick(studio, C.Qt.Key_S, C.Qt.ControlModifier)
    saved, = load_objects(path).records
    assert saved["alias"] == studio.active_record["alias"] and saved["display_label"] == "Serial Number"
    backup, = path.parent.glob(path.name + ".*.bak")
    assert backup.read_bytes() == original
    print("PASS missing names · inferred only when requested, saved to opened catalog with backup")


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
        assert studio.windowFlags() & C.Qt.FramelessWindowHint
        assert not studio.mask().isEmpty()
        for control in studio.caption_controls.values():
            assert control.size() == C.QSize(34, 30) and not control.icon().isNull()
        for control in (studio.open_button, studio.settings_button):
            assert not control.text() and control.accessibleName() and not control.icon().isNull()
        click(studio.caption_controls["maximize"])
        QTest.qWait(80)
        assert studio.isMaximized() and studio.mask().isEmpty()
        assert studio.caption_controls["maximize"].accessibleName() == "Geri Yükle"
        click(studio.caption_controls["maximize"])
        QTest.qWait(80)
        assert not studio.isMaximized() and studio.size() == expected
        for widget in (studio.pick_button, studio.live_button, studio.search, studio.list_view, studio.export_button):
            top = widget.mapTo(studio, C.QPoint(0, 0))
            assert studio.rect().contains(C.QRect(top, widget.size())), widget.objectName()
        assert studio.details.isVisible() and studio.list_view.currentWidget() is studio.empty
        assert studio.empty_title.text() == "Nesne listesi boş"
        if not scaled_layout:
            font_name = studio.font_family
            font_size = studio.font_size
            font_style = studio.font_style

            def save_settings():
                dialog = W.QApplication.activeModalWidget()
                assert dialog.windowFlags() & C.Qt.FramelessWindowHint
                assert dialog.findChild(W.QLabel, "dialogTitle").text() == "Görünüm Ayarları"
                family = dialog.findChild(W.QComboBox, "fontFamily")
                face = dialog.findChild(W.QComboBox, "fontWeight")
                assert {"Segoe UI", "Inter", "IBM Plex Sans", "Geist Sans", "Noto Sans", "Roboto"} <= {family.itemText(i) for i in range(family.count())}
                assert all(family.findText(name) < 0 for name in ("Consolas", "Open Sans", "DejaVu Sans Mono"))
                family.setCurrentText("Inter")
                assert [face.itemText(i) for i in range(face.count())] == ["Regular", "Medium"]
                face.setCurrentText("Medium")
                dialog.findChild(W.QSpinBox).setValue(16)
                dialog.findChild(W.QDoubleSpinBox).setValue(0.7)
                capture_image(dialog, evidence, "windows-appearance-settings.png")
                dialog.findChild(W.QDialogButtonBox).button(W.QDialogButtonBox.Save).click()

            C.QTimer.singleShot(100, save_settings)
            click(studio.settings_button)
            assert (studio.font_family, studio.font_style, studio.font_size) == ("Inter", "Medium", 16)
            assert studio.settings.value("font_points", type=int) == 16
            assert studio.highlight_ms == 700
            assert studio.settings.value("font_style") == "Medium"
            studio.set_typography(font_name, font_size, font_style)
            print("PASS Typography · local font selection, size and persistent settings")

            child_folder = destination / "ornek_proje"
            child_folder.mkdir()

            def select_directory():
                dialog = W.QApplication.activeModalWidget()
                assert dialog.windowFlags() & C.Qt.FramelessWindowHint
                picker = dialog.findChild(W.QFileDialog)
                capture_image(dialog, evidence, "windows-themed-folder.png")
                file_name = picker.findChild(W.QLineEdit, "fileNameEdit")
                file_name.setFocus()
                file_name.setText(child_folder.name)
                picker.accept()

            C.QTimer.singleShot(100, select_directory)
            chosen_folder = studio.choose_folder("Kayıt klasörünü seçin", str(destination))
            assert chosen_folder and Path(chosen_folder).resolve() == child_folder.resolve(), chosen_folder
            print("PASS Themed shell · icon toolbar and frameless appearance and folder dialogs")
        assert not hasattr(studio, "launch") and not hasattr(studio, "theme_button") and not hasattr(studio, "scan_button")
        assert [studio.navigation.headerItem().text(index) for index in range(2)] == ["Nesne", "Tür"]
        assert not studio.navigation.header().isHidden()
        assert studio.statusBar().height() >= 30
        tab_height = studio.pages.tabBar().tabRect(0).height()
        assert studio.search.font().pixelSize() == 13 and tab_height <= 30, (studio.search.font().pixelSize(), tab_height)
        show_studio(studio)
        QTest.keyClick(studio, C.Qt.Key_F1)
        assert studio.pages.currentWidget() is studio.help_page
        assert "Python adı" in studio.help_text.toPlainText()
        assert "Klavye kısayolları" in studio.help_text.toPlainText()
        assert "Ctrl+1" in studio.help_text.toPlainText() and "Ctrl+2" in studio.help_text.toPlainText()
        assert "open-qt.bat" not in studio.help_text.toPlainText() and "open-javafx.sh" not in studio.help_text.toPlainText()
        assert 0.75 <= studio.help_text.width() / studio.help_page.width() <= 0.85
        capture_image(studio, evidence, "windows-turkish-help{}.png".format("-150" if scaled_layout else ""))
        switch_page(studio, studio.components_page)
        if scaled_layout:
            screen = app.primaryScreen()
            print("Desktop logical geometry: {} × {}, device pixel ratio: {}".format(
                screen.geometry().width(), screen.geometry().height(), screen.devicePixelRatio()))
            assert screen.devicePixelRatio() >= 1.5
            assert studio.size().width() <= screen.availableGeometry().width()
            assert studio.size().height() <= screen.availableGeometry().height()
            capture_image(studio, evidence, "windows-table-150.png")
            switch_page(studio, studio.history_page)
            studio.history.setCurrentWidget(studio.compare_table.parentWidget())
            assert studio.compare_values["before"].isVisible() and studio.compare_values["after"].isVisible()
            assert studio.reference_open.isVisible() and not studio.compare_button.isEnabled()
            capture_image(studio, evidence, "windows-comparison-150.png")
            studio.close()
            print("PASS GUI-02 · real window at 150% Qt scaling, readable table controls and Turkish help")
            return

        sessions = []
        try:
            qt = capture.FixtureSession("qt")
            sessions.append(qt)
            studio.set_target(qt)
            title = qt.titles[0]
            platform = capture.adapter()
            wait_until(lambda: bool(platform.windows(qt)))
            show_studio(studio)
            foreground = platform.user32.GetForegroundWindow()
            QTest.keyClick(studio, C.Qt.Key_1, C.Qt.ControlModifier)
            assert studio.pick_armed
            assert platform.user32.GetForegroundWindow() == foreground
            native_click(qt, title, ("Name", "Edit"))
            wait_until(lambda: studio.job is None and not studio.pick_armed)
            assert len(studio.catalog.records) == 1 and studio.active_record["label"] == "Name", (
                [(row["label"], row["role"]) for row in studio.catalog.records],
                studio.statusBar().currentMessage())
            assert "Nesne eklendi" in studio.statusBar().currentMessage()
            first_identity = key(studio.active_record)
            show_studio(studio)
            click(studio.pick_button)
            native_click(qt, title, ("Name", "Edit"))
            wait_until(lambda: studio.job is None and not studio.pick_armed)
            assert len(studio.catalog.records) == 1 and key(studio.active_record) == first_identity
            assert "Nesne seçildi" in studio.statusBar().currentMessage()
            print("PASS Pick on open fixture · add once, select existing, preserve focus when armed")
            show_studio(studio)
            started = perf_counter()
            QTest.keyClick(studio, C.Qt.Key_2, C.Qt.ControlModifier)
            assert studio.pick_armed and not studio.live
            native_click(qt, title, ("Name", "Edit"))
            wait_until(lambda: studio.live and len(studio.catalog.records) > 1)
            show_studio(studio)
            QTest.keyClick(studio, C.Qt.Key_2, C.Qt.ControlModifier)
            assert not studio.live
            wait_until(lambda: studio.job is None)
            duration = perf_counter() - started
            assert studio.source == "real · Windows UI Automation", studio.validation.toPlainText()
            assert records(studio, "General", "textbox", "Name")[0]["properties"]["value"]["value"] == "Sample"
            assert all(row["role"] == "tabitem" for row in records(studio, "Advanced"))
            assert records(studio, "General", "checkbox", "Enabled")[0]["properties"]["selected"]["value"] is True
            assert records(studio, "General", "checkbox", "Enabled")[0]["properties"]["caption"]["value"] == "Enabled"
            assert not records(studio, "General", "label", "Enabled")
            assert not records(studio, "General", "label", "Name")
            assert records(studio, "General", "textbox", "Name")[0]["properties"]["caption"]["value"] == "Name"
            assert records(studio, "General", "textbox", "Status")[0]["properties"]["read_only"]["value"] is True
            assert studio.tab_summary.text().endswith("General")
            ordered = [studio.record_at(i)["label"] for i in range(studio.table.rowCount())]
            assert ordered.index("Name") < ordered.index("Description") < ordered.index("Status")
            assert [studio.table.horizontalHeaderItem(i).text() for i in range(studio.table.columnCount())] == list(COLUMNS)
            assert studio.list_view.currentWidget() is studio.navigation and studio.table.rowCount() == len(studio.catalog.records)
            assert studio.navigation.columnWidth(1) < studio.navigation.columnWidth(0)
            node = next(node for i, node in studio.nav_items.items() if studio.items[i]["label"] == "Name")
            assert node.parent().text(0) == "General"
            studio.navigation.scrollToItem(node)
            QTest.mouseClick(studio.navigation.viewport(), C.Qt.LeftButton,
                             pos=studio.navigation.visualItemRect(node).center())
            assert studio.active_record["label"] == "Name" and studio.detail_title.text() == "Name"
            assert not studio.inspector.isTabVisible(studio.inspector.indexOf(studio.options_page))
            assert not studio.inspector.isTabVisible(studio.inspector.indexOf(studio.data_page))
            studio.select_key(key(component(studio, "Status", "textbox")))
            assert studio.action_panel.isHidden()
            apply_action(studio, component(studio, "Name", "textbox"), "text", "Qt Inspector Örnek")
            assert studio.summary_text.text().endswith("Qt Inspector Örnek")
            assert component(studio, "Name", "textbox")["properties"]["apply_confirmation"]["value"] == "unconfirmed"
            apply_action(studio, component(studio, "Name", "textbox"), "read")
            assert "Qt Inspector Örnek" in studio.action_feedback.text()
            apply_action(studio, component(studio, "Apply", "button"), "click")
            assert component(studio, "Status", "textbox")["properties"]["value"]["value"] == "Applied: Qt Inspector Örnek"
            assert component(studio, "Name", "textbox")["properties"]["apply_confirmation"]["value"] == "confirmed"
            apply_action(studio, component(studio, "Name", "textbox"), "clear")
            assert component(studio, "Name", "textbox")["properties"]["value"]["value"] == ""
            assert component(studio, "Name", "textbox")["properties"]["apply_confirmation"]["value"] == "pending"
            apply_action(studio, component(studio, "Name", "textbox"), "read")
            assert studio.action_feedback.isVisible() and studio.action_feedback.text().endswith("(boş metin)")
            apply_action(studio, component(studio, "Enabled", "checkbox"), "uncheck")
            assert component(studio, "Enabled", "checkbox")["properties"]["selected"]["value"] is False
            apply_action(studio, component(studio, "Enabled", "checkbox"), "read")
            assert studio.action_feedback.isVisible() and studio.action_feedback.text().endswith("İşaretli değil")
            apply_action(studio, component(studio, "Enabled", "checkbox"), "check")
            assert component(studio, "Enabled", "checkbox")["properties"]["selected"]["value"] is True
            apply_action(studio, component(studio, "Enabled", "checkbox"), "read")
            assert studio.action_feedback.text().endswith("İşaretli")
            assert studio.summary_text.text() == "Durum · İşaretli"
            capture_image(studio, evidence, "windows-inspector-action-tools.png")
            apply_action(studio, component(studio, "Extended", "radio"), "click")
            apply_action(studio, component(studio, "Extended", "radio"), "read")
            assert studio.action_feedback.isVisible() and studio.action_feedback.text().endswith("Seçili")
            studio.start_action({"window": "Settings Window"}, "navigate", "Appearance")
            wait_until(lambda: studio.job is None)
            colors = component(studio, "Foreground sample", "label", "Appearance")["properties"]
            assert colors["foreground"]["value"] == "#ffffff" and colors["background"]["value"] == "#a52336"
            apply_action(studio, component(studio, "Next color", "button", "Appearance"), "click")
            color = component(studio, "Foreground sample", "label", "Appearance")
            assert color["properties"]["background"]["value"] == "#ffa347"
            assert color["properties"]["background_family"]["value"] == "Orange"
            assert color["properties"]["foreground_family"]["value"] == "Gray"
            studio.select_key(key(color))
            studio.inspector.setCurrentWidget(studio.properties)
            swatch = next(studio.properties.topLevelItem(index) for index in range(studio.properties.topLevelItemCount())
                          if studio.properties.topLevelItem(index).text(1).startswith("Orange · #ffa347"))
            assert not swatch.icon(1).isNull()
            studio.properties.scrollToItem(swatch, W.QAbstractItemView.PositionAtCenter)
            capture_image(studio, evidence, "windows-compact-color-families.png")
            with patch.object(studio, "prompt_text", return_value=("color_sample", True)):
                click(studio.export_button)
            assert "{} alan".format(len(CORE_FIELDS)) in studio.export_summary.text()
            assert 'u"value": u"#ffa347"' in studio.code_payload
            assert 'u"value": u"Orange"' in studio.code_payload
            capture_image(studio, evidence, "windows-core-color-preview.png")
            switch_page(studio, studio.components_page)
            day = component(studio, "Delivery Date", "date", "Appearance")
            apply_action(studio, day, "value", "2026-03-05")
            apply_action(studio, component(studio, "Delivery Date", "date", "Appearance"), "read")
            assert "2026-03-05" in studio.action_feedback.text()
            studio.start_action({"window": "Settings Window"}, "navigate", "General")
            wait_until(lambda: studio.job is None)
            apply_action(studio, component(studio, "Open Secondary Window", "button"), "click")
            assert component(studio, "Name", "textbox", "", "Secondary Window")["availability"] == "observed"
            apply_action(studio, component(studio, "Name", "textbox", "", "Secondary Window"), "text", "Second Qt")
            assert studio.summary_text.text().endswith("Second Qt")
            apply_action(studio, component(studio, "Reset", "button"), "click")
            assert qt.titles[1] not in platform.windows(qt)
            studio.select_key(key(component(studio, "Name", "textbox")))
            click(studio.view_button)
            assert studio.list_view.currentWidget() is studio.table and studio.details.isVisible()
            left, right = studio.columns.sizes()
            assert 58 <= 100 * left / (left + right) <= 62, (left, right)
            studio.columns.moveSplitter(left - 84, 1)
            saved_table_split = studio.columns.sizes()[0]
            click(studio.view_button)
            click(studio.view_button)
            assert abs(studio.columns.sizes()[0] - saved_table_split) <= 8
            print("PASS CAP-02/MOD-03 · Qt UIA, visual order and paired fields ({:.2f}s)".format(duration))

            studio.search.setText("METIN ALANI")
            assert studio.table.rowCount() > 0 and {row["role"] for row in studio.items} == {"textbox"}
            studio.search.setText("Name")
            studio.role.setCurrentIndex(studio.role.findData("textbox"))
            assert studio.table.rowCount() >= 1
            studio.select_key(key(records(studio, "General", "textbox", "Name")[0]))
            show_studio(studio)
            studio.table.setFocus()
            QTest.keyClick(studio.table, C.Qt.Key_F2)
            wait_until(lambda: isinstance(W.QApplication.focusWidget(), W.QLineEdit), timeout=1000)
            edit = W.QApplication.focusWidget()
            assert edit is not None and edit.isVisible()
            assert edit is studio.alias
            committed = studio.active_record["alias"]
            theme = DARK
            assert_alias_style(studio, "clean", theme["text"])
            for control in (studio.copy_alias_button, studio.apply_alias_button, studio.discard_alias_button):
                assert control.isVisible() and control.accessibleName() and not control.text() and not control.icon().isNull()
            assert studio.copy_alias_button.isEnabled()
            assert not studio.apply_alias_button.isEnabled() and not studio.discard_alias_button.isEnabled()
            edit.selectAll()
            QTest.keyClicks(edit, component(studio, "Description", "textbox")["alias"])
            QTest.keyClick(edit, C.Qt.Key_Return)
            assert_alias_style(studio, "error", theme["error"])
            assert studio.alias_error_tip.isVisible() and "zaten kullanılıyor" in studio.alias_error_tip.text()
            assert studio.alias_error_tip.height() > 0
            assert studio.grab().save(str(evidence / "windows-inspector-alias-error.png"))
            assert studio.active_record["alias"] == committed
            wait_until(lambda: studio.alias.property("editState") == "dirty" and studio.alias_error_tip.isHidden(), timeout=2500)
            edit.selectAll()
            QTest.keyClicks(edit, "2invalid")
            QTest.keyClick(edit, C.Qt.Key_Return)
            assert_alias_style(studio, "error", theme["error"])
            assert "Küçük harf" in studio.alias_error_tip.text()
            QTest.keyClick(edit, C.Qt.Key_Escape)
            assert_alias_style(studio, "clean", theme["text"])
            assert studio.alias.text() == committed and studio.alias_error_tip.isHidden()
            edit.selectAll()
            QTest.keyClicks(edit, "canceled_name")
            assert studio.active_record["alias"] == committed
            assert_alias_style(studio, "dirty", theme["warning"])
            assert studio.apply_alias_button.isEnabled() and studio.discard_alias_button.isEnabled()
            capture_image(studio, evidence, "windows-inspector-alias-draft.png")
            click(studio.discard_alias_button)
            assert studio.alias.text() == committed and not studio.apply_alias_button.isEnabled()
            assert_alias_style(studio, "clean", theme["text"])
            studio.alias.selectAll()
            QTest.keyClicks(studio.alias, "fixture_sample_name")
            assert studio.active_record["alias"] == committed
            click(studio.apply_alias_button)
            assert_alias_style(studio, "clean", theme["text"])
            assert studio.table.item(studio.table.currentRow(), ALIAS_COLUMN).text() == "fixture_sample_name"
            click(studio.copy_alias_button)
            assert W.QApplication.clipboard().text() == "fixture_sample_name"
            assert studio.table.item(studio.table.currentRow(), 0).text() == "Name"
            studio.search.clear()
            studio.role.setCurrentIndex(0)
            studio.table.sortItems(ALIAS_COLUMN, C.Qt.DescendingOrder)
            assert studio.selected_records()[0]["alias"] == "fixture_sample_name"
            studio.table.sortItems(0, C.Qt.AscendingOrder)
            capture_image(studio, evidence, "windows-table-dark.png")
            assert studio.size() == expected
            if studio.details.isHidden():
                click(studio.details_button)
            assert studio.details.isVisible() and studio.alias.text() == "fixture_sample_name"
            studio.columns.setSizes([840, 340])
            click(studio.details_button)
            assert studio.details.isHidden()
            print("PASS GUI-01/GUI-02 · Turkish table, sorting, search, help, inline alias edit, dark UI and optional details")

            show_studio(studio)
            click(studio.pick_button)
            native_click(qt, title, ("Enabled", "CheckBox"))
            wait_until(lambda: studio.job is None and not studio.pick_armed)
            assert studio.active_record and studio.active_record["label"] == "Enabled", studio.statusBar().currentMessage()
            print("PASS Pick Element · fixture-scoped desktop click and selected table row")
            show_studio(studio)
            click(studio.pick_button)
            platform.show_window(qt, title)
            wait_until(lambda: studio.pick_has_fixture)
            platform.user32.keybd_event(0x1b, 0, 0, 0)
            try:
                wait_until(lambda: not studio.pick_armed, timeout=1500)
            finally:
                platform.user32.keybd_event(0x1b, 0, 2, 0)
            assert "iptal" in studio.statusBar().currentMessage().lower()
            print("PASS Pick cancellation with Escape in foreground fixture")

            show_studio(studio)
            click(studio.pick_button)
            platform.show_window(qt, title)
            wait_until(lambda: studio.pick_has_fixture)
            show_studio(studio)
            wait_until(lambda: not studio.pick_armed)
            assert "iptal" in studio.statusBar().currentMessage().lower()
            studio.run_scan(studio.active_title)
            studio.cancel()
            wait_until(lambda: studio.job is None)
            assert "iptal" in studio.statusBar().currentMessage().lower()
            studio.active_title = qt.titles[1]
            studio.run_scan(studio.active_title)
            wait_until(lambda: studio.job is None)
            assert "kapalı" in studio.validation.toPlainText()
            studio.active_title = title
            print("PASS GUI-03 · background scan cancellation and visible unavailable-window error")

            show_studio(studio)
            panel_rect = studio.columns.geometry()
            click(studio.live_button)
            assert studio.pick_armed and not studio.live
            assert studio.columns.geometry() == panel_rect
            native_click(qt, title, ("Lists", "TabItem"))
            wait_until(lambda: studio.live)
            wait_until(lambda: studio.live and
                       any(row["label"] == "Inventory List" for row in studio.catalog.records))
            wait_until(lambda: studio.job is None)
            studio.live_tick()
            assert studio.status_activity.currentWidget() is studio.progress
            assert studio.progress.cycle.state() == C.QAbstractAnimation.Running
            assert studio.progress.cycle.duration() == 2700
            assert studio.columns.geometry() == panel_rect
            displayed_tools = [tool for tool in studio.action_tools.values() if tool.isVisible()]
            assert displayed_tools and all(tool.width() >= tool.sizeHint().width() for tool in displayed_tools)
            assert studio.grab().save(str(evidence / "windows-live-status.png"))
            list_props = next(row["properties"] for row in studio.catalog.records
                              if row["label"] == "Inventory List" and row["role"] == "list")
            combo_props = next(row["properties"] for row in studio.catalog.records
                               if row["label"] == "Inventory Option" and row["role"] == "combobox")
            assert list_props["options_coverage"]["value"] == "complete" and len(list_props["options"]["value"]) == 64
            assert combo_props["options_coverage"]["value"] == "complete" and len(combo_props["options"]["value"]) == 64
            assert combo_props["selection"]["value"] == combo_props["options"]["value"][:1]
            assert combo_props["control_variant"]["value"] == "comboboxlist"
            assert display_role(component(studio, "Theme", "combobox", "Appearance")) == "combobox"
            assert display_role(component(studio, "Inventory List", "list", "Lists")) == "list"
            combo_filter = studio.role.findData("comboboxlist")
            assert combo_filter >= 0
            studio.role.setCurrentIndex(combo_filter)
            assert {row["label"] for row in studio.items} == {"Inventory Option"}
            assert studio.role.currentText() == "comboboxlist"
            studio.role.setCurrentIndex(0)
            native_click(qt, title, ("Validation", "TabItem"))
            wait_until(lambda: studio.live and
                       any(row["label"] == "Numeric Value" for row in studio.catalog.records))
            disabled = next(row for row in studio.catalog.records if row["label"] == "Disabled Field"
                            and row["role"] == "textbox")
            assert disabled["properties"]["enabled"]["value"] is False
            numeric = component(studio, "Numeric Value", "textbox", "Validation")
            assert numeric["properties"]["caption_tooltip"]["value"] == "Number used by this validation example."
            assert "1–9 digits" in numeric["properties"]["tooltip"]["value"]
            studio.select_key(key(numeric))
            studio.inspector.setCurrentWidget(studio.properties)
            capture_image(studio, evidence, "windows-inspector-tooltips.png")
            reference = component(studio, "Field", "textbox", "Validation")
            assert reference["properties"]["caption"]["value"] == "Reference Note"
            assert reference["alias"].endswith("reference_note_textbox")
            native_click(qt, title, ("Graphics", "TabItem"))
            wait_until(lambda: studio.live and
                       any(row["role"] == "canvas" for row in studio.catalog.records))
            canvas = next(row for row in studio.catalog.records if row["role"] == "canvas")
            assert canvas["properties"]["shapes"]["status"] == "unsupported"
            assert canvas["properties"]["rendered_colors"]["value"]["Circle"] == "#2c63cf"
            show_studio(studio)
            click(studio.live_button)
            wait_until(lambda: studio.job is None)
            switch_page(studio, studio.history_page)
            studio.history.setCurrentWidget(studio.compare_table.parentWidget())
            click(studio.reference_take)
            click(studio.compare_button)
            assert studio.comparison["changes"] == []
            raw, _ = platform.snapshot(qt, title, Event())
            canvas_role, = [row["role"] for row in raw if row["label"] == "Geometry canvas"]
            native_click(qt, title, ("Geometry canvas", canvas_role))
            studio.run_scan(title)
            wait_until(lambda: studio.job is None)
            show_studio(studio)
            click(studio.compare_button)
            changes = studio.comparison["changes"]
            index, = [index for index, change in enumerate(changes)
                      if change.get("field") == "rendered_colors"
                      and change["locator"]["accessible_name"] == "Geometry canvas"]
            assert changes[index]["before"]["value"]["Circle"] == "#2c63cf"
            assert changes[index]["after"]["value"]["Circle"] == "#ee923e"
            studio.compare_table.setCurrentCell(index, 0)
            assert "#2c63cf" in studio.compare_values["before"].toPlainText()
            assert "#ee923e" in studio.compare_values["after"].toPlainText()
            assert studio.compare_table.item(index, 1).text() == "Geometry canvas"
            click(studio.compare_copy)
            report = json.loads(W.QApplication.clipboard().text())
            assert report["changes"] == changes
            assert report["current"]["count"] == len(studio.catalog.records)
            capture_image(studio, evidence, "windows-fixture-comparison.png")
            print("PASS native canvas pixel samples · captured reference, observed color change and copied JSON report")
            switch_page(studio, studio.components_page)
            apply_action(studio, component(studio, "Reset Shapes", "button", "Graphics"), "click")
            canvas = component(studio, "Geometry canvas", "canvas", "Graphics")
            assert canvas["properties"]["rendered_colors"]["value"]["Circle"] == "#2c63cf"
            apply_action(studio, canvas, "read")
            assert "#2c63cf" in studio.action_feedback.text()
            show_studio(studio)
            click(studio.live_button)
            native_click(qt, title, ("Advanced", "TabItem"))
            wait_until(lambda: studio.live and
                       len([row for row in studio.catalog.records if row["tab"] == "Advanced"
                            and row["role"] == "textbox" and row["label"] == "Name"]) == 2)
            wait_until(lambda: any(row["tab"] == "Advanced › Profiles" and row["label"] == "Mode"
                                   for row in studio.catalog.records))
            native_click(qt, title, ("Defaults", "TabItem"))
            wait_until(lambda: any(row["tab"] == "Advanced › Defaults" and row["label"] == "Mode"
                                   for row in studio.catalog.records))
            assert studio.tab_summary.text().endswith("Advanced › Defaults")
            nested = [row for row in studio.catalog.records if row["label"] == "Mode" and row["fixture"] == "qt"]
            assert len(nested) == 2 and all(row["role"] == "textbox" and not row["ambiguous"] for row in nested)
            assert {row["alias"] for row in nested} == {
                "qt_settings_window_advanced_profiles_mode_textbox", "qt_settings_window_advanced_defaults_mode_textbox"}
            studio.select_key(key(next(row for row in nested if row["tab"].endswith("Defaults"))))
            capture_image(studio, evidence, "windows-inspector-nested-mode.png")
            assert studio.table_summary.text().startswith("Canlı · ")
            assert len(studio.live_seen) > 0
            native_click(qt, title, ("Remove / Recreate", "Button"))
            wait_until(lambda: any(row["panel"] == "Panel B" and row["role"] == "textbox" and
                                   row["availability"] == "unavailable" for row in studio.catalog.records))
            native_click(qt, title, ("Remove / Recreate", "Button"))
            wait_until(lambda: any(row["panel"] == "Panel B" and row["role"] == "textbox" and
                                   row["availability"] == "observed" for row in studio.catalog.records))
            native_click(qt, title, ("General", "TabItem"))
            native_click(qt, title, ("Open Secondary Window", "Button"))
            wait_until(lambda: studio.live and
                       any(row["window"] == "Secondary Window" and row["availability"] == "observed"
                           for row in studio.catalog.records))
            show_studio(studio)
            click(studio.live_button)
            assert not studio.live and "Eklendi" in studio.validation.toPlainText()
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
            assert table["headers"]["value"] == ["ID", "Name", "Category", "Value"]
            inventory_table = records(studio, "Lists", "table", "Inventory Table")[0]
            click(studio.view_button)
            studio.select_key(key(inventory_table))
            if studio.details.isHidden():
                click(studio.details_button)
            studio.inspector.setCurrentWidget(studio.data_page)
            assert studio.cells.rowCount() == 40
            assert studio.data_summary.text() == "160 / 160 hücre · Tam"
            studio.cells.sortItems(4, C.Qt.DescendingOrder)
            assert studio.cells.item(0, 4).text() == "200"
            studio.data_row.setValue(40)
            studio.data_column.setValue(2)
            studio.locate_cell()
            assert studio.cells.currentItem().text() == "Inventory Item 40"
            studio.copy_cell()
            assert W.QApplication.clipboard().text() == "Inventory Item 40"
            studio.copy_table("csv")
            assert W.QApplication.clipboard().text().startswith("Satır,ID,Name,Category,Value")
            studio.copy_table("json")
            assert '"Inventory Item 40"' in W.QApplication.clipboard().text()
            capture_image(studio, evidence, "windows-inspector-data.png")
            print("PASS Inspector · full Qt options without scrolling, nested tabs, 160 cells, sort, source lookup and copy")

            studio.active_title = title
            native_click(qt, title, ("Lists", "TabItem"))
            studio.run_scan(studio.active_title)
            wait_until(lambda: studio.job is None)
            for name, role in (("Inventory Option", "combobox"), ("Inventory List", "list")):
                target = component(studio, name, role, "Lists")
                value = target["properties"]["options"]["value"][-1]
                if role == "list":
                    studio.select_key(key(target))
                    assert studio.inspector.currentWidget() is studio.options_page
                    QTest.keyClicks(studio.option_search, "ornek 64")
                    assert studio.option_count.text() == "1 / 64 seçenek"
                    assert not studio.options.item(63).isHidden() and studio.options.item(0).isHidden()
                    capture_image(studio, evidence, "windows-inspector-option-search.png")
                    studio.option_search.clear()
                    assert studio.option_count.text() == "64 seçenek" and not studio.options.item(0).isHidden()
                    assert_option_popup(studio, evidence)
                    print("PASS option search and popup · max 10 visible, wheel scroll and last of 64 applied")
                else:
                    studio.select_key(key(target))
                    assert "qt_settings_window_lists_comboboxlist_inventory_option_item_ornek_04_long_multi_word" in studio.options.item(3).toolTip()
                    apply_action(studio, target, "select", value)
                assert component(studio, name, role, "Lists")["properties"]["selection"]["value"] == [value]
                apply_action(studio, target, "read")
                assert "64 seçenek" in studio.action_feedback.text() and value in studio.action_feedback.text()
            target = component(studio, "Inventory Table", "table", "Lists")
            apply_action(studio, target, "read")
            assert "40 satır × 4 sütun · 160 hücre" in studio.action_feedback.text()
            assert {name for name, tool in studio.action_tools.items() if tool.isVisible()} == {"read", "check_value"}
            capture_image(studio, evidence, "windows-inspector-actions.png")
            print("PASS Qt Inspector actions · edit, click, select, dynamic tabs and second-window refresh")
            studio.select_key(key(known_list))
            if studio.details.isHidden():
                click(studio.details_button)
            native_click(qt, title, ("Lists", "TabItem"))
            studio.run_scan(studio.active_title)
            wait_until(lambda: studio.job is None)
            listed = records(studio, "Lists", "list", "Inventory List")[0]
            native_click(qt, title, ("General", "TabItem"))
            show_studio(studio)
            studio.select_key(key(listed))
            click(studio.reveal_button)
            wait_until(lambda: studio.job is None and studio.statusBar().currentMessage().startswith("Gösteriliyor · "))
            assert studio.open_tabs[title] == "Lists"
            handle = capture.adapter().windows(qt)[title]
            assert W.QApplication.primaryScreen().grabWindow(handle).save(str(evidence / "windows-object-highlight.png"))
            print("PASS Qt Show · opens the target tab and highlights the verified record")
            show_studio(studio)
            with patch.object(studio, "prompt_text", return_value=("inventory", True)):
                click(studio.export_button)
            assert "Temel alanlar" in studio.export_summary.text()
            assert studio.code.lineWrapMode() == W.QPlainTextEdit.WidgetWidth
            assert '    u"label": u"Inventory List",\n' in studio.code_payload
            assert studio.destination_button.isEnabled() and not studio.write_button.isEnabled()
            capture_image(studio, evidence, "windows-export-readable-preview.png")
            accept_destination(studio, destination)
            saved = destination / "inventory_objects.sikuli" / "inventory_objects.py"
            assert not saved.exists() and 'u"options":' not in studio.code_payload
            assert studio.export_location.text() == str(saved)
            assert studio.export_jump.count() == 1
            studio.export_jump.setCurrentIndex(0)
            studio.export_jump.activated.emit(0)
            assert studio.output.currentWidget() is studio.code
            assert studio.code.textCursor().block().text().endswith((" = {", " = {}((".format(LARGE_LITERAL)))
            with patch.object(studio, "confirm_dialog", return_value=True):
                click(studio.write_button)
            exported = load_objects(saved).records
            assert len(exported) == 1 and exported[0]["label"] == "Inventory List"
            assert exported[0]["identity_candidates"]
            assert exported[0]["observation"]["address"]["tree_path"]
            assert key(exported[0]) == key(listed)
            assert exported[0]["tab_order"] == listed["tab_order"]
            assert exported[0]["properties"]["selection"] == listed["properties"]["selection"]
            assert runpy.run_path(str(saved))["OBJECTS"]["profile"] == "core"
            assert "provider_properties" not in exported[0]["observation"]
            assert studio.output.currentWidget() is studio.code
            assert studio.export_location.text() == str(saved) and "Dosya kaydedildi" in studio.export_note.text()
            with patch.object(G.QDesktopServices, "openUrl", return_value=True) as open_url:
                click(studio.open_export_button)
            assert Path(open_url.call_args[0][0].toLocalFile()) == saved.parent
            capture_image(studio, evidence, "windows-export-readable-saved.png")
            print("PASS default core export · locator, identity, list selection, reopen and saved path")
            check_export_fields(studio, destination, listed, evidence)

            switch_page(studio, studio.components_page)
            swing = capture.FixtureSession("swing")
            sessions.append(swing)
            studio.set_target(swing)
            wait_until(lambda: bool(platform.windows(swing)))
            studio.run_scan(studio.active_title)
            wait_until(lambda: studio.job is None)
            assert "Java Access Bridge" in studio.source, studio.validation.toPlainText()
            assert records(studio, "General", "textbox", "Name")[-1]["properties"]["value"]["value"] == "Sample"
            assert any(row["fixture"] == "swing" and row["availability"] == "hidden" for row in records(studio))
            assert all(row["role"] == "tabitem" for row in records(studio, "Advanced") if row["fixture"] == "swing")
            assert component(studio, "Apply", "button")["properties"]["caption"]["value"] == "Apply changes"
            assert not records(studio, "General", "label", "Apply changes")
            swing_list = next(row for row in studio.catalog.records if row["fixture"] == "swing" and
                              row["role"] == "list" and row["label"] == "Inventory List")
            assert len(swing_list["properties"]["options"]["value"]) == 64
            swing_table = next(row for row in studio.catalog.records if row["fixture"] == "swing" and row["role"] == "table")
            assert len(swing_table["properties"]["cells"]["value"]) == 160
            assert swing_table["properties"]["headers"]["value"] == ["ID", "Name", "Category", "Value"]
            swing_name = next(row for row in studio.catalog.records if row["fixture"] == "swing" and
                              row["role"] == "textbox" and row["label"] == "Name")
            apply_action(studio, swing_name, "text", "Swing Inspector Örnek")
            assert component(studio, "Name", "textbox")["properties"]["apply_confirmation"]["value"] == "unconfirmed"
            assert studio.summary_text.text().endswith("Swing Inspector Örnek")
            apply_action(studio, swing_name, "read")
            assert "Swing Inspector Örnek" in studio.action_feedback.text()
            apply_action(studio, component(studio, "Enabled", "checkbox"), "read")
            assert studio.action_feedback.isVisible() and studio.action_feedback.text().endswith("İşaretli")
            apply_action(studio, component(studio, "Standard", "radio"), "read")
            assert studio.action_feedback.isVisible() and studio.action_feedback.text().endswith("Seçili")
            apply_action(studio, component(studio, "Apply", "button"), "click")
            assert component(studio, "Status", "textbox")["properties"]["value"]["value"] == "Applied: Swing Inspector Örnek"
            assert component(studio, "Name", "textbox")["properties"]["apply_confirmation"]["value"] == "confirmed"
            studio.start_action({"window": "Settings Window"}, "navigate", "Appearance")
            wait_until(lambda: studio.job is None)
            apply_action(studio, component(studio, "Next color", "button", "Appearance"), "click")
            assert component(studio, "Foreground sample", "label", "Appearance")["properties"]["background"]["value"] == "#ffa347"
            studio.start_action({"window": "Settings Window"}, "navigate", "General")
            wait_until(lambda: studio.job is None)
            apply_action(studio, component(studio, "Open Secondary Window", "button"), "click")
            assert component(studio, "Name", "textbox", "", "Secondary Window")["availability"] == "observed"
            show_studio(studio)
            secondary = component(studio, "Name", "textbox", "", "Secondary Window")
            studio.select_key(key(secondary))
            click(studio.live_button)
            native_click(swing, swing.titles[1], ("Apply", "push button"))
            wait_until(lambda: studio.live and {row["window"] for row in studio.catalog.records
                       if row["fixture"] == "swing" and key(row) in studio.live_seen}
                       == {"Settings Window", "Secondary Window"})
            show_studio(studio)
            click(studio.live_button)
            wait_until(lambda: studio.job is None)
            assert component(studio, "Name", "textbox")["availability"] == "observed"
            print("PASS Live Capture · main and secondary windows are discovered together")
            studio.active_title = swing.titles[0]
            show_studio(studio)
            native_click(swing, swing.titles[0], ("Lists", "page tab"))
            studio.run_scan(studio.active_title)
            wait_until(lambda: studio.job is None)
            for name, role in (("Inventory Option", "combobox"), ("Inventory List", "list")):
                target = component(studio, name, role, "Lists")
                if role == "combobox":
                    assert display_role(target) == "comboboxlist", target["properties"].get("control_variant")
                value = target["properties"]["options"]["value"][-1]
                if role == "combobox":
                    studio.select_key(key(target))
                    assert_option_popup(studio, evidence)
                else:
                    apply_action(studio, target, "select", value)
                assert value in component(studio, name, role, "Lists")["properties"]["selection"]["value"]
                apply_action(studio, target, "read")
                assert "64 seçenek" in studio.action_feedback.text() and value in studio.action_feedback.text()
            target = component(studio, "Inventory Table", "table", "Lists")
            apply_action(studio, target, "read")
            assert "40 satır × 4 sütun · 160 hücre" in studio.action_feedback.text()
            before = key(component(studio, "Inventory List", "list", "Lists"))
            component(studio, "Name", "textbox")["alias"] = "manual_swing_name"
            with patch.object(studio, "prompt_text", return_value=("Envanter", True)):
                studio.rename_scope(("swing", "Settings Window", "Lists"))
            with patch.object(studio, "prompt_text", return_value=("Swing Ayarları", True)):
                studio.rename_scope(("swing", "Settings Window", ""))
            renamed = component(studio, "Inventory List", "list", "Lists")
            assert key(renamed) == before and "swing_ayarlari_envanter_" in renamed["alias"]
            assert component(studio, "Name", "textbox")["alias"] == "manual_swing_name"
            assert any(node.text(0) == "Swing Ayarları · Swing"
                       for node in (studio.navigation.topLevelItem(i)
                                    for i in range(studio.navigation.topLevelItemCount())))
            apply_action(studio, renamed, "select", renamed["properties"]["options"]["value"][0])
            assert component(studio, "Inventory List", "list", "Lists")["alias"] == renamed["alias"]
            show_studio(studio)
            native_click(swing, swing.titles[0], ("Advanced", "page tab"))
            native_click(swing, swing.titles[0], ("Defaults", "page tab"))
            studio.run_scan(studio.active_title)
            wait_until(lambda: studio.job is None)
            assert component(studio, "Mode", "textbox", "Advanced › Defaults")["properties"]["value"]["value"] == "Defaults"
            assert studio.tab_summary.text().endswith("Advanced › Defaults")
            nested = component(studio, "Mode", "textbox", "Advanced › Defaults")
            native_click(swing, swing.titles[0], ("General", "page tab"))
            show_studio(studio)
            studio.select_key(key(nested))
            click(studio.reveal_button)
            wait_until(lambda: studio.highlight.isVisible())
            assert studio.open_tabs[swing.titles[0]] == "Advanced › Defaults"
            native_click(swing, swing.titles[0], ("Validation", "page tab"))
            swing_rows = capture.scan(swing, swing.titles[0], Event())[0]
            number = next(row for row, _, _ in swing_rows if row["label"] == "Numeric Value" and row["role"] == "textbox")
            assert number["properties"]["caption_tooltip"]["value"] == "Number used by this validation example."
            assert "1–9 digits" in number["properties"]["tooltip"]["value"]
            native_click(swing, swing.titles[0], ("General", "page tab"))
            wait_until(lambda: not studio.highlight.isVisible(), timeout=2500)
            print("PASS Swing Show · opens the exact nested tab")
            print("PASS Swing Inspector actions · edit, click, select, nested tabs and catalog rename")
            studio.select_key(key(swing_name))
            studio.inspector.setCurrentWidget(studio.properties)
            capture_image(studio, evidence, "windows-table-details.png")
            click(studio.repository_button)
            assert {"qt", "swing"} <= {row["fixture"] for row in studio.items}
            print("PASS WIN-01/02 LAB-03 CAP-05 · real Swing Java Access Bridge with hidden and yet undiscovered states")

            output_parent = (Path(tempfile.mkdtemp(prefix="objects-", dir=str(evidence)))
                             if "--objects-evidence" in sys.argv else destination)
            switch_page(studio, studio.export_page)
            studio.mode.setCurrentIndex(studio.mode.findData("catalog"))
            studio.field_mode.setCurrentIndex(studio.field_mode.findData("all"))
            with patch.object(studio, "prompt_text", return_value=("playground", True)):
                click(studio.preview_button)
            assert "manual_swing_name" in studio.code.toPlainText()
            accept_destination(studio, output_parent)
            catalog_file = output_parent / "playground_objects.sikuli" / "playground_objects.py"
            assert catalog_file.name in studio.diff.toPlainText() and not catalog_file.exists()
            capture_image(studio, evidence, "windows-objects-export.png")
            with patch.object(studio, "confirm_dialog", return_value=True):
                click(studio.write_button)
            assert list(catalog_file.parent.iterdir()) == [catalog_file]
            exported = load_objects(catalog_file).records
            assert len(exported) == len(studio.catalog.records)
            lines = catalog_file.read_text(encoding="utf-8").splitlines()
            assert sum(line.endswith(" = {}((".format(LARGE_LITERAL)) for line in lines) == len(exported)
            assert max(map(len, lines)) <= LINE_WIDTH
            assert studio.export_jump.count() == len(exported)
            assert {"qt", "swing"} == {row["fixture"] for row in exported}
            assert all(row["observation"].get("provider_properties") for row in exported)
            assert any(row["properties"].get("background_family", {}).get("value") == "Orange" for row in exported)
            print("PASS full objects catalog · {} components · {}".format(len(exported), catalog_file))

            offline = Studio(C.QSettings(str(destination / "offline.ini"), C.QSettings.IniFormat))
            try:
                offline.show()
                QTest.qWait(100)
                with patch.object(offline, "open_catalog_path", return_value=str(catalog_file)):
                    click(offline.open_button)
                assert offline.session is None and offline.table.rowCount() == len(offline.catalog.records) > 0
                assert offline.navigation.isVisible() and offline.details.isVisible()
                switch_page(offline, offline.history_page)
                offline.history.setCurrentWidget(offline.compare_table.parentWidget())
                with patch.object(offline, "open_catalog_path", return_value=str(catalog_file)):
                    click(offline.reference_open)
                click(offline.compare_button)
                assert offline.comparison["reference"]["file"] == catalog_file.name
                assert offline.comparison["changes"] == []
                switch_page(offline, offline.components_page)
                print("PASS Turkish workflow · saved catalog browsable without a running fixture")
                offline.select_key(key(exported[0]))
                component_label = offline.active_record["label"]

                def choose_english():
                    dialog = app.activeModalWidget()
                    assert dialog is not None
                    languages = dialog.findChild(W.QComboBox, "languageChoice")
                    languages.setCurrentIndex(languages.findData("en"))
                    dialog.accept()

                C.QTimer.singleShot(100, choose_english)
                click(offline.settings_button)
                assert offline.language == "en" and offline.settings.value("language") == "en"
                assert offline.pages.tabText(0) == "Objects"
                assert offline.table.horizontalHeaderItem(ALIAS_COLUMN).text() == "Python name"
                assert offline.active_record["label"] == component_label
                assert offline.view_button.text() == "Table View"
                assert "Keyboard shortcuts" in offline.help_text.toPlainText()
                assert offline.history.tabText(2) == "Comparison"
                assert offline.comparison["reference"]["file"] == catalog_file.name
                capture_image(offline, evidence, "windows-inspector-english.png")
                switch_page(offline, offline.export_page)
                offline.field_mode.setCurrentIndex(offline.field_mode.findData("selected"))

                def review_english_fields(dialog, picker):
                    rows = {path: row for path, row, search_key in picker.entries}
                    assert "Original label" in rows[("label",)].toolTip(0)
                    assert picker.tree.headerItem().text(1) == "Key path"
                    assert dialog.grab().save(str(evidence / "windows-export-field-picker-en.png"))
                    dialog.reject()

                use_field_dialog(offline, review_english_fields)
                assert offline.export_field_selection is None
                offline.switch_language("tr")
                assert offline.pages.tabText(0) == "Nesneler"
                assert offline.active_record["label"] == component_label
                print("PASS Turkish/English live language switch · selection, help and source label")
                check_catalog_review(offline, evidence)
                check_names_and_save(offline, destination, evidence)
            finally:
                offline.close()
            switch_page(studio, studio.components_page)
            awt = capture.FixtureSession("awt")
            sessions.append(awt)
            studio.set_target(awt)
            wait_until(lambda: bool(platform.windows(awt)))
            studio.run_scan(awt.titles[0])
            wait_until(lambda: studio.job is None)
            assert studio.source == "real · Windows Java Access Bridge", studio.validation.toPlainText()
            name = component(studio, "Name", "textbox", "")
            assert name["properties"]["value"]["value"] == "Sample"
            assert name["observation"]["address"]["tree_path"] and name["identity_candidates"]
            assert component(studio, "Enabled", "checkbox", "")["properties"]["selected"]["value"] is True
            assert name["properties"]["foreground"]["source"] == "AWT AccessibleComponent"
            assert capture.available_actions(awt, name) == ("read",)
            apply_action(studio, name, "read")
            assert "Sample" in studio.action_feedback.text()
            capture_image(studio, evidence, "windows-inspector-awt.png")
            mode = component(studio, "Mode", "combobox", "")
            apply_action(studio, mode, "read")
            assert [studio.options.item(i).text() for i in range(studio.options.count())] == ["Default", "Alternative"]
            assert mode["properties"]["selection"]["value"] == ["Default"]
            assert mode["properties"]["options_coverage"]["value"] == "complete"
            studio.inspector.setCurrentWidget(studio.options_page)
            assert "AWT Choice" in studio.option_source.text()
            click(studio.copy_options_button)
            assert W.QApplication.clipboard().text().splitlines() == ["Default", "Alternative"]
            capture_image(studio, evidence, "windows-awt-options.png")
            studio.option_search.setText("alter")
            click(studio.copy_options_button)
            assert W.QApplication.clipboard().text() == "Alternative"
            studio.option_search.clear()
            status = component(studio, "Status", "label", "")
            assert status["properties"]["background_family"]["value"] == "Red"
            native_click(awt, awt.titles[0], ("Apply", "push button"))
            show_studio(studio)
            apply_action(studio, status, "read")
            status = component(studio, "Status", "label", "")
            assert status["properties"]["background_family"]["value"] == "Green"
            assert status["properties"]["value"]["value"] == "Applied: Sample"
            studio.inspector.setCurrentWidget(studio.properties)
            capture_image(studio, evidence, "windows-awt-status.png")
            canvas = component(studio, "Color canvas", "canvas", "")
            apply_action(studio, canvas, "read")
            assert canvas["properties"]["rendered_colors"]["value"]["Circle"] == "#0000ff"
            studio.inspector.setCurrentWidget(studio.properties)
            capture_image(studio, evidence, "windows-awt-pixels.png")
            print("PASS AWT Choice, status color transition and rendered circle pixel")
            print("PASS standard Java AWT fixture · native JAB tree path, identity candidates, text and checkbox")
            if os.environ.get("OBJECT_STUDIO_JAVAFX_NATIVE") == "1":
                javafx = capture.FixtureSession("javafx")
                sessions.append(javafx)
                studio.set_target(javafx)
                wait_until(lambda: javafx.titles[0] in capture.adapter().windows(javafx))
                studio.run_scan(javafx.titles[0])
                wait_until(lambda: studio.job is None)
                number = component(studio, "Numeric Value", "textbox", "Validation")
                assert number["properties"]["value"]["value"] == "12"
                assert number["properties"]["tooltip"]["value"] == "Enter 1 to 9 digits (0 to 9)."
                assert capture.available_actions(javafx, number) == ("read",)
                apply_action(studio, number, "read")
                assert "12" in studio.action_feedback.text()
                print("PASS JavaFX · real Windows UI Automation read, tooltip and launch")
        finally:
            studio.close()
            for session in sessions:
                session.close()
            app.processEvents()


if __name__ == "__main__":
    main()
