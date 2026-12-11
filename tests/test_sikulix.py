import ast
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from object_studio import fixture_client
from object_studio.catalog import Catalog, observed, property_value
from object_studio.export import Preview
from object_studio.sikulix import sikulix_name, sikulix_project


def observation(label, role, properties, tab="General"):
    props = {field: property_value(value, "supported") for field, value in properties.items()}
    props.update(visible=property_value(True, "supported"), enabled=property_value(True, "supported"))
    return observed(dict(label=label, role=role, window="Settings Window", tab=tab, properties=props),
                    "qt", "test · synthetic unit input")


class SikuliXProjectTests(unittest.TestCase):
    def test_project_shape_and_component_wrappers(self):
        field = observation("Name", "textbox", {"value": "Sample", "read_only": False})
        combo = observation("Profile", "combobox", {"options": ["Koyu Mod", "Köyü Mod", "Same", "Same"]})
        hidden = observation("Description", "textbox", {"value": "", "read_only": False}, "Appearance")
        hidden["availability"] = "hidden"
        hidden["properties"]["visible"] = property_value(False, "supported")
        unavailable = observation("Other field", "textbox", {"value": "", "read_only": False})
        unavailable["availability"] = "unavailable"
        files = sikulix_project("lab_demo", [field, combo, hidden, unavailable])
        self.assertEqual(files, sikulix_project("lab_demo", [unavailable, hidden, combo, field]))
        for path, content in files.items():
            if path.suffix == ".py":
                ast.parse(content.decode("utf-8"))
        launch = Path("lab_demo.sikuli/lab_demo.py")
        images = Path("lab_demo_image_lib.sikuli/lab_demo_image_lib.py")
        library = Path("lab_demo_lib.sikuli/lab_demo_lib.py")
        generated = Path("lab_demo_lib_gen.sikuli/lab_demo_lib_gen.py")
        self.assertEqual(set(files), {launch, images, library, generated,
                                     generated.parent / "fixture_client.py", generated.parent / "components.json"})
        self.assertIn(b"_item_koyu_mod.png", files[images])
        self.assertIn(b"_item_koyu_mod_2.png", files[images])
        self.assertNotIn(b"_item_same.png", files[images])
        field_alias = field["alias"].encode("ascii")
        self.assertIn(b"def read_" + field_alias, files[generated])
        self.assertIn(b"def clear_" + field_alias, files[generated])
        self.assertIn(b"def set_text_" + field_alias, files[generated])
        self.assertIn(b"def set_text_" + hidden["alias"].encode("ascii"), files[generated])
        self.assertNotIn(b"def set_text_" + unavailable["alias"].encode("ascii"), files[generated])
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            Preview(destination, files, create_only=(library,)).write()
            catalog = Catalog.load(destination / generated.parent / "components.json")
            self.assertEqual({row["alias"] for row in catalog.records},
                             {field["alias"], combo["alias"], hidden["alias"], unavailable["alias"]})

    def test_dispatch_scopes_arguments_and_named_cells(self):
        record = observation("Inventory", "table", {
            "headers": ["Value", "Label"], "cells": [{"row": 0, "column": 1, "label": "Example"}],
        }, "Lists")
        files = sikulix_project("lab_demo", [record])
        generated = Path("lab_demo_lib_gen.sikuli/lab_demo_lib_gen.py")
        namespace = {}
        with patch.dict(sys.modules, {"fixture_client": fixture_client}):
            exec(compile(files[generated], str(generated), "exec"), namespace)

        class FixtureSpy:
            kind = "qt"

            def operate(self, component, action, **parameters):
                self.last_request = component["locator"], action, parameters
                return record

        fixture = FixtureSpy()
        bounds = (1, 2, 30, 40)
        read_cell = namespace["get_cell_" + record["alias"]]
        self.assertEqual(read_cell(fixture, 0, "Label", window="settings", exact=False, region=bounds, timeout=1.5),
                         "Example")
        self.assertEqual(fixture.last_request, (record["locator"], "read", {"region": bounds, "timeout": 1.5}))
        self.assertEqual(read_cell(fixture, 0, 1, window="Settings Window · Qt"), "Example")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            read_cell(fixture, 0, 1, window="Window", exact=False)
        with self.assertRaisesRegex(ValueError, "does not contain"):
            read_cell(fixture, 0, 1, window="Secondary Window")
        with self.assertRaisesRegex(ValueError, "unavailable"):
            namespace["run_action"](fixture, record["alias"], "text", value="unavailable")
        with self.assertRaisesRegex(ValueError, "indices"):
            read_cell(fixture, True, 1)

    def test_invalid_names_and_unsupported_only_export(self):
        for name in ("../foo", "a.b", "CON", "con", "a" * 41, "1fixture", "örnek"):
            with self.assertRaises(ValueError):
                sikulix_name(name)
        self.assertEqual(sikulix_name("fixture_demo"), "fixture_demo")
        with self.assertRaisesRegex(ValueError, "Desteklenen"):
            sikulix_project("fixture_demo", [observation("Canvas", "canvas", {})])


if __name__ == "__main__":
    unittest.main()
