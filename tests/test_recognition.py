import unittest

from object_studio.capture import identity_candidates
from object_studio.catalog import key, property_value, suggest_missing_names
from object_studio.recognition import ScanReport, assess
from tests.test_smart_names import field


def observe(report, *records):
    identity_candidates(records)
    rows = [(record, None, 1) for record in records]
    report.observe([("Settings Window", (rows, set(), None, "test"))], 0.25)


class RecognitionTests(unittest.TestCase):
    def test_type_fallback_uses_context_without_repeating_type(self):
        record = field(label="Input_2")
        label, alias = suggest_missing_names(record, [record], "textbox")
        self.assertEqual(label, "textbox")
        self.assertEqual(alias, "qt_settings_window_advanced_profiles_credentials_textbox")

    def test_evidence_independent_of_edited_name(self):
        record = field(label="Input", identifier="DeliveryAddress")
        identity_candidates([record])
        identity = key(record)
        record.update(alias="my_field", display_label="Custom")
        self.assertEqual(assess(record), ("high", "identifier", "DeliveryAddress"))
        self.assertEqual(key(record), identity)
        self.assertEqual(assess(record, collision=True).level, "ambiguous")
        record["availability"] = "unavailable"
        self.assertEqual(assess(record).level, "unknown")

    def test_transient_javafx_ids_never_raise_confidence(self):
        record = field(identifier="JavaFX11")
        identity_candidates([record])
        self.assertEqual(record["alias"], "")
        self.assertEqual(assess(record).level, "low")
        record["identity_candidates"] = None
        self.assertEqual(assess(record).level, "unknown")

    def test_provider_link_and_geometry_have_different_weights(self):
        record = field(caption="Name")
        identity_candidates([record])
        for method, expected in (("provider_relation", "high"), ("adjacent_same_container", "medium")):
            record["properties"]["caption_method"] = property_value(method, "supported")
            self.assertEqual(assess(record).level, expected)
        record["properties"]["caption"]["value"] = "Other"
        self.assertEqual(assess(record).level, "low")

    def test_refresh_preserves_other_tabs_without_counting_duplicates_twice(self):
        report = ScanReport()
        first = field(label="Name")
        second = field(label="Name", tab="Advanced › Defaults")
        observe(report, first)
        observe(report, second)
        observe(report, first)
        self.assertEqual(report.counts(), {"medium": 2, "unique": 2, "unsupported": 2})
        self.assertEqual(report.passes, 3)
        self.assertEqual(report.seconds, 0.75)
        self.assertEqual(len(report.entries()), 2)
        self.assertEqual(len(report.windows), 1)

    def test_collisions_count_each_member_until_resolved(self):
        report = ScanReport()
        a, b = field(identifier="Billing"), field(identifier="Shipping")
        observe(report, a, b)
        observe(report, a, b)
        self.assertEqual(report.counts(), {"ambiguous": 2, "missing": 2, "unsupported": 2})
        observe(report, a)
        self.assertEqual(report.counts(), {"high": 1, "unique": 1, "missing": 1, "unsupported": 1})

    def test_partial_data_and_read_only_are_independent(self):
        record = field(label="Items")
        record["properties"].update(options=property_value(["A"], "supported"),
                                    read_only=property_value(True, "supported"))
        record["availability"] = "hidden"
        report = ScanReport()
        observe(report, record)
        self.assertEqual(report.counts()["partial"], 1)
        self.assertEqual(report.counts()["readonly"], 1)
        self.assertEqual(report.counts()["hidden"], 1)
        record["properties"].update(options_coverage=property_value("complete", "supported"),
                                    read_only=property_value(False, "supported"))
        observe(report, record)
        self.assertEqual(report.counts()["partial"], 0)
        self.assertEqual(report.counts()["readonly"], 0)
