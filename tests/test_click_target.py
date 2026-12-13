"""Native target resolution must never select by title or registration order."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from object_studio import fixture_registry as registry
from object_studio.platforms import x11_windows


class ClickTargetTests(unittest.TestCase):
    def test_atspi_toggle_disambiguation(self):
        from object_studio.platforms.atspi import activation
        def candidates(role, *names):
            service = SimpleNamespace(nActions=len(names), getName=names.__getitem__)
            return activation(service, role)
        self.assertEqual(candidates("check box", "Press", "Toggle", "SetFocus"), [1])
        self.assertEqual(candidates("toggle button", "toggle", "Press"), [0])
        self.assertEqual(candidates("check box", "Click"), [0])
        self.assertEqual(candidates("check box", "Toggle", "toggle"), [0, 1])
        self.assertEqual(candidates("push button", "Toggle", "Press"), [0, 1])

    def test_protocol(self):
        local = dict(root=str(registry.capture.ROOT))
        self.assertTrue(registry.compatible_launcher(local))
        self.assertFalse(registry.compatible_launcher(dict(local, protocol="future")))
        copy = dict(root="/other/object-studio")
        self.assertFalse(registry.compatible_launcher(copy))
        with patch.object(registry.sys, "platform", "linux"):
            self.assertTrue(registry.compatible_launcher(dict(copy, protocol=registry.PROTOCOL)))

    def resolve(self, targets, pid, title):
        with patch.object(registry.sys, "platform", "linux"), patch.object(
                registry, "registered_targets", return_value=targets), patch.object(
                x11_windows, "window_at", return_value=x11_windows.Window(5, pid, title)):
            return registry.clicked_target((10, 20))

    def test_matching_titles_and_secondary_window(self):
        targets = [SimpleNamespace(pid=i, titles=["Main", "Secondary"]) for i in (11, 12)]
        self.assertEqual(self.resolve(targets, 12, "Secondary"), (targets[1], "Secondary"))
        self.assertIsNone(self.resolve(targets, 13, "Main"))
        self.assertIsNone(self.resolve(targets, 11, "Other"))
        with self.assertRaisesRegex(RuntimeError, "Multiple sessions"):
            self.resolve(targets + targets, 11, "Main")

    def test_different_account_rejected_before_command_lookup(self):
        with patch.object(registry.sys, "platform", "linux"), patch.object(
                registry.os, "geteuid", return_value=0, create=True), patch.object(
                registry.Path, "stat", return_value=SimpleNamespace(st_uid=1000)), patch.object(
                registry.IndependentLab, "matches") as matches:
            with self.assertRaisesRegex(RuntimeError, "Different account"):
                registry.IndependentLab("qt", 101)
            matches.assert_not_called()

    def test_direct_match_checks_the_jar_as_well_as_the_main_class(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            build = root / "playground/java/build"
            build.mkdir(parents=True)
            jar = build / "playground.jar"
            jar.touch()
            fx = build / "fx-playground.jar"
            fx.touch()
            exe = Path("java")
            lab = registry.IndependentLab.__new__(registry.IndependentLab)
            with patch.object(registry.capture, "ROOT", root):
                lab.kind = "awt"
                self.assertTrue(lab.matches_launch(exe, ["java", "-cp", str(jar), "AwtPlayground"]))
                self.assertFalse(lab.matches_launch(exe, ["java", "-cp", str(jar), "Playground"]))
                self.assertFalse(lab.matches_launch(exe, ["java", "-cp", str(root / "playground.jar"), "AwtPlayground"]))
                lab.kind = "swing"
                self.assertTrue(lab.matches_launch(exe, ["java", "-cp", str(jar), "Playground"]))
                lab.kind = "javafx"
                self.assertTrue(lab.matches_launch(exe, ["java", "-cp", str(fx), "FxPlayground"]))
                self.assertFalse(lab.java_bridge)
                self.assertTrue(lab.matches_launch(exe, ["java", "-cp", str(fx), "AccessibleFxLab"]))
                self.assertTrue(lab.java_bridge)

    def test_direct_qt_does_not_infer_windows_working_directory(self):
        lab = registry.IndependentLab.__new__(registry.IndependentLab)
        lab.kind = "qt"
        script = "playground/qt/playground.py"
        self.assertFalse(lab.matches_launch(Path("python.exe"), ["python.exe", script]))
        self.assertTrue(lab.matches_launch(Path("python.exe"), ["python.exe", str(registry.capture.ROOT / script)]))
        self.assertFalse(lab.matches_launch(Path("python.exe"), ["python.exe", str(registry.capture.ROOT / "other.py")]))

    def test_direct_actions_follow_interfaces_and_visibility(self):
        from object_studio.platforms import atspi
        props = {"enabled": {"value": True}, "visible": {"value": True}, "read_only": {"value": False}}
        native = {"interfaces": {"value": ["Text"]}}
        row = dict(role="textbox", source=atspi.SOURCE, availability="observed", properties=props,
                   observation={"provider_properties": native})
        self.assertEqual(atspi.lab_actions(row, ("read", "text")), ("read",))
        native["interfaces"]["value"].append("EditableText")
        self.assertEqual(atspi.lab_actions(row, ("read",)), ("read", "text", "clear"))
        props["read_only"]["value"] = True
        self.assertEqual(atspi.lab_actions(row, ("read",)), ("read",))
        row["availability"] = "hidden"
        self.assertEqual(atspi.lab_actions(row, ("read",)), ())

    def test_action_interface_alone_does_not_advertise_click(self):
        from object_studio.platforms import atspi
        props = {"enabled": {"value": True}, "visible": {"value": True},
                 "selected": {"status": "supported", "value": False}}
        native = {"interfaces": {"value": ["Action"]}}
        row = dict(role="checkbox", source=atspi.SOURCE, availability="observed", properties=props,
                   observation={"provider_properties": native})
        self.assertEqual(atspi.lab_actions(row, ("read",)), ("read",))
        native["activation"] = {"value": True}
        self.assertEqual(atspi.lab_actions(row, ("read",)), ("read", "click", "check", "uncheck"))

    def test_duplicate_selection_children_do_not_advertise_selection(self):
        from object_studio.platforms import atspi
        props = {"enabled": {"value": True}, "visible": {"value": True}, "options": {"value": ["A"]}}
        native = {"interfaces": {"value": ["Selection"]}, "direct_options": {"value": ["A", "A"]}}
        row = dict(role="list", source=atspi.SOURCE, availability="observed", properties=props,
                   observation={"provider_properties": native})
        self.assertEqual(atspi.lab_actions(row, ("read",)), ("read",))
        native["direct_options"]["value"] = ["A", "B"]
        self.assertEqual(atspi.lab_actions(row, ("read",)), ("read", "select"))
