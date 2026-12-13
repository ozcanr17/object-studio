import unittest
from unittest.mock import Mock

from object_studio.catalog import observed
from object_studio.fixture_client import Fixture
from object_studio.objects import check_script


class CheckScriptTests(unittest.TestCase):
    def setUp(self):
        self.record = observed(dict(label="Inventory Table", tab="Lists", window="Settings Window",
                                    role="table"), "qt", "synthetic")

    def test_snippet_replays_exact_types_and_locator(self):
        session = Fixture(".", "qt")
        session.assert_matches = Mock()
        self.record["alias"] = "session"
        for field, value in (("table_row", {"ID": "3", "Name": 'a"\n\\İ\u2028b'}),
                             ("selected", False), ("selection", ["İçerik"]), ("value", 12.5)):
            text = check_script(self.record, field, value, 9)
            exec(text, {"session": session})
            target = session.assert_matches.call_args[0][0]
            self.assertEqual(target["locator"], self.record["locator"])
            self.assertEqual(set(target), {"alias", "locator", "role"})
            session.assert_matches.assert_called_with(target, field, value, seconds=9)

    def test_standalone_and_unsupported(self):
        code = check_script(self.record, "table_row", {"ID": "3"}, 2, "standalone")
        compile(code, "test.py", "exec")
        self.assertIn('with Fixture(root, "qt") as session:', code)
        self.record["locator"]["window"] = "Secondary Window"
        with self.assertRaises(ValueError):
            check_script(self.record, "value", "", 2, "standalone")
        self.record["ambiguous"] = True
        with self.assertRaises(ValueError):
            check_script(self.record, "value", "", 2)

    def test_catalog_uses_exported_variable_only(self):
        from types import SimpleNamespace
        from object_studio.objects import objects_content
        namespace = {}
        exec(objects_content([self.record], core=True), namespace)
        code = check_script(self.record, "table_row", {"ID": "3"}, 2, "catalog")
        session = Fixture(".", "qt")
        session.assert_matches = Mock()
        exec(code, {"session": session, "objects": SimpleNamespace(**namespace)})
        target = session.assert_matches.call_args[0][0]
        self.assertEqual(target["locator"], self.record["locator"])
        self.record["alias"] = "bad()"
        with self.assertRaises(ValueError):
            check_script(self.record, "value", "", 2, "catalog")

    def test_assertion_distinguishes_false_mismatch_and_provider_error(self):
        client = Fixture(".", "qt")
        observation = {"status": "supported", "value": False}
        client.expect = Mock(return_value={"matched": True, "observed": observation})
        self.assertIs(client.assert_matches(self.record, "selected", False), False)
        client.expect.return_value = {"matched": False, "observed": observation, "expected": True}
        with self.assertRaisesRegex(AssertionError, "expected True, observed False"):
            client.assert_matches(self.record, "selected", True)
        client.expect.return_value = {"matched": False, "observed": None, "expected": False}
        with self.assertRaisesRegex(RuntimeError, "unavailable"):
            client.assert_matches(self.record, "selected", True)
