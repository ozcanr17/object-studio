import ast
from pathlib import Path
import tempfile
import unittest

from object_studio.catalog import Catalog, key, observed, option_names, property_value, suggestion
from object_studio.export import CATALOG, CLIENT, EXAMPLE, PYTHON, Preview, definitions


def record(label="Örnek Tema", tab="Görünüm", window="Settings Window", role="combobox", **extra):
    row = dict(label=label, tab=tab, window=window, role=role, **extra)
    return observed(row, "qt", "test · synthetic unit input")


class CatalogTests(unittest.TestCase):
    def test_unicode_readable_alias_separate_from_name_and_locator(self):
        widget = record("Örnek Çok Kelimeli Seçenek")
        self.assertEqual(widget["alias"], "qt_settings_window_gorunum_combobox_ornek_cok_kelimeli_secenek")
        self.assertEqual(widget["label"], widget["locator"]["accessible_name"])
        self.assertEqual(suggestion("", "", "", "print", ""), "")

    def test_scope_dedup_and_manual_fields(self):
        general = record("Apply", "General")
        appearance = record("Apply", "Appearance")
        second = record("Apply", "", "Secondary Window")
        first, changes = Catalog().merge([general, appearance], "qt", "Settings Window", {"General"})
        self.assertEqual(len(changes), 2)
        first.records[0].update(alias="manual_alias", description="Keep this text")
        second_pass, changes = first.merge([general], "qt", "Settings Window", {"General"})
        self.assertFalse(changes)
        self.assertEqual(second_pass.records[0]["alias"], "manual_alias")
        self.assertEqual(second_pass.records[0]["description"], "Keep this text")
        self.assertEqual(second_pass.records[1]["availability"], "observed")
        next_pass, _ = second_pass.merge([second], "qt", "Secondary Window", {""})
        self.assertEqual(len(next_pass.records), 3)
        missing, _ = second_pass.merge([], "qt", "Settings Window", {"General"})
        self.assertEqual(missing.records[0]["availability"], "unavailable")

    def test_unit_selector_alias_uses_observed_measurement_and_keeps_locator(self):
        properties = {"unit_for": property_value("Sıcaklık", "supported", "fixture"),
                      "options": property_value(["°C", "Kelvin"], "supported", "fixture")}
        units = record("Temperature Unit", "Readings", properties=properties)
        self.assertEqual(units["alias"], "qt_settings_window_readings_sicaklik_unit_button")
        self.assertEqual(units["locator"]["role"], "combobox")
        self.assertEqual(units["locator"]["accessible_name"], "Temperature Unit")
        self.assertEqual(option_names(units)["Kelvin"], units["alias"] + "_item_kelvin")

        previous = dict(units, alias="qt_settings_window_readings_combobox_temperature_unit")
        restored = Catalog.from_document({"format": "object-studio-fixtures", "schema": 1,
                                          "components": [previous]}).records[0]
        self.assertEqual(restored["alias"], units["alias"])
        manual = Catalog([dict(units, alias="manual_units")])
        refreshed, _ = manual.merge([units], "qt", "Settings Window", {"Readings"})
        self.assertEqual(refreshed.records[0]["alias"], "manual_units")

        unknown = record("Temperature Unit", "Readings", properties={"unit_for": property_value(status="unknown")})
        self.assertEqual(unknown["alias"], previous["alias"])

    def test_ambiguity_and_alias_collision_block_export(self):
        first = record()
        results, _ = Catalog().merge([first, first], "qt", "Settings Window", {"Görünüm"})
        self.assertEqual(len(results.records), 2)
        self.assertTrue(all(widget["ambiguous"] for widget in results.records))
        with self.assertRaisesRegex(ValueError, "locator matches"):
            definitions(results.records)
        second = record("Another name")
        second["alias"] = first["alias"]
        with self.assertRaisesRegex(ValueError, "aliases collide"):
            definitions([first, second])

    def test_false_empty_hidden_and_unknown_are_distinct(self):
        fixture = record(properties={"visible": property_value(False, "supported"),
                                    "value": property_value("", "supported")})
        self.assertEqual(fixture["availability"], "hidden")
        self.assertEqual(fixture["properties"]["value"]["value"], "")
        self.assertEqual(fixture["properties"]["border"]["status"], "unknown")
        self.assertEqual(fixture["properties"]["selected"]["status"], "unsupported")
        self.assertEqual(fixture["properties"]["visible"]["value"], False)


