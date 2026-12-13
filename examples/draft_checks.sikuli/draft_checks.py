# -*- coding: utf-8 -*-
"""Exercise the shipped generic templates against live, owned fixtures."""
import os
import sys
import time
import json

bundle = getBundlePath() if "getBundlePath" in globals() else os.path.dirname(os.path.abspath(__file__))
root = os.environ.get("OBJECT_STUDIO_CHECKOUT") or os.path.abspath(os.path.join(bundle, "..", ".."))
sys.path[:0] = [root, os.path.join(root, "examples"), os.path.join(root, ".evidence", "offline-packages")]
os.environ["OBJECT_STUDIO_DRAFT_LAB"] = "1"
from object_studio.fixture_client import Fixture
import object_studio_templates as drafts

catalog_mode = os.environ.get("OBJECT_STUDIO_CATALOG_CHECKS") == "1"
if catalog_mode:
    sys.path.insert(0, os.path.join(root, "examples", "playground_objects_lib.sikuli"))
    import playground_objects_lib as objects
    import object_studio_catalog_checks as checks


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def run(kind):
    qt = kind == "qt"
    results = {}
    with Fixture(root, kind) as session:
        rows = []

        def page(name):
            session.switch(name)
            for attempt in range(10):
                rows[:] = [r for r in session.components() if r["availability"] == "observed"
                           and r["window"] == "Settings Window" and r["tab"] in ("", name, name.split(u" › ")[0])]
                if name == "Coverage":
                    ready = {r["role"] for r in rows if r["tab"] == name and
                             r["label"].startswith("Sample ") and r["observation"].get("bounds")}
                    if {"cell", "listitem", "treeitem", "menuitem"} <= ready:
                        return
                elif any(r["tab"] == name and r["role"] != "tabitem" for r in rows):
                    return
                time.sleep(.1)
            raise RuntimeError("Page not ready: %r" % name)

        def find(role, name):
            matches = [r for r in rows if r["role"] == role and r["label"] == name]
            require(len(matches) == 1 and not matches[0].get("ambiguous"), (role, name, len(matches)))
            return matches[0]

        def test(key, role, name, *args, **kwargs):
            started = time.time()
            source = None
            try:
                target = find(role, name)
                source = target["source"]
                if catalog_mode:
                    stored = getattr(objects, target["alias"])
                    require(stored["locator"] == target["locator"], target["alias"])
                if catalog_mode and key != "combobox_item":
                    bound = getattr(checks, "check_" + target["alias"])

                    def fn(session, target, *args, **kwargs):
                        return bound(session, objects, *args, **kwargs)
                else:
                    # An option shares the parent combobox variable.
                    fn = getattr(drafts, "check_" + key)
                    if catalog_mode:
                        target = stored
                # Native AT-SPI scans can outlast the interactive default on a VM.
                result = fn(session, target, *args, **dict(kwargs, seconds=6))
                if key in ("window", "group", "canvas", "cell", "menu", "menuitem", "header",
                           "listitem", "image", "link", "hyperlink", "treeitem", "split_button",
                           "custom", "document", "progressbar"):
                    require(len(result) == 4 and result[2] > 0 and result[3] > 0, result)
                if key == "list":
                    require(result == kwargs["choose"], result)
                if key == "tree":
                    require(kwargs["branch"] not in session.get(target, "expanded"), "Branch still expanded")
                if key == "button":
                    session.assert_matches(find("textbox", "Status"), "value", "Applied: Draft 34", 5)
                if key == "spinbox":
                    fn(session, target, 15, step="increment")
                    fn(session, target, 14, step="decrement")
                if key == "checkbox":
                    fn(session, target, True, change=True)
                if key == "textbox":
                    fn(session, target, "", clear=True)
                    fn(session, target, "Draft 34", text="Draft 34")
                if key == "table":
                    wrong = dict(args[0])
                    wrong["Value" if qt else "Quantity"] = "20"
                    try:
                        fn(session, target, wrong, seconds=2)
                    except AssertionError as mismatch:
                        require("observed" in str(mismatch), mismatch)
                    else:
                        raise AssertionError("Different rows matched")
                status, detail = "PASS", repr(result)
            except Exception as error:
                status, detail = "FAIL", repr(error)
            results[key] = dict(status=status, detail=detail, source=source, seconds=round(time.time()-started, 3))
            print("%s %s %s %s" % (kind, key, status, detail))
            sys.stdout.flush()

        page("General")
        test("window", "window", u"Settings Window · " + ("Qt" if qt else "JavaFX"))
        test("tab", "tabitem", "General", True, activate=True)
        test("textbox", "textbox", "Name", "Draft 34", text="Draft 34")
        test("button", "button", "Apply", click=True)
        test("checkbox", "checkbox", "Enabled", False, change=True)
        test("radio_button", "radio", "Extended", True, click=True)
        test("switch_button", "toggle", "Toggle" if qt else "Live preview", True, click=True)
        heading = "Component Playground" if qt else "Studio Inventory Lab"
        test("label", "label", heading, heading)
        if qt:
            page("Appearance")
            test("combobox", "combobox", "Theme", ["Dark Mode"], choose="Dark Mode")
        test("slider", "slider", "Preview scale", 115, new_value=115)
        test("spinbox", "spinbox", "Font Size", 14, new_value=14)
        test("date", "date", "Delivery Date" if qt else "Review Date", "2027-02-17", new_value="2027-02-17")
        page("Lists")
        if not qt:
            test("combobox", "combobox", "Category", ["Tools"], choose="Tools")
        last = u"Örnek 64 · Long multi word inventory option" if qt else u"Item 40 · Sample inventory option"
        first = u"Örnek 01 · Long multi word inventory option" if qt else u"Item 01 · Sample inventory option"
        test("comboboxlist", "combobox", "Inventory Option", [last], choose=last)
        test("combobox_item", "combobox", "Inventory Option", first, choose=True)
        test("list", "list", "Inventory List", [last], choose=last, copy=True)
        test("table", "table", "Inventory Table", {"ID": "3", ("Value" if qt else "Quantity"): "15"})
        page(u"Advanced › Defaults")
        test("group", "group", "Panel A" if qt else "Deployment Controls")
        branch = u"Node A › Computer 02"
        app_path = branch + u" › Inventory App"
        test("tree", "tree", "Deployment Tree", [app_path], branch=branch, choose=app_path, collapse=True)
        if qt:
            page("Graphics")
            test("canvas", "canvas", "Geometry canvas")
        else:
            page("Temperature")
            test("unit_button", "combobox", "Temperature Unit", [u"°F"], choose=u"°F")
            test("progressbar", "progressbar", "Temperature progress")
        page("Coverage")
        if qt:
            test("unit_button", "combobox", "Temperature Unit", [u"°F"], choose=u"°F")
            test("progressbar", "progressbar", "Import progress")
        else:
            test("canvas", "canvas", "Preview drawing")
        test("textarea", "textarea", "Notes", u"One\nTwo")
        for role in ("cell", "listitem", "header", "image", "link", "hyperlink", "treeitem",
                     "split_button", "custom", "document", "menu", "menuitem"):
            test(role, role, "Sample " + role)
    return results


expected = set(name[6:] for name in dir(drafts) if name.startswith("check_"))
require(len(expected) == 34, expected)
report = {}
for kind in ("qt", "javafx"):
    report[kind] = run(kind)
    require(set(report[kind]) == expected, sorted(expected.difference(report[kind])))
print("MATRIX " + json.dumps(report, sort_keys=True))
failed = [(kind, key) for kind in report for key in report[kind] if report[kind][key]["status"] != "PASS"]
require(not failed, failed)
print("PASS 34 templates x 2 fixtures")
