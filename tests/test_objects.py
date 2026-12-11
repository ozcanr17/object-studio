from pathlib import Path
import tempfile
import unittest

from object_studio.catalog import Catalog, key, observed, property_value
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

    def test_display_label_survives_refresh_without_replacing_selector_or_address(self):
        original = sample()
        original["display_label"] = "Özel alan"
        incoming = sample()
        incoming["observation"]["address"]["runtime_id"] = "42.2"
        catalog, _ = Catalog([original]).merge([incoming], "qt", "Settings Window")
        current = catalog.records[0]
        self.assertEqual(current["display_label"], "Özel alan")
        self.assertEqual(key(current), key(original))
        self.assertNotEqual(current["observation"]["address"], original["observation"]["address"])


if __name__ == "__main__":
    unittest.main()
