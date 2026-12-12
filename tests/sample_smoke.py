"""Short desktop check for the two samples available in the Inspector."""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Event
from time import monotonic, sleep

from PyQt5 import QtCore as C, QtWidgets as W

from object_studio import capture
from object_studio.catalog import display_role, option_names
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
    studio.fixture.setCurrentIndex(studio.fixture.findData(kind))
    studio.launch_fixture()
    session = studio.session
    assert session is not None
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
    check_box = get("Enabled", "checkbox")
    act(check_box, "uncheck")
    assert value(get("Enabled", "checkbox"), "selected") is False
    extended = get("Extended", "radio")
    assert extended["alias"].endswith("extended_radio_button")
    act(extended, "click")
    assert value(get("Extended", "radio"), "selected") is True
    switch_name = "Toggle" if kind == "qt" else "Live preview"
    switch = get(switch_name, "toggle")
    act(switch, "click")
    assert value(get(switch_name, "toggle"), "selected") is True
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
    capture.open_fixture_tab(session, "Settings Window", "Lists", cancelled)
    catalog = get("Inventory Option", "combobox")
    assert display_role(catalog) == "comboboxlist" and "_comboboxlist_" in catalog["alias"]
    last = value(catalog, "options")[-1]
    assert option_names(catalog)[last].startswith(catalog["alias"] + "_item_")
    act(catalog, "select", last)
    assert value(get("Inventory Option", "combobox"), "selection") == [last]
    assert "_list_inventory_list" in get("Inventory List", "list")["alias"]
    table = get("Inventory Table", "table")
    assert "_table_inventory_table" in table["alias"] and value(table, "rows") == 40
    expected_cells = 200 if kind == "javafx" else 160
    assert len(value(table, "cells")) == expected_cells
    if kind == "javafx":
        assert display_role(get("Category", "combobox")) == "combobox"
        studio.toggle_live()
        wait_for(lambda: studio.live_seen)
        studio.stop_live()
        wait_for(lambda: studio.job is None)
    else:
        studio.run_scan(title)
        wait_for(lambda: studio.job is None)
    assert any(record["alias"] == table["alias"] for record in studio.catalog.records)
    if evidence:
        studio.select_key(capture.key(table))
        studio.inspector.setCurrentWidget(studio.data_page)
        W.QApplication.processEvents()
        studio.grab().save(str(evidence / (kind + "-sample-inspector.png")))
        if kind == "javafx" and sys.platform == "win32":
            window = capture.adapter().windows(session).get(title)
            W.QApplication.primaryScreen().grabWindow(window).save(str(evidence / "javafx-inventory-window.png"))
    capture.open_fixture_tab(session, "Settings Window", "Advanced › Defaults", cancelled)
    assert "advanced_defaults_mode_textbox" in get("Mode", "textbox")["alias"]
    print("PASS {}: controls, options, 40 rows, nested scope and Apply verification".format(kind), flush=True)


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
        studio.show()
        try:
            for kind in args.kinds or ("qt", "javafx"):
                check(studio, kind, args.evidence)
        finally:
            studio.close()
            app.processEvents()


if __name__ == "__main__":
    main()
