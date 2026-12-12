# -*- coding: utf-8 -*-
"""Run this bundle in SikuliX 2.0.5 from the Object Studio examples folder."""

import os
import sys

if os.name == "java":
    from java.lang import System

    def now():
        return System.nanoTime() / 1e9
else:
    from timeit import default_timer as now


bundle = getBundlePath() if "getBundlePath" in globals() else os.path.dirname(os.path.abspath(__file__))
checkout = os.environ.get("OBJECT_STUDIO_CHECKOUT") or os.path.abspath(os.path.join(bundle, "..", ".."))
sys.path.insert(0, checkout)
from object_studio.fixture_client import Fixture


def component(rows, tab, label, role, panel=None):
    matches = [row for row in rows if (row["window"], row["tab"], row["label"], row["role"]) ==
               ("Settings Window", tab, label, role) and (panel is None or row["panel"] == panel)]
    if len(matches) != 1 or matches[0].get("ambiguous") or matches[0]["availability"] != "observed":
        raise ValueError("Expected one observed, unambiguous component: %s" % label)
    return matches[0]


def verify(session, obj, field, expected):
    result = session.expect(obj, field, expected, seconds=5)
    if not result["matched"]:
        raise AssertionError("%s %s: %r" % (obj["label"], field, result))


def exercise(kind, target, column):
    with Fixture(checkout, kind) as session:
        session.switch("Lists")
        rows = session.components()
        inventory = component(rows, "Lists", "Inventory List", "list")
        selection = component(rows, "Lists", "Inventory Selection", "textbox")
        table = component(rows, "Lists", "Inventory Table", "table")

        started = now()
        options = session.get(inventory, "options")
        if options.count(target) != 1:
            raise ValueError("Expected one exact match for %r" % target)
        found = now()
        session.select(inventory, target)
        selected = now()
        verify(session, inventory, "selection", [target])
        copied = session.copy(inventory)  # Text in this script, without touching the desktop clipboard.
        if copied != target or session.get(selection) != target:
            raise AssertionError("Selected item, copied text or fixture display differs from %r" % target)
        print("%s PASS search %d items %.3f s, select %.3f s, verify and copy %r %.3f s" %
              (kind, len(options), found - started, selected - found, copied, now() - selected))

        started = now()
        verify(session, table, "table_row", {"ID": "3", column: "15"})
        print("%s PASS same row ID=3 and %s=15 (%.3f s)" % (kind, column, now() - started))

        # 20 belongs to ID 4. A timeout without any readable row is inconclusive.
        started = now()
        result = session.expect(table, "table_row", {"ID": "3", column: "20"}, seconds=2)
        if result["matched"] or not result["observed"]:
            raise AssertionError("Expected a readable mismatch across rows: %r" % result)
        print("%s PASS rejected mixed rows (%.3f s including timeout)" % (kind, now() - started))

        tab = u"Advanced \u203a Defaults"
        session.switch(tab)
        rows = session.components()
        tree = component(rows, tab, "Deployment Tree", "tree")
        started = now()
        if kind == "qt":
            group = component(rows, "Advanced", "Panel A", "group")
            child = component(rows, "Advanced", "Name", "textbox", panel="Panel A")
        else:
            group = component(rows, tab, "Deployment Controls", "group")
            child = tree
        region = session.get(group, "region")
        session.read(child, region=region)
        print("%s PASS read %s inside %s %r (%.3f s)" %
              (kind, child["label"], group["label"], region, now() - started))

        branch = u"Node A \u203a Computer 02"
        app = branch + u" \u203a Inventory App"
        started = now()
        session.expand(tree, u"Node A")
        session.expand(tree, branch)
        if branch not in session.get(tree, "expanded"):
            raise AssertionError("Branch did not open: %r" % branch)
        session.select(tree, app)
        verify(session, tree, "selection", [app])
        print("%s PASS expand and select %r (%.3f s)" % (kind, app, now() - started))


print("Fixture client runtime: " + sys.version)
exercise("qt", u"\u00d6rnek 64 \u00b7 Long multi word inventory option", "Value")
exercise("javafx", u"Item 40 \u00b7 Sample inventory option", "Quantity")
print("PASS Object Studio collection demo")
