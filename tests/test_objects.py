from pathlib import Path
import tempfile
import unittest

from object_studio.catalog import Catalog, key, observed, property_value
from object_studio.capture import normalize
from object_studio.colors import color_family
from object_studio.export import Preview
from object_studio.objects import load_objects, objects_file


def sample():
    return observed({"window": "Settings Window", "label": "", "role": "textbox",
                     "properties": {"visible": property_value(True, "supported")},
                     "observation": {"address": {"tree_path": [1, 2], "runtime_id": "42.1"},
                                     "provider_properties": {"SomeFutureProperty": {
                                         "status": "supported", "value": {"description": "Örnek", "index": 0}},
                                         "MissingProperty": {"status": "unavailable"}}}},
                    "qt", "test · synthetic observation")


class ObjectExportTests(unittest.TestCase):
    def test_color_families_preserve_raw_observation(self):
        cases = {"#16734e": "Yeşil", "#a52336": "Kırmızı", "#ffa347": "Turuncu",
                 "#f3d24a": "Sarı", "#808080": "Gri", "#0c0b0a": "Siyah", "#fafafa": "Beyaz",
                 "#2862b5": "Mavi", "#8539a5": "Mor", "#996633": "Kahverengi"}
        for value, family in cases.items():
            with self.subTest(value=value):
                self.assertEqual(color_family(value), family)
        self.assertIsNone(color_family("#80ff0000"))
        widget = sample()
        widget["properties"]["background"] = property_value("#ffa347", "supported", "Fixture")
        legacy = {"format": "object-studio-fixtures", "schema": 1, "components": [widget]}
        props = Catalog.from_document(legacy).records[0]["properties"]
        self.assertEqual(props["background"], property_value("#ffa347", "supported", "Fixture"))
        self.assertEqual(props["background_family"]["value"], "Turuncu")

    def test_one_data_module_preserves_dynamic_fields_and_blank_source_label(self):
        record = sample()
        record["display_label"] = "Özel alan"
        record["ambiguous"] = True
        files = objects_file("playground", [record])
        relative = Path("playground_objects.sikuli/playground_objects.py")
        self.assertEqual(list(files), [relative])
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            preview = Preview(base, files)
            self.assertFalse((base / relative).exists())
            preview.write()
            path = base / relative
            self.assertEqual(load_objects(path).records, [record])
            path.write_bytes(path.read_bytes() + b"\nraise RuntimeError('This must not run')\n")
            self.assertEqual(load_objects(path).records, [record])

    def test_alias_survives_refresh_without_replacing_selector_or_address(self):
        original = sample()
        original["alias"] = "manual_alias"
        incoming = sample()
        incoming["observation"]["address"]["runtime_id"] = "42.2"
        catalog, _ = Catalog([original]).merge([incoming], "qt", "Settings Window")
        current = catalog.records[0]
        self.assertEqual(current["alias"], "manual_alias")
        self.assertEqual(key(current), key(original))
        self.assertNotEqual(current["observation"]["address"], original["observation"]["address"])

    def test_adjacent_caption_and_duplicate_candidates(self):
        def node(parent, role, label, bounds):
            return {"parent": parent, "role": role, "label": label, "rect": bounds, "depth": parent + 1,
                    "props": {"visible": property_value(True, "supported")}}

        raw = [node(-1, "Window", "Settings Window", [0, 0, 500, 300]),
               node(0, "Pane", "", [0, 0, 450, 70]),
               node(1, "Text", "Reference", [1, 5, 75, 20]), node(1, "Edit", "Field", [85, 5, 200, 20])]
        rows, _ = normalize(raw, "qt", "Settings Window", "synthetic unit test")
        field = next(row for row, _, _ in rows if row["role"] == "textbox")
        self.assertEqual(field["locator"]["accessible_name"], "Field")
        self.assertTrue(field["alias"].endswith("reference_textbox"))
        self.assertEqual(field["properties"]["caption_method"]["value"], "adjacent_same_container")
        raw.append(node(1, "Edit", "Field", [90, 5, 150, 20]))
        rows, _ = normalize(raw, "qt", "Settings Window", "synthetic unit test")
        fields = [row for row, _, _ in rows if row["role"] == "textbox"]
        self.assertEqual(len(fields), 2)
        self.assertTrue(all("caption" not in row["properties"] for row in fields))
        self.assertTrue(all(row["identity_candidates"][0]["matches_in_window_snapshot"] == 2 for row in fields))


if __name__ == "__main__":
    unittest.main()
