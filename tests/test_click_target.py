"""Native target resolution must never select by title or registration order."""
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from object_studio import fixture_registry as registry
from object_studio.platforms import x11_windows


class ClickTargetTests(unittest.TestCase):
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
