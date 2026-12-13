import copy
import unittest

from object_studio.catalog import Catalog, key, observed, property_value, suggest_missing_names
from object_studio.capture import identity_candidates
from object_studio.export import definitions


ID_FIELD = "AutomationElementIdentifiers.AutomationIdProperty"


def field(label="", tab="Advanced › Profiles", identifier="", caption=""):
    properties = {"caption": property_value(caption, "supported")} if caption else {}
    observation = {"address": {"runtime_id": "42.1", "tree_path": [0, 1]},
                   "provider_properties": {ID_FIELD: property_value(identifier, "supported")}}
    return observed(dict(window="Settings Window", tab=tab, panel="Credentials", role="textbox",
                         label=label, properties=properties, observation=observation), "qt", "synthetic test")


class SmartNameTests(unittest.TestCase):
    def test_provider_id_requires_scope_evidence_and_preserves_raw_records(self):
        profile = field(identifier="AccountReference")
        defaults = field(label="Text field 2", tab="Advanced › Defaults", identifier="AccountReference")
        original = copy.deepcopy(profile)
        self.assertEqual(profile["alias"], "")
        identity_candidates([profile, defaults])
        self.assertEqual(profile["alias"], "qt_settings_window_advanced_profiles_credentials_accountreference_textbox")
        self.assertEqual(defaults["alias"], "qt_settings_window_advanced_defaults_credentials_accountreference_textbox")
        evidence = next(candidate for candidate in profile["identity_candidates"] if candidate["field"] == ID_FIELD)
        self.assertEqual(evidence["matches_in_window_snapshot"], 2)
        self.assertEqual(evidence["matches_in_scope_snapshot"], 1)
        self.assertEqual(profile["label"], original["label"])
        self.assertEqual(profile["observation"], original["observation"])
        self.assertEqual(key(profile), key(original))

        sibling = field(label="Field 2", identifier="AccountReference")
        identity_candidates([profile, defaults, sibling])
        self.assertEqual(profile["alias"], "")
        self.assertEqual(sibling["alias"], "")
        self.assertTrue(defaults["alias"])

    def test_opaque_ids_and_address_data_do_not_supply_names(self):
        for identifier in ("42.1", "0xaddbb42", "deadbeef-23ab-42cd-89ff-34f510ac36ed", "RuntimeId_42"):
            with self.subTest(identifier=identifier):
                record = field(label="Input_2", identifier=identifier)
                identity_candidates([record])
                self.assertEqual(record["alias"], "")
                name, alias = suggest_missing_names(record, [record], "Text field")
                self.assertEqual(name, "Text field")
                self.assertTrue(alias.endswith("_text_field_textbox"))

    def test_scoped_caption_takes_precedence_and_shared_caption_is_skipped(self):
        profile = field(identifier="ProfileReference", caption="Seri Numarası")
        defaults = field(tab="Advanced › Defaults", caption="Seri Numarası")
        identity_candidates([profile, defaults])
        self.assertTrue(profile["alias"].endswith("_seri_numarasi_textbox"))
        self.assertTrue(defaults["alias"].endswith("_seri_numarasi_textbox"))

        sibling = field(label="Field", caption="Seri Numarası")
        identity_candidates([profile, defaults, sibling])
        self.assertTrue(profile["alias"].endswith("_profilereference_textbox"))
        self.assertEqual(sibling["alias"], "")
        self.assertTrue(defaults["alias"].endswith("_seri_numarasi_textbox"))

    def test_distinct_python_names_do_not_resolve_ambiguous_locator(self):
        first = field(identifier="AccountReference")
        second = field(identifier="BillingReference")
        identity_candidates([first, second])
        catalog, _ = Catalog().merge([first, second], "qt", "Settings Window")
        self.assertEqual(len({record["alias"] for record in catalog.records}), 2)
        self.assertTrue(all(record["ambiguous"] for record in catalog.records))
        with self.assertRaisesRegex(ValueError, "locator matches"):
            definitions(catalog.records)

    def test_manual_alias_survives_new_evidence_and_previous_auto_alias_can_refresh(self):
        previous = field(label="Field")
        legacy_alias = "qt_settings_window_advanced_profiles_credentials_field_textbox"
        incoming = field(label="Field", identifier="AccountReference")
        identity_candidates([incoming])
        for old_alias, expected in ((legacy_alias, incoming["alias"]), ("keep_this_name", "keep_this_name")):
            with self.subTest(old_alias=old_alias):
                catalog = Catalog([dict(previous, alias=old_alias)])
                refreshed, _ = catalog.merge([incoming], "qt", "Settings Window")
                current = refreshed.records[0]
                self.assertEqual(current["alias"], expected)
                self.assertEqual(key(current), key(previous))


if __name__ == "__main__":
    unittest.main()
