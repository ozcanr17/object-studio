"""Focused X11 desktop check. Pass a directly launched checkout lab type and PID."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PyQt5 import QtCore as C, QtWidgets as W
from PyQt5.QtTest import QTest

from object_studio.fixture_registry import IndependentLab, registered_targets
from object_studio.ui import Studio
from tests.sample_smoke import click_name, check_unregistered_target


def main(kind, pid, directory):
    session = IndependentLab(kind, int(pid))
    assert not any(target.pid == session.pid for target in registered_targets())
    app = W.QApplication([])
    app.setStyle("Fusion")
    with TemporaryDirectory() as scratch:
        studio = Studio(C.QSettings(str(Path(scratch) / "prefs.ini"), C.QSettings.IniFormat))
        studio.show()
        QTest.qWait(150)
        try:
            check_unregistered_target(studio)
            click_name(studio, session, True)
            print("PASS", kind, "live", len(studio.live_seen), studio.source)
            studio.set_target(None)
            click_name(studio, session, False)
            assert studio.session.independent and studio.session.action_path is None
            assert {"read", "text", "clear"} <= set(studio.record_actions(studio.active_record))
            studio.resize(1280, 720)
            QTest.qWait(200)
            folder = Path(directory)
            folder.mkdir(parents=True, exist_ok=True)
            assert studio.grab().save(str(folder / ("independent-" + kind + ".png")))
            print("PASS", kind, "pick", studio.active_record["alias"])
            for language in ("en", "tr"):
                studio.switch_language(language)
                assert "open-javafx" not in studio.help_text.toPlainText()
                assert "open-qt" not in studio.help_text.toPlainText()
        finally:
            studio.close()
    session.check()


if __name__ == "__main__":
    main(*sys.argv[1:])
