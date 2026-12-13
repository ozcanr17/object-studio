import json
from pathlib import Path
import runpy
import tempfile
import unittest

from object_studio.catalog import (Catalog, describe_colors, display_role, key, observed, property_value,
                                   option_names, review_records, suggest_missing_names)
from object_studio.capture import apply_awt_data, identity_candidates, normalize, prepare_expected, snapshot_observation
from object_studio.colors import color_family
from object_studio.export import Preview, python_literal
from object_studio.export_fields import CORE_FIELDS, field_inventory
from object_studio.objects import LARGE_LITERAL, LINE_WIDTH, load_objects, objects_file, preview_catalog_save


def sample():
    return observed({"window": "Settings Window", "label": "", "role": "textbox",
                     "properties": {"visible": property_value(True, "supported")},
                     "observation": {"address": {"tree_path": [1, 2], "runtime_id": "42.1"},
                                     "provider_properties": {"SomeFutureProperty": {
                                         "status": "supported", "value": {"description": "Örnek", "index": 0}},
                                         "MissingProperty": {"status": "unavailable"}}}},
                    "qt", "test · synthetic observation")


class ObjectExportTests(unittest.TestCase):
    def test_review_distinguishes_absent_data_from_incomplete_observations(self):
        first = dict(sample(), alias="field", label="First", availability="hidden")
        self.assertEqual(review_records([first]), [])
        second = dict(sample(), alias="field", label="Second", availability="unavailable")
        second["properties"]["options"] = property_value(["A", "A"], "supported")
        second["properties"]["ambiguous_options"] = property_value(["A"], "supported")
        catalog = Catalog.from_document({"format": "object-studio-fixtures", "schema": 1,
                                         "components": [first, second]})
        reasons = [code for _, code in review_records(catalog.records)]
        self.assertNotIn("ambiguous", catalog.records[0])
        self.assertEqual(reasons.count("duplicate_alias"), 2)
        self.assertEqual(reasons.count("ambiguous"), 2)
        self.assertEqual(reasons.count("unavailable"), 1)
        self.assertIn("partial_options", reasons)
        self.assertIn("duplicate_options", reasons)
        self.assertEqual(review_records(catalog.records[:1]), [])

    def test_missing_names_use_context_and_leave_the_locator_intact(self):
        row = sample()
        row["properties"]["caption"] = property_value("Serial Number", "supported")
        locator = key(row)
        self.assertEqual([code for _, code in review_records([row])], ["missing_label", "missing_alias"])
        label, alias = suggest_missing_names(row, [row], "Text field")
        self.assertEqual(label, "Serial Number")
        other = dict(row, alias=alias, label="Other")
        self.assertEqual(suggest_missing_names(row, [row, other], "Text field"), (label, alias + "_2"))
        row.update(display_label=label, alias=alias)
        self.assertEqual(key(row), locator)
        self.assertEqual(review_records([row]), [])
        self.assertEqual(suggest_missing_names(row, [row], "Text field"), (label, alias))

    def test_name_suggestions_skip_shared_provider_ids(self):
        row = sample()
        row["identity_candidates"] = [
            dict(field="AutomationId", value="GenericEditor", matches_in_window_snapshot=2),
            dict(field="accessible_id", value="ProductName", matches_in_window_snapshot=1)]
        self.assertEqual(suggest_missing_names(row, [row], "Textbox")[0], "ProductName")
        row["identity_candidates"].pop()
        self.assertEqual(suggest_missing_names(row, [row], "Textbox")[0], "Textbox")

    def test_save_reopened_catalog_keeps_path_backup_and_manual_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = objects_file("original", [dict(sample(), alias="original")], core=True)
            Preview(root, files).write()
            path = root / next(iter(files))
            original = path.read_bytes() + b"\n# maintained outside Object Studio\n"
            path.write_bytes(original)
            records = load_objects(path).records
            records[0].update(alias="revised", display_label="Fixture name")
            backups = preview_catalog_save(path, original, records).write()
            self.assertEqual(backups[0].read_bytes(), original)
            self.assertTrue(path.read_bytes().endswith(b"# maintained outside Object Studio\n"))
            self.assertEqual(load_objects(path).records[0]["alias"], "revised")
            self.assertEqual(load_objects(path).records[0]["display_label"], "Fixture name")
            self.assertEqual(runpy.run_path(str(path))["OBJECTS"]["profile"], "core")
            with self.assertRaisesRegex(ValueError, "dosyası açıldıktan sonra değişti"):
                preview_catalog_save(path, original, records)

    def test_save_reopened_json_preserves_document_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            original = json.dumps({"format": "object-studio-fixtures", "schema": 1,
                                   "components": [dict(sample(), alias="choice")], "note": "Keep",
                                   "options": [{"component": "choice", "alias": "choice_item_a"}]}).encode()
            path.write_bytes(original)
            records = load_objects(path).records
            records[0]["alias"] = "new_choice"
            preview_catalog_save(path, original, records).write()
            document = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(document["note"], "Keep")
            self.assertEqual(document["options"][0]["component"], "new_choice")

    def test_awt_model_rejects_incomplete_choices_and_hidden_pixels(self):
        description = property_value("os-awt:#112233:#ffffff:1:2:QQ==", "supported")
        props = {"background": property_value("#ffeebb", "supported", "Native")}
        item = {"properties": props, "role": "combobox", "native_properties": {"description": description}}
        apply_awt_data(item)
        self.assertNotIn("options", props)
        self.assertEqual(props["background"]["source"], "Native")
        description["value"] += ":Qg=="
        apply_awt_data(item)
        self.assertEqual(props["selection"]["value"], ["B"])
        item["role"] = "canvas"
        description["value"] = "os-awt-pixels:#ffffff:#0000ff"
        props["visible"] = property_value(False, "supported")
        apply_awt_data(item)
        self.assertNotIn("rendered_colors", props)
        props["visible"] = property_value(True, "supported")
        apply_awt_data(item)
        self.assertEqual(props["rendered_colors"]["source"], "AWT render buffer")

    def test_core_catalog_keeps_locator_and_control_state_and_reopens(self):
        record = sample()
        record["alias"] = "choice"
        record["role"] = "combobox"
        record["tab_order"] = [2]
        record["layout_order"] = [2, 1]
        record["locator"]["role"] = "combobox"
        record["identity_candidates"] = [{"field": "AutomationId", "value": "choice",
                                          "matches_in_window_snapshot": 1}]
        record["properties"].update(
            options=property_value(["A", "B"], "supported"),
            selection=property_value(["B"], "supported"),
            caption=property_value("Related choice", "supported"),
            control_variant=property_value("comboboxlist", "supported"),
            foreground=property_value("#ffffff", "supported", "Fixture"),
            background=property_value("#ffa347", "supported", "Fixture"))
        describe_colors(record["properties"])
        self.assertEqual(display_role(record), "comboboxlist")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = objects_file("core", [record], core=True)
            Preview(root, files).write()
            path = root / next(iter(files))
            document = runpy.run_path(str(path))["OBJECTS"]
            self.assertEqual(document["profile"], "core")
            self.assertEqual(len(document["selected_fields"]), len(CORE_FIELDS))
            self.assertIn(["properties", "display_text"], document["selected_fields"])
            self.assertIn(["properties", "window_width"], document["selected_fields"])
            self.assertNotIn(["properties", "root_directory"], document["selected_fields"])
            self.assertIn(["properties", "border_family"], document["selected_fields"])
            raw, = document["components"]
            self.assertEqual(raw["properties"]["background_family"]["value"], "Orange")
            reduced, = load_objects(path).records
            self.assertEqual(key(reduced), key(record))
            self.assertEqual(reduced["identity_candidates"], record["identity_candidates"])
            self.assertEqual(reduced["tab_order"], [2])
            self.assertNotIn("layout_order", reduced)
            self.assertEqual(reduced["observation"], {"address": record["observation"]["address"]})
            self.assertEqual(reduced["properties"]["selection"]["value"], ["B"])
            self.assertEqual(reduced["properties"]["caption"], record["properties"]["caption"])
            self.assertEqual(reduced["properties"]["foreground"], record["properties"]["foreground"])
            self.assertEqual(reduced["properties"]["background"], record["properties"]["background"])
            self.assertEqual(reduced["properties"]["border"]["status"], "unknown")
            self.assertNotIn("border_family", reduced["properties"])
            self.assertNotIn("options", reduced["properties"])
            self.assertEqual(reduced["properties"]["control_variant"]["value"], "comboboxlist")
            self.assertEqual(reduced["role"], "combobox")

            neighbor = dict(record, alias="a_neighbor_below", label="A", layout_order=[2, 2])
            files = objects_file("ordered", [neighbor, record], core=True)
            Preview(root, files).write()
            ordered_path = root / next(iter(files))
            ordered = load_objects(ordered_path).records
            self.assertEqual([row["alias"] for row in ordered], ["choice", "a_neighbor_below"])
            self.assertEqual(files, objects_file("ordered", ordered, core=True))

    def test_selective_objects_keep_property_cells_and_exclude_unselected_data(self):
        first, second = sample(), sample()
        first["alias"] = "original_name"
        first["properties"]["selected"] = property_value(False, "supported", "Example")
        first["observation"]["caption"] = {"provider_properties": {"UIA.Foo": {"status": "unsupported"}}}
        second["alias"] = "other_name"
        del second["properties"]["selected"]
        second["observation"].pop("caption", None)
        selected = {("label",), ("properties", "selected"),
                    ("observation", "caption", "provider_properties", "UIA.Foo")}
        inventory = field_inventory([first, second])
        self.assertEqual(inventory[("label",)], 2)
        self.assertEqual(inventory[("properties", "selected")], 1)
        self.assertEqual(inventory[("observation", "caption", "provider_properties", "UIA.Foo")], 1)
        self.assertNotIn(("properties", "selected", "status"), inventory)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = objects_file("test", [first, second], selected)
            Preview(root, files).write()
            path = root / next(iter(files))
            self.assertIn("original_name = {", path.read_text(encoding="utf-8"))
            module = runpy.run_path(str(path))
            document = module["OBJECTS"]
            self.assertEqual(document["format"], "object-studio-field-selection")
            self.assertEqual(document["selected_fields"], [list(path) for path in sorted(selected)])
            self.assertEqual(document["components"], [{
                "label": "",
                "properties": {"selected": {"status": "supported", "source": "Example", "value": False}},
                "observation": {"caption": {"provider_properties": {"UIA.Foo": {"status": "unsupported"}}}},
            }, {"label": ""}])
            self.assertIs(document["components"][0], module["original_name"])
            self.assertIs(document["components"][1], module["other_name"])
            with self.assertRaisesRegex(ValueError, "selected fields"):
                load_objects(path)
            with self.assertRaisesRegex(ValueError, "at least one"):
                objects_file("test", [first], {("missing",)})

    def test_color_families_preserve_raw_observation(self):
        cases = {"#16734e": "Green", "#a52336": "Red", "#ffa347": "Orange",
                 "#f3d24a": "Yellow", "#808080": "Gray", "#0c0b0a": "Black", "#fafafa": "White",
                 "#2862b5": "Blue", "#8539a5": "Purple", "#996633": "Brown"}
        for value, family in cases.items():
            with self.subTest(value=value):
                self.assertEqual(color_family(value), family)
        self.assertIsNone(color_family("#80ff0000"))
        widget = sample()
        widget["properties"]["background"] = property_value("#ffa347", "supported", "Fixture")
        legacy = {"format": "object-studio-fixtures", "schema": 1, "components": [widget]}
        props = Catalog.from_document(legacy).records[0]["properties"]
        self.assertEqual(props["background"], property_value("#ffa347", "supported", "Fixture"))
        self.assertEqual(props["background_family"]["value"], "Orange")

    def test_one_data_module_preserves_dynamic_fields_and_blank_source_label(self):
        record = sample()
        record["display_label"] = "Özel alan"
        record["ambiguous"] = True
        files = objects_file("playground", [record])
        relative = Path("playground_objects_lib.sikuli/playground_objects_lib.py")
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

    def test_indented_blocks_preserve_nested_data_and_unicode_line_breaks(self):
        first = sample()
        first["alias"] = "first"
        first["description"] = ('İşlem\r\nİkinci\tSatır\x85Üçüncü\u2028Dördüncü\u2029Son "\\🎛 ' * 20)
        first["observation"]["provider_properties"]["long key " * 24] = property_value("Value", "supported")
        first["properties"]["cells"] = property_value(
            [{"row": i, "column": 0, "label": "Satır {} 🎛".format(i)} for i in range(40)], "supported")
        second = sample()
        second["alias"] = "second"
        second["properties"]["options"] = property_value(["A", "Örnek\r\nSeçenek"], "supported")
        files = objects_file("playground", [second, first])
        relative, content = next(iter(files.items()))
        self.assertEqual(files, objects_file("playground", [first, second]))
        source = content.decode("utf-8")
        self.assertIn('first = {\n    u"alias": u"first",\n    u"label": u"",', source)
        self.assertIn('\n}\n\nsecond = {\n    u"alias": u"second",', source)
        self.assertIn('u"label": u"Satır 39 🎛"', source)
        self.assertIn("\\u2028", source)
        self.assertLessEqual(max(map(len, source.splitlines())), LINE_WIDTH)

        document = {"format": "object-studio-fixtures", "schema": 1, "components": [first, second]}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Preview(root, files).write()
            self.assertEqual(load_objects(root / relative).records, [first, second])
            old_python = root / "legacy.py"
            legacy = (
                '# -*- coding: utf-8 -*-\n'
                'OBJECTS = {{\n'
                '    u"format": u"object-studio-fixtures",\n'
                '    u"schema": 1,\n'
                '    u"components": [\n'
                '        {},\n'
                '        {},\n'
                '    ],\n'
                '}}\n'
            ).format(python_literal(first), python_literal(second))
            old_python.write_text(legacy, encoding="utf-8")
            self.assertEqual(load_objects(old_python).records, [first, second])
            old_json = root / "components.json"
            old_json.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(load_objects(old_json).records, [first, second])

    def test_named_export_resolves_only_unique_literal_assignments(self):
        first, second = sample(), sample()
        first["alias"], second["alias"] = "duplicate", "duplicate"
        relative, content = next(iter(objects_file("test", [first, second]).items()))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / relative.name
            source = content.decode("utf-8")
            self.assertIn('component_001 = {\n    u"alias": u"duplicate"', source)
            self.assertIn('component_002 = {\n    u"alias": u"duplicate"', source)
            path.write_text(source, encoding="utf-8")
            self.assertEqual(load_objects(path).records, [first, second])
            path.write_text(source + "\ncomponent_001 = {}\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_objects(path)
            path.write_text(source.replace('component_002 = {', 'component_002 = dict(**{', 1)
                            .replace('\n\nOBJECTS', ')\n\nOBJECTS', 1), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_objects(path)

    def test_large_export_preserves_literal_data_in_bounded_fragments(self):
        record = sample()
        record["alias"] = "large"
        record["description"] = ("İğne ''' \" \\ \r\n\u2028 🎛 " * 40)
        record["properties"]["options"] = property_value(
            ["Örnek {} · {}".format(i, "\\" * 25) for i in range(1900)], "supported")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = objects_file("large", [record])
            Preview(root, files).write()
            path = root / next(iter(files))
            self.assertEqual(load_objects(path).records, [record])
            source = path.read_text(encoding="utf-8")
            self.assertIn("large = {}((".format(LARGE_LITERAL), source)
            self.assertLessEqual(max(map(len, source.splitlines())), LINE_WIDTH)
            self.assertEqual(runpy.run_path(str(path))["OBJECTS"]["components"], [record])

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

    def test_visible_caption_above_blank_field_preserves_native_name(self):
        def node(role, label, rect, visible=True):
            return dict(parent=0, depth=1, role=role, label=label, rect=rect,
                        props={"visible": property_value(visible, "supported")})

        def field(*captions):
            raw = [dict(node("Window", "Settings Window", [0, 0, 500, 300]), parent=-1, depth=0),
                   node("Edit", "", [100, 30, 180, 20])] + list(captions)
            rows, _ = normalize(raw, "qt", "Settings Window", "synthetic unit test")
            return next(row for row, _, _ in rows if row["role"] == "textbox")

        above = node("Text", "Reference", [100, 5, 70, 20])
        row = field(above)
        self.assertEqual(row["locator"]["accessible_name"], "")
        self.assertTrue(row["alias"].endswith("reference_textbox"))
        self.assertEqual(row["properties"]["caption_method"]["value"], "adjacent_same_container")
        self.assertNotIn("caption", field(above, node("Text", "Other", [20, 30, 70, 20]))["properties"])
        self.assertNotIn("caption", field(node("Text", "Hidden", [100, 5, 70, 20], False))["properties"])

    def test_provider_links_outrank_geometry_and_conflicting_links_do_not_name_fields(self):
        def node(role, label, x, **links):
            return dict(parent=0, depth=1, role=role, label=label, rect=[x, 10, 70, 20],
                        props={"visible": property_value(True, "supported")}, **links)

        def field(*captions):
            raw = [dict(node("Window", "Settings Window", 0), parent=-1, depth=0),
                   node("Edit", "Field", 100, native_signature=[1]),
                   node("Text", "Field", 20)] + list(captions)
            rows, _ = normalize(raw, "qt", "Settings Window", "synthetic unit test")
            return next(row for row, _, _ in rows if row["role"] == "textbox")

        linked = node("Text", "Reference", 220, relation_targets=[[1]])
        self.assertEqual(field(linked)["properties"]["caption"]["value"], "Reference")
        other = node("Text", "Other", 300, relation_targets=[[1]])
        for captions in ((linked, other), (other, linked)):
            self.assertNotIn("caption", field(*captions)["properties"])

    def test_linux_nested_tab_pages_keep_captions_and_help_in_their_scope(self):
        def node(parent, role, label, hint=""):
            return dict(parent=parent, role=role, label=label, depth=1, rect=None,
                        props={"visible": property_value(True, "supported")},
                        native_properties={"description": property_value(hint, "supported")})

        raw = [node(-1, "frame", "Settings Window"), node(0, "panel", "Advanced"),
               node(1, "layered pane", "Advanced sections"), node(2, "page tab list", ""),
               node(3, "page tab", "Profiles"), node(3, "page tab", "Defaults"),
               node(2, "layered pane", "Profiles"),
               node(6, "label", "Mode", "os-tooltip:Profile caption"),
               node(6, "edit", "Mode", "os-tooltip:Enter 1–9 digits."),
               node(2, "layered pane", "Defaults"),
               node(9, "label", "Mode"), node(9, "edit", "Mode")]
        normalized, coverage = normalize(raw, "qt", "Settings Window", "Linux AT-SPI")
        fields = [row for row, _, _ in normalized if row["role"] == "textbox"]
        self.assertEqual(len(fields), 2)
        self.assertEqual({row["alias"] for row in fields}, {
            "qt_settings_window_advanced_profiles_mode_textbox", "qt_settings_window_advanced_defaults_mode_textbox"})
        self.assertFalse(any(row["role"] == "label" for row, _, _ in normalized))
        profile = next(row for row in fields if row["tab"].endswith("Profiles"))
        self.assertEqual(profile["properties"]["caption_tooltip"]["value"], "Profile caption")
        self.assertEqual(profile["properties"]["tooltip"]["value"], "Enter 1–9 digits.")
        self.assertEqual(coverage, {"", "Advanced", "Advanced › Profiles", "Advanced › Defaults"})
        self.assertFalse(review_records(fields))
        raw[3]["role"] = "unknown"
        raw[6] = node(2, "client", "Profiles", "os-tab-scope:Advanced › Profiles")
        raw[9] = node(2, "client", "Defaults", "os-tab-scope:Advanced › Defaults")
        marked, _ = normalize(raw, "qt", "Settings Window", "Linux AT-SPI")
        self.assertEqual({row["tab"] for row, _, _ in marked if row["role"] == "textbox"},
                         {"Advanced › Profiles", "Advanced › Defaults"})

    def test_combobox_option_names_keep_source_labels_and_resolve_short_collisions(self):
        row = observed(dict(window="Settings Window", tab="Lists", label="Inventory Option", role="combobox"),
                       "qt", "test")
        label = "Örnek 04 · Long multi word inventory option"
        other = "Örnek 05 · Long multi word inventory option"
        collides = "Örnek 05 · Long multi word inventory alternative"
        row["properties"]["options"] = property_value([label, other, collides, "Repeated", "Repeated"], "supported")
        names = option_names(row)
        self.assertEqual(names[label], "qt_settings_window_lists_combobox_inventory_option_item_ornek_04_long_multi_word")
        self.assertNotEqual(names[other], names[collides])
        self.assertNotIn("Repeated", names)
        files = objects_file("combo", [row])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Preview(root, files).write()
            props = load_objects(root / next(iter(files))).records[0]["properties"]
        self.assertEqual(props["option_aliases"]["value"], names)
        self.assertIn(label, props["options"]["value"])

    def test_type_specific_names_update_legacy_defaults_and_keep_manual_names(self):
        row = observed(dict(window="Settings Window", tab="Lists", label="Inventory Option", role="combobox",
                            properties={"control_variant": property_value("comboboxlist", "supported")}), "qt", "test")
        self.assertEqual(row["alias"], "qt_settings_window_lists_comboboxlist_inventory_option")
        for previous in ("qt_settings_window_lists_combobox_inventory_option", "chosen_name"):
            catalog, _ = Catalog([dict(row, alias=previous)]).merge([row], "qt", "Settings Window")
            self.assertEqual(catalog.records[0]["alias"], row["alias"] if previous != "chosen_name" else previous)
            self.assertEqual(key(catalog.records[0]), key(row))

    def test_tab_alias_uses_parent_path_and_updates_with_scope_rename(self):
        tab = observed(dict(window="Settings Window", tab="Advanced › Profiles", label="Profiles", role="tabitem"),
                       "qt", "test")
        self.assertEqual(tab["alias"], "qt_settings_window_advanced_tab_profiles")
        scope = Catalog([tab])
        scope.rename_scope("qt", "Settings Window", "Advanced › Profiles", "Presets")
        self.assertEqual(scope.records[0]["alias"], "qt_settings_window_advanced_tab_presets")
        self.assertEqual(key(scope.records[0]), key(tab))

    def test_window_prefix_and_type_first_aliases(self):
        cases = (("window", "", "Settings Window · Qt", "qt_settings_window", "settings_window_qt"),
                 ("slider", "Appearance", "Preview scale", "qt_settings_window_appearance_slider_preview_scale",
                  "qt_settings_window_appearance_preview_scale_slider"),
                 ("date", "Appearance", "Delivery Date", "qt_settings_window_appearance_date_delivery_date",
                  "qt_settings_window_appearance_delivery_date_date"),
                 ("tree", "Advanced › Defaults", "Deployment Tree", "qt_settings_window_advanced_defaults_tree_deployment_tree",
                  "qt_settings_window_advanced_defaults_deployment_tree_tree"),
                 ("canvas", "Graphics", "Geometry canvas", "qt_settings_window_graphics_canvas_geometry_canvas",
                  "qt_settings_window_graphics_geometry_canvas_canvas"))
        for role, tab, label, expected, old in cases:
            item = observed(dict(window="Settings Window", tab=tab, role=role, label=label), "qt", "test")
            self.assertEqual(item["alias"], expected)
            catalog, _ = Catalog([dict(item, alias=old)]).merge([item], "qt", "Settings Window")
            self.assertEqual(catalog.records[0]["alias"], expected)
        group = observed(dict(window="Settings Window", tab="Advanced", role="group", label="Panel A",
                              panel="Panel A"), "qt", "test")
        self.assertEqual(group["alias"], "qt_settings_window_advanced_group_panel_a")

    def test_expected_value_uses_observed_type(self):
        item = sample()
        item["properties"]["value"] = property_value(12, "supported")
        item["properties"]["selected"] = property_value(True, "supported")
        item["properties"]["selection"] = property_value(["One"], "supported")
        self.assertEqual(prepare_expected(item, "value", "12.5"), 12.5)
        self.assertIs(prepare_expected(item, "selected", "Hayır"), False)
        self.assertEqual(prepare_expected(item, "selection", "Two"), ["Two"])
        with self.assertRaises(ValueError):
            prepare_expected(item, "value", "unavailable")

    def test_numeric_slider_accepts_a_localized_fraction(self):
        item = dict(sample(), role="slider")
        item["properties"]["value"] = property_value(85.1782363977486, "supported")
        self.assertEqual(prepare_expected(item, "value", "85,1782363977486"), 85.1782363977486)
        self.assertEqual(prepare_expected(item, "value", "-5e-9"), -5e-9)
        with self.assertRaises(ValueError):
            prepare_expected(item, "value", "2.0e9999")

    def test_nested_tab_check_needs_explicit_visibility_or_a_closed_parent(self):
        def tab(path, selected, visible=True):
            props = {"selected": property_value(selected, "supported", "test"),
                     "visible": property_value(visible, "supported", "test")}
            return observed(dict(window="Settings Window", tab=path, role="tabitem",
                                 label=path.split(" › ")[-1], properties=props), "qt", "test")

        record = tab("Advanced › Defaults", True)
        hidden = tab(record["tab"], True, visible=False)

        def check(*rows):
            return snapshot_observation(([(row, None, 0) for row in rows],), record, "selected", False)

        self.assertIs(check(record)["value"], True)
        self.assertEqual(check(hidden)["status"], "unknown")
        self.assertIs(check(hidden, tab("Advanced", False))["value"], False)
        self.assertIs(check(tab("Advanced", False))["value"], False)
        self.assertEqual(check(tab("Advanced", True)), {})
        self.assertEqual(check(), {})
        with self.assertRaises(RuntimeError):
            check(record, record)

    def test_semantic_identifier_can_name_generic_field_without_using_an_observed_value(self):
        field = observed(dict(window="Settings Window", tab="General", label="Field", role="textbox",
                              properties={"value": property_value("Temporary text", "supported")},
                              observation={"provider_properties": {
                                  "accessible_id": property_value("DraftQuantity", "supported")}}), "qt", "test")
        identity_candidates([field])
        self.assertEqual(field["alias"], "qt_settings_window_general_draftquantity_textbox")
        self.assertEqual(field["locator"]["accessible_name"], "Field")


if __name__ == "__main__":
    unittest.main()
