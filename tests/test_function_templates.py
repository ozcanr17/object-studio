from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from object_studio.catalog import observed
from object_studio.drafts import TYPES
from object_studio.fixture_client import Fixture
from object_studio.fixture_rpc import execute, scoped_title
from object_studio.function_templates import (catalog_function_module, default_source, function_module,
                                              object_draft_key, render)


class FunctionTemplateTests(unittest.TestCase):
    def record(self, label, role="textbox"):
        return observed(dict(window="Settings Window", tab="General", role=role, label=label), "qt", "synthetic")

    def test_builtin_functions_keep_scope_arguments_and_no_import_actions(self):
        namespace = {}
        exec(function_module(TYPES, {}), namespace)
        for name in ("select_tab", "set_textbox", "get_textbox", "delete_textbox",
                     "click_radio_button", "unselect_checkbox", "find_in_list_list",
                     "is_opened_window", "open_window", "close_window"):
            self.assertTrue(callable(namespace[name]))
        declaration = namespace["set_textbox"].__code__
        self.assertEqual(declaration.co_varnames[:declaration.co_argcount],
                         ("session", "target", "value", "window_name", "contains", "region"))

    def test_custom_body_applies_to_every_object_of_that_type(self):
        a, b = self.record("First"), self.record("Second")
        sources = {"textbox": default_source("textbox") +
                   "\ndef read_clean(session, target, prefix=''):\n  return prefix + session.get(target).strip()\n"}
        code, count, skipped = catalog_function_module([a, b], sources)
        self.assertEqual((count, skipped), (2, 0))
        ns = {}
        exec(code, ns)
        objects = SimpleNamespace(**{r["alias"]: r for r in (a, b)})
        session = Fixture(".", "qt")
        session.get = Mock(return_value=" test ")
        for record in (a, b):
            fn = ns["read_clean_" + record["alias"]]
            self.assertEqual(fn(session, objects, "A", window_name="Settings", contains=True,
                                region=(1, 2, 3, 4)), "Atest")
            scoped = session.get.call_args[0][0]
            self.assertIs(scoped["locator"], record["locator"])
            self.assertEqual(scoped["_scope"], dict(window_name="Settings", contains=True, region=(1, 2, 3, 4)))
            self.assertNotIn("_scope", record)

    def test_invalid_or_ambiguous_definitions_are_rejected_before_export(self):
        for source in ("pass", "def a(session, target, region=None):\n    pass",
                       "def a(session, target, x=print('hi')):\n    pass",
                       "def a(session, target):\n    pass\ndef a_textbox(session, target):\n    pass"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                render("textbox", source)
        a, b = self.record("First"), self.record("First")
        self.assertEqual(catalog_function_module([a, b])[1:], (0, 2))

    def test_object_draft_adds_and_overrides_only_its_own_functions(self):
        first, second = self.record("First"), self.record("Second")
        renamed = dict(first, alias="my_first")
        originals = {"textbox": default_source("textbox") +
                     "\ndef inherited(session, target):\n    return 20\n"}
        private = ("def get_textbox(session, target):\n    return 31\n\n"
                   "def custom(session, target):\n    return 42\n")
        self.assertEqual(object_draft_key(first), object_draft_key(renamed))
        overrides = {object_draft_key(first): private}
        namespace = {}
        module, count, skipped = catalog_function_module([renamed, second], originals, overrides)
        self.assertEqual((count, skipped), (2, 0))
        exec(module, namespace)
        objects = SimpleNamespace(my_first=renamed, **{second["alias"]: second})
        session = Fixture(".", "qt")
        session.get = Mock(return_value=11)
        self.assertEqual(namespace["get_my_first"](session, objects), 31)
        self.assertEqual(namespace["custom_my_first"](session, objects), 42)
        self.assertEqual(namespace["inherited_my_first"](session, objects), 20)
        self.assertEqual(namespace["get_" + second["alias"]](session, objects), 11)
        self.assertNotIn("custom_" + second["alias"], namespace)
        self.assertNotIn("def custom", function_module(("textbox",), {}, originals, overrides))
        self.assertIn("def custom_textbox", function_module(("textbox",), {"textbox": renamed}, originals, overrides))

    def test_scope_never_retargets_or_chooses_first(self):
        session = SimpleNamespace(kind="qt", titles=["Settings Window · Qt", "Secondary Window · Qt"])
        self.assertEqual(scoped_title(session, "Settings Window", "Settings", True), session.titles[0])
        self.assertEqual(scoped_title(session, "Settings Window", session.titles[0]), session.titles[0])
        for name, contains in (("Window", True), ("Secondary Window", False), ("Settings", False), (None, True)):
            with self.assertRaises(ValueError):
                scoped_title(session, "Settings Window", name, contains)

    def test_region_rejects_outside_object_and_disables_tab_navigation(self):
        session = SimpleNamespace(kind="qt", titles=["Settings Window · Qt"])
        record = self.record("First")
        record["properties"]["visible"] = {"value": True}
        acquisition = ([(record, (20, 20, 20, 20), ())], [], None, "synthetic")
        with patch("object_studio.capture.acquire_component", return_value=(acquisition, record)) as acquire, \
                patch("object_studio.capture.perform_action") as act:
            with self.assertRaisesRegex(ValueError, "outside"):
                execute(session, {"operation": "text", "locator": record["locator"], "value": "bad",
                                  "region": (0, 0, 10, 10)})
            self.assertFalse(acquire.call_args[1]["navigate"])
            act.assert_not_called()