class ExportTests(unittest.TestCase):
    def test_create_only_hook_keeps_unmanaged_file_and_detects_creation_race(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            hook = Path("playground_lib.sikuli/playground_lib.py")
            files = {hook: b"def hook():\n    return 'example'\n"}
            preview = Preview(root, files, create_only=(hook,))
            self.assertIn("+def hook()", preview.diff())
            self.assertEqual(preview.write(), [])
            path = root / hook
            self.assertEqual(path.read_bytes(), files[hook])
            custom = b"# Manual hook\r\ndef hook():\r\n    return 'user'\r\n"
            path.write_bytes(custom)
            preserved = Preview(root, files, create_only=(hook,))
            self.assertIn("Unchanged", preserved.diff())
            self.assertEqual(preserved.write(), [])
            self.assertEqual(path.read_bytes(), custom)

            new_hook = Path("other_lib.sikuli/other_lib.py")
            stale = Preview(root, {new_hook: files[hook]}, create_only=(new_hook,))
            other = root / new_hook
            other.parent.mkdir()
            other.write_bytes(custom)
            with self.assertRaisesRegex(ValueError, "changed since preview"):
                stale.write()
            self.assertEqual(other.read_bytes(), custom)

    def test_preview_round_trip_determinism_and_python_syntax(self):
        widget = record()
        options = [(widget, ["Koyu Mod", "Örnek Uzun Kelimeli Seçenek"])]
        files = definitions([widget], options, project=True)
        self.assertEqual(files, definitions([widget], options, project=True))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            preview = Preview(root, files)
            self.assertFalse((root / PYTHON).exists())
            self.assertIn("+fixture_catalog", preview.diff())
            self.assertEqual(preview.write(), [])
            self.assertTrue((root / EXAMPLE).is_file())
            self.assertTrue((root / CLIENT).is_file())
            self.assertEqual(key(Catalog.load(root / CATALOG).records[0]), key(widget))
            self.assertIn("Örnek Uzun Kelimeli Seçenek", (root / PYTHON).read_text(encoding="utf-8"))
            ast.parse((root / PYTHON).read_text(encoding="utf-8"))
            ast.parse((root / CLIENT).read_text(encoding="utf-8"))
            self.assertEqual(Preview(root, files).write(), [])

    def test_option_viewports_merge_by_label_and_keep_current_visibility(self):
        first = record(properties={"options": property_value(["One", "Two words"], "supported"),
                                   "visible_options": property_value(["One", "Two words"], "supported")})
        later = record(properties={"options": property_value(["Two words", "Three"], "supported"),
                                   "visible_options": property_value(["Two words", "Three"], "supported")})
        catalog, _ = Catalog().merge([first], "qt", "Settings Window")
        catalog, _ = catalog.merge([later], "qt", "Settings Window")
        props = catalog.records[0]["properties"]
        self.assertEqual(props["options"]["value"], ["One", "Two words", "Three"])
        self.assertEqual(props["visible_options"]["value"], ["Two words", "Three"])

    def test_manual_code_newlines_backup_and_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = record()
            Preview(root, definitions([original])).write()
            path = root / PYTHON
            manual = b"\r\n# Keep manual code byte for byte\r\nlocal_setting = True\r\n"
            before = path.read_bytes().replace(b"\n", b"\r\n") + manual
            path.write_bytes(before)
            new = record("Yeni Seçim")
            preview = Preview(root, definitions([new]))
            self.assertIn("Yeni", preview.diff())
            backups = preview.write()
            self.assertTrue(path.read_bytes().endswith(manual))
            self.assertTrue(any(backup.read_bytes() == before for backup in backups))
            stale = Preview(root, definitions([original]))
            concurrent = path.read_bytes() + b"# concurrent edit\n"
            path.write_bytes(concurrent)
            with self.assertRaisesRegex(ValueError, "changed since preview"):
                stale.write()
            self.assertEqual(path.read_bytes(), concurrent)

    def test_unmanaged_python_and_simultaneous_export_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = definitions([record()])
            preview = Preview(root, files)
            lock = root / ".object-studio-export.lock"
            lock.touch()
            with self.assertRaisesRegex(ValueError, "already in progress"):
                preview.write()
            lock.unlink()
            (root / PYTHON.parent).mkdir()
            (root / PYTHON).write_text("def manual(): pass")
            with self.assertRaisesRegex(ValueError, "generated section"):
                Preview(root, files)


if __name__ == "__main__":
    unittest.main()
