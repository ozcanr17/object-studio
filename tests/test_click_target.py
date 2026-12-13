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
        self.assertIsNone(self.resolve(targets + targets, 11, "Main"))
