# -*- coding: utf-8 -*-
"""Run only against an already open independent inventory lab on Linux."""
import os
import sys

bundle = getBundlePath() if "getBundlePath" in globals() else os.path.dirname(os.path.abspath(__file__))
checkout = os.environ.get("OBJECT_STUDIO_CHECKOUT") or os.path.abspath(os.path.join(bundle, "..", ".."))
sys.path.insert(0, checkout)
from object_studio.fixture_client import Fixture


def test_session(kind, pid):
    with Fixture(checkout, kind, existing_pid=pid) as app:
        rows = app.components()

        def visible(role, label):
            item, = [r for r in rows if r["role"] == role and r["label"] == label and
                     r["tab"] == "General" and r["availability"] == "observed"]
            return item

        name = visible("textbox", "Name")
        enabled = visible("checkbox", "Enabled")
        previous = app.get(name)
        checked = app.get(enabled, "selected")
        try:
            app.set_text(name, "Lab 42")
            app.set_checked(enabled, not checked)
            assert app.get(name) == "Lab 42"
            current = app.get(enabled, "selected")
            assert current == (not checked), (checked, current)
            if kind == "javafx":
                app.click(visible("button", "Apply"))
                result = app.expect(visible("textbox", "Status"), "value", "Applied: Lab 42", seconds=4)
                assert result["matched"], result
            print("PASS independent %s via AT-SPI: %d records" % (kind, len(rows)))
        finally:
            app.set_checked(enabled, checked)
            app.set_text(name, previous)


test_session(os.environ["STUDIO_LAB_KIND"], int(os.environ["STUDIO_LAB_PID"]))
