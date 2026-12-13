# -*- coding: utf-8 -*-
"""Run the verified Qt and JavaFX labs from SikuliX 2.0.5 or CPython."""
from __future__ import print_function

import os
import sys

root = os.environ.get("OBJECT_STUDIO_CHECKOUT", os.getcwd())
sys.path.insert(0, root)
from object_studio.fixture_client import Fixture


def find(session, label, role, tab):
    found = [row for row in session.components()
             if row["label"] == label and row["role"] == role and row["tab"] == tab]
    if len(found) != 1:
        raise AssertionError("Expected one %s in %s, got %s" % (label, tab, len(found)))
    return found[0]


def run(kind):
    use_preloader = os.environ.get("OBJECT_STUDIO_CONTRACT_PRELOADER") == "1" and kind == "javafx"
    with Fixture(root, kind, preloader=use_preloader) as session:
        name = find(session, "Name", "textbox", "General")
        caps = session.capabilities(name)
        assert "text" in caps["operations"] and "value" in caps["checks"], caps
        session.paste(name, u"Studio testi")
        assert session.assert_all(name, {"value": u"Studio testi", "enabled": True})["enabled"] is True
        assert session.copy(name) == u"Studio testi"
        try:
            session.assert_all(name, {"value": u"Beklenen fark", "enabled": True}, seconds=1.5)
        except AssertionError as mismatch:
            assert "observed" in str(mismatch) and "Studio testi" in str(mismatch)
        else:
            raise AssertionError("Mismatch must fail")
        session.clear(name)
        session.assert_matches(name, "value", u"")

        checkbox = find(session, "Enabled", "checkbox", "General")
        for desired in (False, False, True):
            session.set(checkbox, desired)
            session.assert_matches(checkbox, "selected", desired)
        if kind == "javafx":
            toggle = find(session, "Live preview", "toggle", "General")
            for desired in (True, True, False):
                session.set(toggle, desired)
                session.assert_matches(toggle, "selected", desired)
        session.switch("Lists")
        combo = find(session, "Inventory Option", "combobox", "Lists")
        choices = session.get(combo, "options")
        session.set(combo, choices[-1])
        session.assert_all(combo, {"options": choices, "selection": [choices[-1]]})
        table = find(session, "Inventory Table", "table", "Lists")
        headers = session.get(table, "headers")
        row = {"ID": session.cell(table, 2, 0), headers[3]: session.cell(table, 2, 3)}
        assert session.assert_all(table, {"table_row": row, "headers": headers})["table_row"] == row
        if kind == "javafx":
            scale = find(session, "Preview scale", "slider", "General")
            session.set(scale, 110)
            session.assert_all(scale, {"value": 110.05}, tolerances={"value": 0.1})
    print("PASS automation contract %s / %s" % (kind, caps["source"]))


run("qt")
run("javafx")
