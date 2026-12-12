from copy import deepcopy
import unittest

from object_studio.comparison import compare


def record(name, value=False, availability="observed"):
    return {"locator": {"fixture": "qt", "window": "Settings Window", "accessible_name": name},
            "availability": availability, "properties": {"selected": {"status": "supported", "value": value}},
            "observation": {"address": {"runtime_id": 42}}, "alias": "example"}


class ComparisonTests(unittest.TestCase):
    def test_runtime_address_and_alias_are_ignored_but_property_type_matters(self):
        before = record("Example")
        after = deepcopy(before)
        after["observation"]["address"]["runtime_id"] = 77
        after["alias"] = "renamed"
        self.assertEqual(compare([before], [after]), [])
        after["properties"]["selected"]["value"] = 0
        difference, = compare([before], [after])
        self.assertEqual(difference["field"], "selected")
        self.assertIs(difference["before"]["value"], False)
        self.assertIs(type(difference["after"]["value"]), int)

    def test_hidden_or_ambiguous_matches_do_not_report_stale_value_changes(self):
        known, hidden = record("A"), record("A", True, "hidden")
        duplicate = record("B")
        missing = record("C")
        added = record("D")
        changes = compare([known, duplicate, deepcopy(duplicate), missing], [hidden, duplicate, added])
        self.assertEqual([item["kind"] for item in changes], ["property", "ambiguous", "missing", "added"])
        self.assertEqual(changes[0]["field"], "availability")
        self.assertEqual(changes[1]["before"], 2)

    def test_unknown_status_is_distinct_from_false_and_report_is_frozen(self):
        old, current = record("Example"), record("Example")
        old["properties"]["selected"] = {"status": "unknown"}
        difference, = compare([old], [current])
        current["properties"]["selected"]["value"] = True
        self.assertEqual(difference["before"], {"status": "unknown"})
        self.assertEqual(difference["after"], {"status": "supported", "value": False})
