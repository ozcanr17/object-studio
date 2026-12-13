from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from object_studio.catalog import observed, property_value
from object_studio.drafts import TYPES, catalog_draft_module, catalog_targets, draft, draft_module, technical_type
from object_studio.fixture_client import Fixture
from object_studio.objects import objects_content
from object_studio.ui_text import ROLES


def component(role, label="Inventory"):
    return observed(dict(window="Settings Window", tab="Lists", label=label, role=role),
                    "qt", "synthetic")


class DraftTests(unittest.TestCase):
    def test_each_role_has_a_separate_importable_block(self):
        self.assertFalse({technical_type(name) for name in ROLES}.difference(TYPES))
        self.assertTrue({"group", "tree", "combobox_item", "unit_button"}.issubset(TYPES))
        namespace = {}
        exec(draft_module(TYPES, {}), namespace)
        for name in TYPES:
            self.assertTrue(callable(namespace["check_" + name]))
            compile(draft(name), name, "exec")

    def test_use_real_core_export_and_skip_ambiguous_names_and_locators(self):
        table = component("table")
        table["alias"] = "inventory_items"
        other = component("button")
        other["alias"] = table["alias"]
        self.assertFalse(catalog_targets([table, other]))
        self.assertFalse(catalog_targets([table, dict(table, alias="another_table")]))
        self.assertFalse(catalog_targets([dict(table, ambiguous=True)]))
        with self.assertRaises(ValueError):
            draft("table", dict(table, alias="call()"))
        namespace = {}
        exec(objects_content([table], core=True), namespace)
        objects = SimpleNamespace(**namespace)
        script = {}
        exec(draft_module(["table"], {"table": table}), script)
        session = Fixture(".", "qt")
        session.assert_matches = Mock()
        row = {"ID": "3", "Quantity": "15"}
        script["check_table"](session, objects, row, seconds=7)
        session.assert_matches.assert_called_once_with(objects.inventory_items, "table_row", row, seconds=7)

    def test_binding_respects_read_only_and_variant(self):
        note = component("textbox")
        note["properties"]["read_only"] = property_value(True, "supported")
        self.assertNotIn("set_text", draft("textbox", note))
        combo = component("combobox")
        combo["properties"]["control_variant"] = property_value("comboboxlist", "supported")
        combo["properties"]["unit_for"] = property_value("temperature", "supported")
        self.assertEqual(set(catalog_targets([combo])), {"comboboxlist", "combobox_item", "unit_button"})

    def test_catalog_module_binds_every_eligible_alias_once(self):
        combo = dict(component("combobox"), alias="inventory")
        combo["properties"]["control_variant"] = property_value("comboboxlist", "supported")
        combo["properties"]["unit_for"] = property_value("temperature", "supported")
        second_combo = dict(component("combobox", "Stock"), alias="stock")
        custom = dict(component("provider_specific"), alias="custom_panel")
        records = [combo, second_combo, custom]
        records.extend([
            dict(component("table"), alias="duplicate"),
            dict(component("button"), alias="duplicate"),
            dict(component("textbox"), alias="ambiguous", ambiguous=True),
            dict(component("label"), alias="bad()"),
            dict(component("slider"), alias="first_slider"),
            dict(component("slider"), alias="second_slider"),
            dict(component("window"), alias="no_locator", locator={}),
        ])
        code, included, excluded = catalog_draft_module(records)
        self.assertEqual((included, excluded), (3, 7))
        namespace = {}
        exec(code, namespace)
        self.assertEqual({name for name in namespace if name.startswith("check_")},
                         {"check_inventory", "check_stock", "check_custom_panel"})
        data = {}
        exec(objects_content(records[:3], core=True), data)
        objects = SimpleNamespace(**data)
        session = Fixture(".", "qt")
        session.get = Mock()
        session.select = Mock()
        session.assert_matches = Mock()
        session.component_region = Mock()
        session.get.return_value = ["Books"]
        namespace["check_inventory"](session, objects, ["Books"], choose="Books")
        session.get.assert_called_once_with(objects.inventory, "options", timeout=2)
        session.select.assert_called_once_with(objects.inventory, "Books")
        namespace["check_stock"](session, objects, ["Pencils"])
        session.assert_matches.assert_called_with(objects.stock, "selection", ["Pencils"], seconds=2)
        namespace["check_custom_panel"](session, objects)
        session.component_region.assert_called_once_with(objects.custom_panel, timeout=2)

    def test_empty_catalog_produces_no_functions(self):
        code, included, excluded = catalog_draft_module([])
        self.assertEqual((included, excluded), (0, 0))
        self.assertNotIn("def check_", code)

    def test_no_implicit_writes_or_ambiguous_selection(self):
        code = {}
        exec(draft_module(TYPES, {}), code)
        session = Fixture(".", "qt")
        session.assert_matches = Mock()
        session.set_text = Mock()
        session.select = Mock()
        session.get = Mock(return_value=["A", "A"])
        code["check_textbox"](session, {}, "")
        session.set_text.assert_not_called()
        with self.assertRaises(AssertionError):
            code["check_comboboxlist"](session, {}, ["A"], choose="A")
        session.select.assert_not_called()
