# -*- coding: utf-8 -*-
"""Exercise the actual harness fixtures from CPython or the SikuliX Jython runner."""

import os
import sys

CHECKOUT = os.environ.get("OBJECT_STUDIO_CHECKOUT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CHECKOUT)
from object_studio.fixture_client import Fixture


def component(session, name, role, tab="General", window="Settings Window"):
    rows = [row for row in session.components() if row["label"] == name and row["tab"] == tab
            and row["window"] == window and row["role"] == role]
    assert len(rows) == 1, (name, role, tab, [(row["label"], row["role"]) for row in session.components()
                                             if row["tab"] == tab])
    return rows[0]


def rejected(operation, message):
    try:
        operation()
    except RuntimeError as error:
        assert message in str(error), str(error)
    else:
        raise AssertionError("Expected the fixture runner to reject the operation.")


def exercise(kind):
    with Fixture(CHECKOUT, kind) as session:
        name = component(session, "Name", "textbox")
        status = component(session, "Status", "textbox")
        apply = component(session, "Apply", "button")
        enabled = component(session, "Enabled", "checkbox")
        target_bounds = session.component_region(name, timeout=8)
        session.set_text(name, u"Örnek İğne", region=target_bounds, timeout=8)
        assert session.read_property(name, "value", region=target_bounds) == u"Örnek İğne"
        x, y, width, height = target_bounds
        rejected(lambda: session.set_text(name, "out-of-region", region=(x + width, y, 1, 1)),
                 "outside the supplied screen region")
        rejected(lambda: session.read(name, timeout=0.000000001), "lookup timed out")
        rejected(lambda: session.window_region("Other Window"), "must belong to the launched fixture")
        assert session.read_property(name, "value") == u"Örnek İğne"
        session.click(apply)
        assert session.read_property(status, "value") == u"Applied: Örnek İğne"
        session.clear(name)
        assert session.read_property(name, "value") == ""
        session.set(name, u"Deneme")
        copied = session.copy(name)
        description = component(session, "Description", "textbox")
        session.paste(description, copied)
        assert session.get(description) == u"Deneme"
        assert session.get(name, "visible") is True
        session.uncheck(enabled)
        assert session.read_property(enabled, "selected") is False
        session.check(enabled)
        assert session.read_property(enabled, "selected") is True
        session.click(component(session, "Extended", "radio"))
        assert session.read_property(component(session, "Extended", "radio"), "selected") is True
        session.click(component(session, "Toggle", "checkbox" if kind == "qt" else "toggle"))
        assert session.read_property(component(session, "Toggle", "checkbox" if kind == "qt" else "toggle"), "selected") is True
        session.click(component(session, "Open Secondary Window", "button"))
        assert session.read_property(component(session, "Name", "textbox", "", "Secondary Window"), "value") == "Secondary"
        if os.name == "nt" or os.path.isdir(os.path.join(CHECKOUT, ".venv", "Scripts")):
            x, y, width, height = session.window_region("Secondary Window")
            session.move_window("Secondary Window", x + 35, y + 24)
            moved_x, moved_y, moved_width, moved_height = session.window_region("Secondary Window")
            assert moved_x > x and moved_y > y and (moved_width, moved_height) == (width, height)
            session.close_window("Secondary Window")
            rejected(lambda: session.window_region("Secondary Window"), "Fixture window is closed")
            assert session.window_region("Settings Window")[2] > 0
        session.switch("Appearance")
        number = component(session, "Font Size", "spinbox", "Appearance")
        session.set_value(number, 18)
        assert int(session.read_property(number, "value")) == 18
        date = component(session, "Delivery Date", "date", "Appearance")
        session.set_value(date, "2026-02-17")
        assert session.read_property(date, "value") == "2026-02-17", session.read(date)["properties"]
        session.open_tab("Lists")
        for name, role in (("Inventory Option", "combobox"), ("Inventory List", "list")):
            target = component(session, name, role, "Lists")
            options = session.read_property(target, "options")
            assert len(options) == 64
            session.select(target, options[-1])
            assert options[-1] in session.read_property(target, "selection")
        table = component(session, "Inventory Table", "table", "Lists")
        bounds = session.window_region("Settings Window")
        assert session.cell(table, 39, 3, region=bounds) == "200"
        session.open_tab(u"Advanced › Defaults")
        assert session.read_property(component(session, "Mode", "textbox", u"Advanced › Defaults"), "value") == "Defaults"
    print("PASS " + kind + " · write, read, clear, button, checkbox, radio, toggle, secondary, number, date, combo, list, cell, nested tab, region guard, lookup timeout and window bounds")


if __name__ == "__main__":
    print("Fixture client runtime: " + sys.version)
    for fixture_kind in ("qt", "swing"):
        exercise(fixture_kind)
