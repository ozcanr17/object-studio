"""Launcher isolation and failure handling without a JVM or desktop."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from object_studio import capture


class PreloaderLaunchTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.jar = self.root / "javafx/playground.jar"
        self.companion = self.jar.with_name("inventory-preloader.jar")
        for file in (self.jar, self.companion, self.root / "javafx/lib/javafx.controls.jar",
                     self.root / "javafx/lib/libglass.so", self.root / "javafx/bin/glass.dll"):
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
        for context in (patch.object(capture, "ROOT", self.root),
                        patch.object(capture, "fixture_java", return_value=Path("java")),
                        patch.dict(os.environ, {"OBJECT_STUDIO_RUNTIME_DIR": str(self.root),
                                               "OBJECT_STUDIO_JAVAFX_PRELOADER": "1",
                                               "OBJECT_STUDIO_FIXTURE_DATA": "old",
                                               "OBJECT_STUDIO_FIXTURE_ACTION": "old"}, clear=True)):
            context.start()
            self.addCleanup(context.stop)

    def launch(self, native_only=False):
        with patch.object(capture.subprocess, "Popen") as popen:
            session = capture.FixtureSession("javafx", native_only=native_only)
            self.addCleanup(session.close)
            args, kwargs = popen.call_args
            return session, args[0], kwargs["env"]

    def test_preloader_only(self):
        session, command, env = self.launch()
        self.assertTrue(session.preloader)
        self.assertIn("-Djavafx.preloader=InventoryPreloader", command)
        self.assertEqual(command[-1], "FxPlayground")
        self.assertEqual(command[-2].split(os.pathsep), [str(self.jar), str(self.companion)])
        self.assertNotIn("OBJECT_STUDIO_FIXTURE_DATA", env)
        self.assertNotIn("OBJECT_STUDIO_FIXTURE_ACTION", env)
        self.assertEqual(Path(env["OBJECT_STUDIO_INVENTORY_SESSION"]), session.inspector_path.parent)
        self.assertEqual(session.inspector_path.name, "preloader.json")

    def test_missing_companion_does_not_fall_back(self):
        self.companion.unlink()
        with self.assertRaisesRegex(RuntimeError, "preloader JAR"):
            self.launch()

    def test_native_audit_stays_native(self):
        session, command, env = self.launch(native_only=True)
        self.assertFalse(session.preloader)
        self.assertNotIn("-Djavafx.preloader=InventoryPreloader", command)
        self.assertIsNone(session.inspector_path)
        self.assertNotIn("OBJECT_STUDIO_INVENTORY_SESSION", env)

    def test_default_lab_unchanged(self):
        del os.environ["OBJECT_STUDIO_JAVAFX_PRELOADER"]
        session, command, env = self.launch()
        self.assertFalse(session.preloader)
        self.assertEqual(session.inspector_path.name, "model.json")
        self.assertEqual(env["OBJECT_STUDIO_FIXTURE_ACTION"], str(session.action_path))
        self.assertEqual(command[-2], str(self.jar))
