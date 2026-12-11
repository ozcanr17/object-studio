"""Run with SikuliX 2.0.5 or Python 2.7 from the exported demo bundle."""

import os
import sys


bundle_path = globals().get("getBundlePath")
script_file = globals().get("__file__") or sys.argv[0]
bundle = bundle_path() if bundle_path else os.path.dirname(os.path.abspath(script_file))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.normpath(bundle)), "components_lib.sikuli"))

from components_lib import qt_settings_window_general_enabled_checkbox, qt_settings_window_general_name_textbox
from components_lib import qt_settings_window_lists_inventory_list_list
from components_lib import swing_settings_window_general_enabled_checkbox, swing_settings_window_general_name_textbox
from components_lib import swing_settings_window_lists_inventory_list_list
from fixture_client import Fixture


def exercise(checkout, kind, name, enabled, inventory):
    with Fixture(checkout, kind) as fixture:
        text = u"IDE: \u0130\u011fne " + kind
        fixture.set_text(name, text)
        assert fixture.read_property(name, "value") == text
        print(kind + " PASS write and read text")
        fixture.clear(name)
        assert fixture.read_property(name, "value") == u""
        print(kind + " PASS clear and read empty text")

        fixture.set_checked(enabled, False)
        assert fixture.read_property(enabled, "selected") is False
        fixture.set_checked(enabled, True)
        assert fixture.read_property(enabled, "selected") is True
        print(kind + " PASS check, uncheck and read")

        fixture.open_tab("Lists")
        options = fixture.read_property(inventory, "options")
        assert len(options) == 64
        fixture.select(inventory, options[-1])
        assert options[-1] in fixture.read_property(inventory, "selection")
        print(kind + " PASS read all 64 options, select and read selection")


checkout = os.environ.get("OBJECT_STUDIO_CHECKOUT")
if not checkout:
    raise RuntimeError("Set OBJECT_STUDIO_CHECKOUT or launch the IDE with tools/sikulix.ps1.")
exercise(checkout, "qt", qt_settings_window_general_name_textbox,
         qt_settings_window_general_enabled_checkbox, qt_settings_window_lists_inventory_list_list)
exercise(checkout, "swing", swing_settings_window_general_name_textbox,
         swing_settings_window_general_enabled_checkbox, swing_settings_window_lists_inventory_list_list)
print("PASS Object Studio Qt + Swing exported fixture demo")
