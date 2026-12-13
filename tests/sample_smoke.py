"""Short desktop check for the two samples available in the Inspector."""
import argparse
import ctypes
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic, sleep
from unittest.mock import patch

from PyQt5 import QtCore as C, QtWidgets as W
from PyQt5.QtTest import QTest

from object_studio import capture
from object_studio.catalog import display_role, option_names
from object_studio.fixture_registry import registered_targets
from object_studio.ui import Studio


def wait_for(predicate):
    deadline = monotonic() + 12
    while monotonic() < deadline:
        value = predicate()
        if value:
            return value
        W.QApplication.processEvents()
        sleep(0.05)
    raise AssertionError("Fixture did not become ready")


def check(studio, kind, evidence):
    session = studio.session
    assert session is not None and session.kind == kind
    title = session.titles[0]
    wait_for(lambda: capture.session_windows(session).get(title))
    cancelled = Event()

    def get(label, role):
        rows, _, _, source = capture.scan(session, title, cancelled)
        matches = [row for row, _, _ in rows if row["label"] == label and row["role"] == role
                   and row["properties"]["visible"].get("value") is True]
        assert len(matches) == 1, (source, label, role)
        return matches[0]

    def value(record, name="value"):
        return record["properties"][name]["value"]

    def act(record, action, value=""):
        return capture.perform_action(session, record, action, value, cancelled)

    def check_editor(record, widget_type, configure, matched, *, tag=None, change=None):
        studio.select_key(capture.key(record))
        assert studio.action_tools["check_value"].isVisible(), (record["tab"], record["properties"])
        errors = []

        def fill():
            dialog = W.QApplication.activeModalWidget()
            try:
                form = dialog.findChild(W.QStackedWidget)
                editor = form.currentWidget()
                assert isinstance(editor, widget_type), (record["role"], type(editor))
                timeout = next(widget for widget in dialog.findChildren(W.QSpinBox) if widget is not editor)
                assert timeout.value() == 2
                timeout.setValue(8)
                configure(editor)
                if evidence and tag:
                    dialog.grab().save(str(evidence / (kind + "-" + tag + ".png")))
                dialog.findChild(W.QDialogButtonBox).button(W.QDialogButtonBox.Ok).click()
            except Exception as error:
                errors.append(error)
                if dialog is not None:
                    dialog.reject()

        C.QTimer.singleShot(0, fill)
        studio.action_tools["check_value"].click()
        if errors:
            raise errors[0]
        if change:
            assert studio.value_check is not None
            change()
        wait_for(lambda: studio.value_check is None)
        assert "Eşleşen değer · " + matched in studio.action_feedback.text(), studio.action_feedback.text()

    if kind == "javafx":
        studio.begin_live()
        wait_for(lambda: any(row["label"] == "Studio Inventory Lab" and row["tab"] == ""
                             and row["source"] == capture.FX_SCENE_SOURCE for row in studio.catalog.records))
        capture.open_fixture_tab(session, "Settings Window", "Advanced › Defaults", cancelled)
        wait_for(lambda: any(row["label"] == "Deployment inventory" and row["tab"] == "Advanced › Defaults"
                             and row["availability"] == "observed" for row in studio.catalog.records))
        capture.open_fixture_tab(session, "Settings Window", "Temperature", cancelled)

        def observed_progress(expected):
            return next((row for row in studio.catalog.records if row["role"] == "progressbar"
                         and row["tab"] == "Temperature" and row["source"] == capture.FX_SCENE_SOURCE
                         and row["availability"] == "observed" and value(row) == expected), None)

        wait_for(lambda: observed_progress(0.625))
        act(get("Simulated temperature", "slider"), "value", "30")
        gauge = wait_for(lambda: observed_progress(0.75))
        studio.stop_live()
        wait_for(lambda: studio.job is None)
        studio.select_key(capture.key(gauge))
        assert capture.available_actions(session, gauge) == ("read",)
        assert "0.75" in studio.summary_text.text() and not studio.reveal_button.isEnabled()
        studio.action_tools["read"].click()
        wait_for(lambda: studio.job is None and "0.75" in studio.action_feedback.text())
        if evidence:
            W.QApplication.processEvents()
            studio.grab().save(str(evidence / "javafx-scene-discovery.png"))
        act(get("Simulated temperature", "slider"), "value", "20")
        print("PASS javafx: live scene discovery, nested scope, and updated gauge value", flush=True)
        capture.open_fixture_tab(session, "Settings Window", "Temperature", cancelled)
        reading = get("Temperature", "label")
        units = get("Temperature Unit", "combobox")
        assert value(reading) == "20.00" and value(reading, "measurement_unit") == "°C"
        assert value(reading, "unit_selector") == "Temperature Unit"
        assert value(units, "unit_for") == "Temperature"
        assert units["alias"] == "javafx_settings_window_temperature_temperature_unit_button"
        assert units["locator"]["role"] == "combobox"
        assert value(units, "options") == ["°C", "°F", "K"]
        assert " °C" in studio.read_feedback(reading, summary=True)
        act(units, "select", "°F")
        reading = get("Temperature", "label")
        assert value(reading) == "68.00" and value(reading, "measurement_unit") == "°F"
        assert "68.00 °F" in studio.read_feedback(reading, summary=True)
        act(get("Simulated temperature", "slider"), "value", "25")
        assert value(get("Temperature", "label")) == "77.00"
        act(units, "select", "K")
        assert value(get("Temperature", "label")) == "298.15"
        assert value(get("Temperature", "label"), "measurement_unit") == "K"
        studio.run_scan(title)
        wait_for(lambda: studio.job is None)
        studio.select_key(capture.key(reading))
        assert "298.15 K" in studio.summary_text.text()
        if evidence:
            W.QApplication.processEvents()
            studio.grab().save(str(evidence / "temperature-inspector.png"))
            if sys.platform == "win32":
                handle = capture.adapter().windows(session)[title]
                assert W.QApplication.primaryScreen().grabWindow(handle).save(str(evidence / "temperature-fixture.png"))
        print("PASS javafx: linked inline units, scale conversions and dynamic temperature reading", flush=True)
        capture.open_fixture_tab(session, "Settings Window", "General", cancelled)
        studio.run_scan(title)
        wait_for(lambda: studio.job is None)
        name = get("Name", "textbox")
        studio.select_key(capture.key(name))
        studio.action_text.setPlainText("Submitted from Inspector")
        QTest.keyClick(studio.action_text, C.Qt.Key_Return)
        wait_for(lambda: studio.job is None)
        assert value(get("Name", "textbox")) == "Submitted from Inspector"
        studio.action_text.moveCursor(studio.action_text.textCursor().End)
        QTest.keyClick(studio.action_text, C.Qt.Key_Return, C.Qt.ShiftModifier)
        assert studio.job is None and studio.action_text.toPlainText().endswith("\n")
        assert studio.action_text.blockCount() == 2
        W.QApplication.setActiveWindow(studio)
        studio.action_text.setFocus()
        studio.action_text.selectAll()
        QTest.mouseClick(studio.breadcrumb, C.Qt.LeftButton)
        assert not studio.action_text.textCursor().hasSelection() and not studio.action_text.hasFocus(), (
            studio.action_text.textCursor().hasSelection(), W.QApplication.focusWidget())
        assert capture.key(studio.active_record) == capture.key(name)

        def fill_dialog():
            dialog = W.QApplication.activeModalWidget()
            picker = dialog.findChild(W.QSpinBox)
            assert picker.value() == 2
            picker.setValue(8)
            editor = dialog.findChild(W.QPlainTextEdit)
            editor.setPlainText("Changed in the sample")
            QTest.keyClick(editor, C.Qt.Key_Return)

        C.QTimer.singleShot(0, fill_dialog)
        studio.action_tools["check_value"].click()
        assert studio.value_check is not None and studio.job is None and studio.cancel_check_button.isVisible()
        if evidence:
            W.QApplication.processEvents()
            studio.grab().save(str(evidence / "javafx-value-check.png"))
        checkbox = get("Enabled", "checkbox")
        studio.select_key(capture.key(checkbox))
        assert studio.value_check and studio.action_tools["read"].isEnabled()
        act(name, "text", "Changed in the sample")
        wait_for(lambda: studio.value_check is None)
        assert "Eşleşen değer · Changed in the sample" in studio.action_feedback.text()
        assert studio.active_record["role"] == "checkbox"
        studio.start_value_check(checkbox, "selected", False, 2)
        act(checkbox, "uncheck")
        wait_for(lambda: studio.value_check is None)
        assert "Eşleşen değer · İşaretli değil" in studio.action_feedback.text()
        studio.start_value_check(name, "value", "Never", 15)
        studio.cancel_check_button.click()
        assert studio.value_check is None and not studio.cancel_check_button.isVisible()
        studio.start_value_check(name, "value", "Never", 15)
        studio.action_tools["read"].click()
        assert studio.value_check is None
        wait_for(lambda: studio.job is None)
        studio.start_value_check(name, "value", "Never", 1)
        wait_for(lambda: studio.value_check is None)
        assert studio.action_feedback.property("warning") and studio.feedback_timer.remainingTime() <= 5000
        assert studio.statusBar().currentMessage()
        assert "Beklenen: Never · Son okunan: Changed in the sample" in studio.action_feedback.text()
        wait_for(lambda: studio.action_feedback_row.isHidden() and not studio.statusBar().currentMessage())
        print("PASS javafx: expected value dialog, non-blocking check, cancel, timeout and edit shortcuts", flush=True)

    def fixture_image(name):
        if evidence and sys.platform == "win32":
            window = capture.adapter().windows(session)[title]
            pixmap = W.QApplication.primaryScreen().grabWindow(window)
            assert pixmap.save(str(evidence / (kind + "-" + name + ".png")))

    def outline_image(record, name):
        if not evidence or sys.platform != "win32":
            return
        from ctypes import wintypes
        window = capture.adapter().windows(session)[title]
        origin = wintypes.POINT()
        assert ctypes.windll.user32.ClientToScreen(wintypes.HWND(window), ctypes.byref(origin))
        image = W.QApplication.primaryScreen().grabWindow(window).toImage()
        bounds = record["observation"].get("provider_bounds") or record["observation"]["bounds"]
        if record["role"] == "window":
            expected = (0, 0, image.width(), image.height())
        else:
            x, y, width, height = bounds
            expected = (x - origin.x, y - origin.y, x + width - origin.x, y + height - origin.y)
        pixels = [(x, y) for y in range(0, image.height(), 2) for x in range(0, image.width(), 2)
                  if image.pixelColor(x, y).name() == "#ffdb39"]
        assert pixels, "No yellow outline"
        xs, ys = zip(*pixels)
        measured = (min(xs), min(ys), max(xs), max(ys))
        assert all(abs(edge - target) <= 6 for edge, target in zip(measured, expected)), (measured, expected)
        assert image.save(str(evidence / (kind + "-" + name + ".png")))

    target = get("Name", "textbox")
    act(target, "text", "Updated synthetic name")
    target = get("Name", "textbox")
    assert value(target) == "Updated synthetic name"
    assert value(target, "apply_confirmation") != "confirmed"
    if kind == "javafx":
        try:
            act(target, "verify", "1")
        except TimeoutError:
            pass
        else:
            raise AssertionError("A draft must not pass Apply verification")
    act(get("Apply", "button"), "click")
    snapshot = act(target, "verify", "5")
    verified, = [row for row, _, _ in snapshot[0] if row["alias"] == target["alias"]]
    assert value(verified, "applied_value") == "Updated synthetic name"
    studio.start_value_check(verified, "applied_value", "Updated synthetic name", 2)
    wait_for(lambda: studio.value_check is None)
    assert "Eşleşen değer · Updated synthetic name" in studio.action_feedback.text()
    check_box = get("Enabled", "checkbox")
    act(check_box, "uncheck")
    assert value(get("Enabled", "checkbox"), "selected") is False
    extended = get("Extended", "radio")
    assert extended["alias"].endswith("extended_radio_button")
    act(extended, "click")
    assert value(get("Extended", "radio"), "selected") is True
    switch_name = "Toggle" if kind == "qt" else "Live preview"
    switch = get(switch_name, "toggle")
    assert value(switch, "display_text") == "Inactive"
    act(switch, "click")
    active = get(switch_name, "toggle")
    assert value(active, "selected") is True and value(active, "display_text") == "Active"
    assert value(active, "background") != value(switch, "background")
    assert value(active, "foreground") == "#ffffff" != value(switch, "foreground")
    studio.run_scan(title)
    wait_for(lambda: studio.job is None)
    check_editor(active, W.QComboBox, lambda editor: editor.setCurrentIndex(editor.findData(True)), "Açık",
                 tag="switch-check")
    if kind == "qt":
        capture.open_fixture_tab(session, "Settings Window", "Appearance", cancelled)
        assert get("Foreground sample", "label")["alias"].endswith("label_foreground_sample")
        assert display_role(get("Theme", "combobox")) == "combobox"
    scale = get("Preview scale", "slider")
    act(scale, "value", "125")
    assert value(get("Preview scale", "slider")) == 125
    font = get("Font Size", "spinbox")
    seed = value(font)
    act(font, "increment")
    assert value(get("Font Size", "spinbox")) == seed + 1
    act(font, "decrement")
    assert value(get("Font Size", "spinbox")) == seed
    act(font, "value", "18")
    assert value(get("Font Size", "spinbox")) == 18
    date = get("Delivery Date" if kind == "qt" else "Review Date", "date")
    act(date, "value", "2026-10-17")
    studio.run_scan(title)
    wait_for(lambda: studio.job is None)
    check_editor(scale, W.QLineEdit, lambda editor: editor.setText("125,0"),
                 str(value(get("Preview scale", "slider"))), tag="slider-check")
    check_editor(font, W.QSpinBox, lambda editor: editor.setValue(18), "18")
    check_editor(date, W.QDateEdit, lambda editor: editor.setDate(C.QDate(2026, 10, 17)), "2026-10-17",
                 tag="date-check")
    capture.open_fixture_tab(session, "Settings Window", "Lists", cancelled)
    catalog = get("Inventory Option", "combobox")
    assert display_role(catalog) == "comboboxlist" and "_comboboxlist_" in catalog["alias"]
    last = value(catalog, "options")[-1]
    assert option_names(catalog)[last].startswith(catalog["alias"] + "_item_")
    # Leave Studio's selected record in the old tab and navigate the actual fixture.
    capture.open_fixture_tab(session, "Settings Window", "General", cancelled)
    hidden = next(row for row, _, _ in capture.scan(session, title, cancelled)[0]
                  if capture.key(row) == capture.key(catalog)) if kind == "javafx" else None
    if hidden:
        assert "select" in capture.available_actions(session, hidden, with_tab_navigation=True)
    act(catalog, "select", last)
    assert value(get("Inventory Option", "combobox"), "selection") == [last]
    inventory = get("Inventory List", "list")
    assert "_list_inventory_list" in inventory["alias"]
    act(inventory, "select", last)
    assert value(get("Inventory List", "list"), "selection") == [last]
    assert value(get("Inventory Selection", "textbox")) == last
    table = get("Inventory Table", "table")
    assert "_table_inventory_table" in table["alias"] and value(table, "rows") == 40
    expected_cells = 200 if kind == "javafx" else 160
    assert len(value(table, "cells")) == expected_cells
    column = "Quantity" if kind == "javafx" else "Value"
    expected_row = {"ID": "3", column: "15"}
    assert capture.check_observation(table, "table_row", expected_row)["value"] == expected_row
    assert capture.check_observation(table, "table_row", {"ID": "3", column: "20"})["value"] != {"ID": "3", column: "20"}
    hidden_column = "Available" if kind == "javafx" else "Value"
    hide = get("Hide {} column".format(hidden_column), "checkbox")
    act(hide, "check")
    act(get("Search Inventory", "textbox"), "text", "item 3")
    visible_table = get("Inventory Table", "table")
    assert hidden_column not in capture.table_columns(visible_table["properties"])
    assert value(visible_table, "rows") == 11
    assert capture.check_observation(visible_table, "table_row", {"ID": "2"})["value"] != {"ID": "2"}
    assert capture.check_observation(visible_table, "table_row", {hidden_column: "15"}) == {}
    act(hide, "uncheck")
    act(get("Search Inventory", "textbox"), "clear")
    if kind == "javafx":
        assert display_role(get("Category", "combobox")) == "combobox"
    if kind == "javafx" or sys.platform.startswith("linux"):
        studio.begin_live()
        wait_for(lambda: studio.live_seen)
        seen = len(studio.live_seen)
        assert studio.table_summary.text().startswith("Canlı · {} ".format(seen))
        capture.open_fixture_tab(session, "Settings Window", "Validation", cancelled)
        wait_for(lambda: len(studio.live_seen) > seen)
        seen = len(studio.live_seen)
        assert studio.table_summary.text().startswith("Canlı · {} ".format(seen))
        capture.open_fixture_tab(session, "Settings Window", "Lists", cancelled)
        wait_for(lambda: studio.open_tabs.get(title) == "Lists")
        assert len(studio.live_seen) == seen
        studio.stop_live()
        wait_for(lambda: studio.job is None)
    else:
        studio.run_scan(title)
        wait_for(lambda: studio.job is None)
    assert any(record["alias"] == table["alias"] for record in studio.catalog.records)
    studio.select_key(capture.key(inventory))
    alternative = value(inventory, "options")[11]
    studio.option_search.setText(alternative)
    item = next(studio.options.item(i) for i in range(studio.options.count()) if not studio.options.item(i).isHidden())
    studio.options.setCurrentItem(item)
    assert studio.apply_option_button.isEnabled()
    studio.apply_option_button.click()
    wait_for(lambda: studio.job is None)
    assert value(get("Inventory List", "list"), "selection") == [alternative]
    studio.select_key(capture.key(table))
    studio.start_value_check(studio.active_record, "table_row", expected_row, 5)
    wait_for(lambda: studio.value_check is None)
    assert "Eşleşen değer" in studio.action_feedback.text() and '"ID": "3"' in studio.action_feedback.text()

    def fill_table_check():
        dialog = W.QApplication.activeModalWidget()
        if dialog is None:
            C.QTimer.singleShot(50, fill_table_check)
            return
        dialog.findChild(W.QSpinBox).setValue(10)
        for name, expected in expected_row.items():
            checkbox, = [widget for widget in dialog.findChildren(W.QCheckBox) if widget.text() == name]
            assert checkbox.isVisible()
            checkbox.setChecked(True)
            next(widget for widget in dialog.findChildren(W.QLineEdit) if widget.accessibleName() == name).setText(expected)
        if evidence:
            dialog.grab().save(str(evidence / (kind + "-table-check.png")))
        dialog.findChild(W.QDialogButtonBox).button(W.QDialogButtonBox.Ok).click()

    C.QTimer.singleShot(100, fill_table_check)
    studio.action_tools["check_value"].click()
    wait_for(lambda: studio.job is None and studio.value_check is None and "Eşleşen değer" in studio.action_feedback.text())
    if kind == "javafx":
        root = studio.navigation.topLevelItem(0)
        children = [root.child(i) for i in range(root.childCount())]
        assert root.text(1) == "window"
        assert {item.text(0) for item in children if item.text(1) == "tab"} == {
            "General", "Lists", "Validation", "Advanced", "Temperature"}
        assert {item.text(0) for item in children if item.text(1) == "label"} == {
            "Studio Inventory Lab", "Synthetic catalog  /  Settings"}
        studio.collapse_button.click()
        studio.rebuild()
        assert not studio.navigation.topLevelItem(0).isExpanded()
        studio.expand_button.click()
        studio.rebuild()
        assert studio.navigation.topLevelItem(0).isExpanded()
        assert studio.pages.tabText(0) == "Nesneler"
        assert {"textbox", "combobox", "comboboxlist", "tab"} <= {
            studio.role.itemText(i) for i in range(studio.role.count())
        }
        studio.raise_()
        studio.activateWindow()
        QTest.qWait(100)
        QTest.mouseClick(studio.role, C.Qt.LeftButton,
                         pos=C.QPoint(studio.role.width() - 12, studio.role.height() // 2))
        view = studio.role.view()
        wait_for(view.isVisible)
        anchor = studio.role.mapToGlobal(C.QPoint(0, studio.role.height()))
        assert view.viewport().mapToGlobal(C.QPoint()).y() >= anchor.y()
        scroll = view.verticalScrollBar()
        assert studio.role.count() > 10 and scroll.isVisible() and scroll.maximum() > 0, (
            studio.role.count(), scroll.isVisible(), scroll.maximum())
        visible = sum(view.visualRect(studio.role.model().index(row, 0)).intersects(view.viewport().rect())
                      for row in range(studio.role.count()))
        assert 1 <= visible <= 10
        if evidence:
            assert view.window().grab().save(str(evidence / "type-filter.png"))
        view.scrollToBottom()
        assert scroll.value() > 0
        studio.role.hidePopup()
        studio.switch_language("en")
        assert studio.pages.tabText(0) == "Objects" and studio.role.findText("textbox") >= 0
        assert studio.collapse_button.toolTip() == "Collapse all branches"
        studio.switch_language("tr")
    if evidence:
        studio.select_key(capture.key(table))
        studio.inspector.setCurrentWidget(studio.data_page)
        W.QApplication.processEvents()
        studio.grab().save(str(evidence / (kind + "-sample-inspector.png")))
        if kind == "javafx" and sys.platform == "win32":
            window = capture.adapter().windows(session).get(title)
            W.QApplication.primaryScreen().grabWindow(window).save(str(evidence / "javafx-inventory-window.png"))
    capture.open_fixture_tab(session, "Settings Window", "Advanced › Defaults", cancelled)
    tree = get("Deployment Tree", "tree")
    path = "Node A › Computer 02 › Inventory App"
    act(tree, "select", path)
    assert value(get("Deployment Tree", "tree"), "selection") == [path]
    assert "Node A › Computer 02" in value(get("Deployment Tree", "tree"), "expanded")
    act(tree, "collapse", "Node A › Computer 02")
    assert "Node A › Computer 02" not in value(get("Deployment Tree", "tree"), "expanded")
    act(tree, "expand", "Node A › Computer 02")
    assert "Node A › Computer 02" in value(get("Deployment Tree", "tree"), "expanded")
    if kind == "qt":
        assert tree["alias"] == "qt_settings_window_advanced_defaults_tree_deployment_tree"
    group = get("Panel A" if kind == "qt" else "Deployment Controls", "group")
    assert "_group_" in group["alias"] and min(value(group, "region")[2:]) > 0
    studio.run_scan(title)
    wait_for(lambda: studio.job is None)
    assert not any(row["label"] in ("Scroll Left", "Scroll Right") for row in studio.catalog.records)
    studio.select_key(capture.key(group))
    assert studio.navigation.currentItem().text(1) == "group"
    assert studio.action_tools["read"].isVisible()
    studio.select_key(capture.key(tree))
    assert studio.inspector.currentWidget() is studio.target_tree
    assert not studio.inspector.isTabVisible(studio.inspector.indexOf(studio.data_page))
    head = studio.target_tree.topLevelItem(0)
    assert head.text(0) == "Node A" and head.isExpanded()
    assert all(head.child(i).isExpanded() for i in range(head.childCount()))
    studio.target_tree.setCurrentItem(head.child(0).child(0))
    studio.action_tools["select"].click()
    wait_for(lambda: studio.job is None)
    assert value(get("Deployment Tree", "tree"), "selection") == ["Node A › Computer 01 › Inventory App"]
    if evidence:
        studio.grab().save(str(evidence / (kind + "-target-tree.png")))
    print("PASS {}: hierarchical Inspector, group region, and tab chrome excluded".format(kind), flush=True)
    mode = get("Mode", "textbox")
    tabs = [row for row, _, _ in capture.scan(session, title, cancelled)[0] if row["role"] == "tabitem"]
    defaults, = [row for row in tabs if row["tab"] == "Advanced › Defaults"]
    assert defaults["alias"] == kind + "_settings_window_advanced_tab_defaults"
    assert mode["alias"].endswith("advanced_defaults_mode_textbox")
    root_name = "Appearance" if kind == "qt" else "Validation"
    assert any(row["alias"] == kind + "_settings_window_tab_" + root_name.lower() for row in tabs)
    studio.run_scan(title)
    wait_for(lambda: studio.job is None)
    studio.select_key(capture.key(defaults))
    assert studio.active_record["role"] == "tabitem"
    check_editor(defaults, W.QComboBox, lambda editor: editor.setCurrentIndex(editor.findData(True)), "Sekme açık")
    check_editor(defaults, W.QComboBox, lambda editor: editor.setCurrentIndex(editor.findData(False)), "Sekme kapalı",
                 tag="tab-check", change=lambda:
                 capture.open_fixture_tab(session, "Settings Window", "Validation", cancelled))
    assert "Advanced › Defaults" not in capture.scan(session, title, cancelled)[1]
    studio.select_key(capture.key(mode))
    capture.open_fixture_tab(session, "Settings Window", "Validation", cancelled)
    try:
        # Validation and General both have an Apply button with the same name.
        capture.send_fixture_action(session, title, "", "Apply", "button", "reveal", "900", cancelled, tab="General")
    except RuntimeError as error:
        assert "reddetti" in str(error)
    else:
        raise AssertionError("A same-name control on the wrong tab was highlighted")
    studio.highlight_ms = 4000
    studio.reveal_window()
    wait_for(lambda: studio.job is None and studio.statusBar().currentMessage().startswith("Gösteriliyor · "))
    assert studio.open_tabs[title] == "Advanced › Defaults"
    fresh = capture.scan(session, title, cancelled)
    revealed, = [row for row, _, _ in fresh[0] if capture.key(row) == capture.key(mode)]
    outline_image(revealed, "nested-outline")
    if kind == "qt":
        panel_b, = [row for row, _, _ in fresh[0] if row["label"] == "Name" and row["role"] == "textbox"
                    and row["panel"] == "Panel B" and row["tab"] == "Advanced"]
        capture.reveal_in_fixture(session, title, panel_b, "4000", cancelled)
        outline_image(panel_b, "panel-b-outline")
    capture.reveal_in_fixture(session, title, defaults, "900", cancelled)
    if kind == "javafx":
        reference, = [row for row, _, _ in fresh[0] if row["label"] == "Reference"]
        assert capture.available_actions(session, reference, with_tab_navigation=True) == ("read",)
        result = act(reference, "read")
        assert "Validation" in result[1]
    else:
        capture.open_fixture_tab(session, "Settings Window", "Validation", cancelled)
    numeric = get("Numeric Value", "textbox")
    act(numeric, "text", "101")
    invalid = get("Numeric Value", "textbox")
    assert value(invalid, "validation_state") == "invalid"
    assert value(invalid, "foreground_family") == value(invalid, "border_family") == "Red"
    fixture_image("invalid-input")
    plain = get("Validation Status", "label")
    assert capture.available_actions(session, plain) == ("read",)
    assert value(next(row for row, _, _ in act(plain, "read")[0] if row["alias"] == plain["alias"])).startswith("Invalid")
    act(get("Apply", "button"), "click")
    assert value(get("Numeric Value", "textbox"), "applied_value") == "12"
    act(numeric, "text", "35")
    draft = get("Numeric Value", "textbox")
    assert value(draft, "validation_state") == "valid"
    assert value(draft, "foreground_family") == value(draft, "border_family") == "Green"
    fixture_image("valid-draft")
    act(get("Apply", "button"), "click")
    accepted, = [row for row, _, _ in act(draft, "verify", "5")[0] if row["alias"] == draft["alias"]]
    assert value(accepted, "applied_value") == "35" and value(accepted, "validation_state") == "applied"
    assert value(accepted, "foreground_family") in ("Black", "White")
    fixture_image("applied-input")

    studio.run_scan(title)
    wait_for(lambda: studio.job is None)
    window, = [row for row in studio.catalog.records if row["fixture"] == kind and row["role"] == "window"]
    assert window["alias"] == kind + "_settings_window"
    assert value(window, "window_title") == title and value(window, "window_width") > 300
    assert value(window, "window_height") > 140 and value(window, "app_version") == "1.0.0"
    assert value(window, "application_id").startswith("object_studio.")
    assert value(window, "pid") == session.pid
    if sys.platform == "win32" or kind == "qt":
        assert value(window, "window_id") > 0 and value(window, "window_pid") == session.pid
    assert Path(value(window, "root_directory")).is_dir()
    studio.select_key(capture.key(window))
    assert studio.rename_scope_button.isVisible() and studio.inspector.currentWidget() is studio.properties
    assert studio.reveal_button.isEnabled()
    studio.reveal_button.click()
    wait_for(lambda: studio.job is None and studio.statusBar().currentMessage().startswith("Gösteriliyor · "))
    outline_image(window, "window-outline")
    with patch.object(studio, "prompt_text", return_value=("Inventory Lab", True)):
        studio.rename_scope_button.click()
    updated, = [row for row in studio.catalog.records if capture.key(row) == capture.key(window)]
    assert updated["alias"] == kind + "_inventory_lab"
    tab, = [row for row in studio.catalog.records
            if row["fixture"] == kind and row["role"] == "tabitem" and row["tab"] == "Validation"]
    studio.select_key(capture.key(tab))
    with patch.object(studio, "prompt_text", return_value=("Input Checks", True)):
        studio.rename_scope_button.click()
    renamed, = [row for row in studio.catalog.records if capture.key(row) == capture.key(numeric)]
    assert renamed["alias"] == kind + "_inventory_lab_input_checks_numeric_value_textbox"
    studio.select_key(capture.key(updated))
    if evidence:
        W.QApplication.processEvents()
        studio.grab().save(str(evidence / (kind + "-window-details.png")))
    print("PASS {}: controls, options, 40 rows, nested scope and Apply verification".format(kind), flush=True)
    print("PASS {}: stale-tab actions, named tabs and fixture-owned outline".format(kind), flush=True)
    print("PASS {}: plain label, switch text/colors, input validation and window rename".format(kind), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kinds", nargs="*", choices=("qt", "javafx"))
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()
    if args.evidence:
        args.evidence.mkdir(parents=True, exist_ok=True)
    app = W.QApplication([])
    app.setStyle("Fusion")
    with TemporaryDirectory() as temporary:
        studio = Studio(C.QSettings(str(Path(temporary) / "settings.ini"), C.QSettings.IniFormat))
        studio.resize(1280, 720)
        studio.show()
        W.QApplication.setActiveWindow(studio)
        app.processEvents()
        assert studio.capture_toolbar.parentWidget() is studio.header and not studio.open_button.hasFocus()
        studio.search.setFocus()
        QTest.mouseClick(studio.empty_message, C.Qt.LeftButton)
        assert studio.header_title.hasFocus() and not studio.open_button.hasFocus()
        assert not studio.windowIcon().pixmap(24, 24).isNull()
        helper = studio.help_page.findChild(W.QTextBrowser)
        assert helper and "settings_window_advanced_tab_profiles" in helper.toPlainText()
        try:
            if sys.platform.startswith("linux"):
                check_unregistered_target(studio)
            for kind in args.kinds or ("qt", "javafx"):
                check_standalone(studio, kind, args.evidence, temporary)
        finally:
            studio.close()
            app.processEvents()


def check_unregistered_target(studio):
    assert studio.session is None and studio.live_button.isEnabled() and studio.pick_button.isEnabled()
    assert not studio.target_name.text()
    studio.live_button.click()
    assert studio.pick_armed and not studio.live
    QTest.keyClick(studio, C.Qt.Key_Escape)
    assert not studio.pick_armed and W.QWidget.mouseGrabber() is None
    studio.pick_button.click()
    studio.finish_pick((studio.x() + 30, studio.y() + 30))
    wait_for(lambda: studio.job is None)
    assert studio.session is None and studio.live_button.isEnabled()
    assert "desteklenmiyor" in studio.statusBar().currentMessage()
    print("PASS cancel and unsupported window without disabling capture", flush=True)


def click_name(studio, session, live):
    title = session.titles[0]
    wait_for(lambda: capture.session_windows(session).get(title))
    if os.name == "nt":
        capture.adapter().show_window(session, title)
    QTest.qWait(350)
    rows = capture.scan(session, title, Event())[0]
    rect, = [rect for row, rect, _ in rows if row["label"] == "Name" and row["tab"] == "General"
             and row["role"] == "textbox" and rect]
    x, y = int(rect[0] + rect[2] / 2), int(rect[1] + rect[3] / 2)
    button = studio.live_button if live else studio.pick_button
    if sys.platform.startswith("linux"):
        from object_studio.platforms.x11_windows import window_at
        # Mirror a partially overlapping desktop. Keep the target point exposed
        # when pressing the toolbar raises Studio above the sample.
        studio.resize(960, 620)
        x = int(rect[0] + rect[2] - 30)
        studio.move(0, 30)
        studio.raise_()
        studio.activateWindow()
        QTest.qWait(250)
        center = button.mapToGlobal(button.rect().center())
        assert window_at((center.x(), center.y())).pid == os.getpid()
        subprocess.check_call(["xdotool", "mousemove", str(center.x()), str(center.y()), "click", "1"])
        wait_for(lambda: studio.pick_armed)
    else:
        QTest.mouseClick(button, C.Qt.LeftButton)
    assert studio.pick_armed and studio.pick_live == live, studio.statusBar().currentMessage()
    if os.name == "nt":
        platform = capture.adapter()
        platform.user32.SetCursorPos(x, y)
        assert platform.clicked_window((x, y))[0] == session.pid
        platform.user32.mouse_event(2, 0, 0, 0, 0)
        QTest.qWait(85)
        platform.user32.mouse_event(4, 0, 0, 0, 0)
    else:
        assert window_at((x, y)).pid == session.pid, window_at((x, y))
        subprocess.check_call(["xdotool", "mousemove", str(x), str(y), "click", "1"])
    wait_for(lambda: not studio.pick_armed)
    wait_for(lambda: studio.session and studio.session.pid == session.pid)
    assert studio.session and studio.session.pid == session.pid, studio.statusBar().currentMessage()
    assert studio.target_name.text() == title
    assert studio.live == live
    if live:
        wait_for(lambda: studio.live_seen)
        studio.live_button.click()
        wait_for(lambda: studio.job is None)
    else:
        wait_for(lambda: studio.job is None)
        assert studio.active_record and studio.active_record["label"] == "Name", studio.statusBar().currentMessage()


def check_standalone(studio, kind, evidence, launcher_temp):
    previous = {target.id for target in registered_targets()}
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    environment = dict(os.environ, TMPDIR=launcher_temp) if sys.platform.startswith("linux") else None
    process = subprocess.Popen([sys.executable, str(capture.ROOT / "main.py"), "--fixture", kind],
                               cwd=str(capture.ROOT), creationflags=flags, env=environment)
    session = None
    try:
        session = wait_for(lambda: next((target for target in registered_targets()
                                         if target.id not in previous and target.kind == kind), None))
        assert studio.live_button.mapTo(studio, C.QPoint()).x() < studio.pick_button.mapTo(studio, C.QPoint()).x()
        click_name(studio, session, True)
        studio.set_target(None)
        click_name(studio, session, False)
        studio.resize(1280, 720)
        studio.move(0, 30)
        QTest.qWait(150)
        assert studio.detail_title.geometry().right() < studio.action_tools["read"].geometry().left()
        print("PASS {}: native Live and Pick clicks without previous target".format(kind), flush=True)
        if evidence:
            studio.grab().save(str(evidence / (kind + "-click-target.png")))
        check(studio, kind, evidence)
        studio.set_target(None)
        assert process.poll() is None, "Detaching Inspector closed the standalone fixture"
        print("PASS {}: standalone target, process metadata and detach".format(kind), flush=True)
    finally:
        if process.poll() is None:
            if os.name == "nt" and session is not None:
                try:
                    for hwnd in reversed(tuple(capture.adapter().windows(session).values())):
                        if hwnd:
                            ctypes.windll.user32.PostMessageW(ctypes.c_void_p(hwnd), 0x0010, 0, 0)
                    process.wait(timeout=4)
                except (OSError, RuntimeError, subprocess.TimeoutExpired):
                    pass
        if process.poll() is None:
            try:
                process.send_signal(signal.CTRL_BREAK_EVENT if os.name == "nt" else signal.SIGTERM)
                process.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)


if __name__ == "__main__":
    main()
