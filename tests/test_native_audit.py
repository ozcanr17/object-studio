"""Lab-only checks must not count private model values as accessibility evidence."""
import os
import unittest
from unittest.mock import patch

from object_studio import capture
from tests.linux_atspi import atspi, native_summary


class NativeAuditTests(unittest.TestCase):
    def test_window_only_and_empty_are_distinct(self):
        self.assertEqual(native_summary([])["status"], "empty")
        self.assertEqual(native_summary([{"role": "window"}])["status"], "window_only")

    def test_unique_native_values_required(self):
        name = {"role": "textbox", "label": "Name", "properties": {
            "value": {"source": atspi.SOURCE, "status": "supported", "value": "Sample"}}}
        enabled = {"role": "checkbox", "label": "Enabled", "properties": {
            "selected": {"source": atspi.SOURCE, "status": "supported", "value": True}}}
        self.assertEqual(native_summary([name, enabled])["status"], "observed")
        self.assertEqual(native_summary([name, name, enabled])["status"], "partial")
        enabled["properties"]["selected"]["value"] = 1
        self.assertEqual(native_summary([name, enabled])["status"], "partial")
        name["properties"]["value"]["source"] = capture.MODEL_SOURCE
        self.assertFalse(native_summary([name])["checks"]["Name"])

    def test_no_inherited_private_channels(self):
        channels = {"OBJECT_STUDIO_FIXTURE_DATA": "unused", "OBJECT_STUDIO_FIXTURE_ACTION": "unused"}
        with patch.dict(os.environ, channels), patch.object(capture.subprocess, "Popen") as launch:
            session = capture.FixtureSession("qt", native_only=True)
            self.assertFalse(set(channels).intersection(launch.call_args[1]["env"]))
            self.assertIsNone(session.inspector_path)
            self.assertIsNone(session.action_path)
