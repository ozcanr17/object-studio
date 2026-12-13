# -*- coding: utf-8 -*-
"""Use exported function drafts with the project labs, without the Inspector."""
from __future__ import print_function

import os
import sys

root = os.environ.get("OBJECT_STUDIO_CHECKOUT", os.getcwd())
sys.path.insert(0, root)
sys.path.insert(0, os.environ.get("OBJECT_STUDIO_FUNCTIONS_DIR", os.path.join(root, "examples")))
from object_studio.fixture_client import Fixture
import object_studio_functions as functions


def find(session, role, label=None, tab=None, window="Settings Window"):
    rows = [row for row in session.components() if row["role"] == role and row["window"] == window
            and (label is None or row["label"] == label) and (tab is None or row["tab"] == tab)]
    if len(rows) != 1:
        raise AssertionError("Expected one %s %r, got %s" % (role, label, len(rows)))
    return rows[0]


def run(kind):
    preloader = kind == "javafx" and os.environ.get("OBJECT_STUDIO_CONTRACT_PRELOADER") == "1"
    with Fixture(root, kind, preloader=preloader) as session:
        field = find(session, "textbox", "Name", "General")
        region = session.component_region(field)
        assert functions.get_textbox(session, field, window_name="Settings Window", region=region) == u"Sample"
        for kwargs in ({"window_name": "Unknown"}, {"region": (0, 0, 1, 1)}):
            try:
                functions.set_textbox(session, field, u"Invalid target", **kwargs)
            except RuntimeError:
                pass
            else:
                raise AssertionError("The scope should reject the target")
        assert functions.get_textbox(session, field) == u"Sample"
        functions.set_textbox(session, field, u"Draft value", window_name="Settings", contains=True)
        assert functions.get_textbox(session, field) == u"Draft value"
        functions.delete_textbox(session, field)
        assert functions.get_textbox(session, field) == u""
        checkbox = find(session, "checkbox", "Enabled", "General")
        functions.click_checkbox(session, checkbox)
        assert functions.check_selected_checkbox(session, checkbox, False) is False
        functions.select_checkbox(session, checkbox)
        assert functions.check_selected_checkbox(session, checkbox, True) is True
        functions.unselect_checkbox(session, checkbox)
        tab = find(session, "tabitem", "Lists", "Lists")
        assert functions.select_tab(session, tab) is True
        combo = find(session, "combobox", "Inventory Option", "Lists")
        option = functions.get_options_comboboxlist(session, combo)[-1]
        assert functions.find_in_list_comboboxlist(session, combo, option) == [option]
        functions.select_comboboxlist(session, combo, option)
        assert functions.get_selection_comboboxlist(session, combo) == [option]
        window = find(session, "window")
        assert functions.open_window(session, window) is True
        assert functions.close_window(session, window) is True
        assert functions.is_opened_window(session, window) is False
    print("PASS generated function drafts " + kind)


run("qt")
run("javafx")
