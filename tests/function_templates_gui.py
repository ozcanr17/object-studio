"""Desktop smoke for editing, saving and generating a catalog function."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from unittest.mock import patch

from PyQt5 import QtCore as C, QtWidgets as W
from PyQt5.QtTest import QTest

from object_studio.catalog import Catalog, observed
from object_studio.drafts import TYPES
from object_studio.function_templates import object_draft_key
from object_studio.ui import Studio


def exercise(settings, directory):
    studio = Studio(settings)
    records = [observed(dict(label=name, role="textbox", window="Settings Window", tab="General"),
                        "qt", "synthetic") for name in ("Name field", "Description field")]
    studio.catalog = Catalog(records)
    studio.show()
    studio.pages.setCurrentWidget(studio.export_page)
    studio.export_page.setCurrentWidget(studio.templates_page)
    studio.template_list.setCurrentRow(2 + TYPES.index("textbox"))
    QTest.qWait(100)
    QTest.mouseClick(studio.template_edit_button, C.Qt.LeftButton)
    assert not studio.template_code.isReadOnly()
    studio.template_code.appendPlainText("\ndef copy_clean(session, target):\n    return session.copy(target).strip()")
    studio.template_list.setCurrentRow(2 + TYPES.index("tab"))
    studio.template_list.setCurrentRow(2 + TYPES.index("textbox"))
    assert "def copy_clean" in studio.template_code.toPlainText()
    if directory:
        assert studio.grab().save(str(directory / "editor.png"))
    QTest.mouseClick(studio.template_update_button, C.Qt.LeftButton)
    assert studio.template_code.isReadOnly()
    first, second = (record["alias"] for record in records)
    studio.template_target.setCurrentIndex(studio.template_target.findData(first))
    studio.bind_template()
    QTest.mouseClick(studio.template_object_button, C.Qt.LeftButton)
    assert not studio.template_code.isReadOnly()
    assert studio.template_code.toPlainText() == ""
    with patch.object(W.QInputDialog, "getItem", return_value=("get", True)):
        QTest.mouseClick(studio.template_inherit_button, C.Qt.LeftButton)
    assert "def get_textbox" in studio.template_code.toPlainText()
    studio.template_code.setPlainText("def first_only(session, target):\n    return 'only first'\n")
    if directory:
        assert studio.grab().save(str(directory / "object-editor.png"))
    QTest.mouseClick(studio.template_update_button, C.Qt.LeftButton)
    assert "def first_only_textbox" in studio.template_code.toPlainText()
    studio.template_target.setCurrentIndex(studio.template_target.findData(second))
    studio.bind_template()
    assert "def first_only" not in studio.template_code.toPlainText()
    studio.template_list.setCurrentRow(1)
    code = studio.template_code.toPlainText()
    for record in records:
        assert "def copy_clean_" + record["alias"] in code
    assert "def first_only_" + first in code
    assert "def first_only_" + second not in code
    if directory:
        assert studio.grab().save(str(directory / "catalog.png"))
    studio.close()
    restarted = Studio(C.QSettings(settings.fileName(), C.QSettings.IniFormat))
    assert "def copy_clean" in restarted.template_sources()["textbox"]
    assert "def first_only" in restarted.object_template_sources()[object_draft_key(records[0])]
    restarted.catalog = Catalog(records)
    restarted.show()
    restarted.pages.setCurrentWidget(restarted.export_page)
    restarted.export_page.setCurrentWidget(restarted.templates_page)
    restarted.template_target.setCurrentIndex(restarted.template_target.findData(first))
    restarted.bind_template()
    QTest.mouseClick(restarted.template_object_button, C.Qt.LeftButton)
    QTest.mouseClick(restarted.template_reset_button, C.Qt.LeftButton)
    QTest.mouseClick(restarted.template_update_button, C.Qt.LeftButton)
    assert not restarted.object_template_sources()
    assert "def copy_clean_textbox" in restarted.template_code.toPlainText()
    restarted.close()
    print("PASS draft editor, navigation, settings persistence and generated catalog")


if __name__ == "__main__":
    app = W.QApplication([])
    with TemporaryDirectory() as temp:
        dest = Path(sys.argv[1]) if len(sys.argv) > 1 else None
        if dest:
            dest.mkdir(parents=True, exist_ok=True)
        exercise(C.QSettings(str(Path(temp) / "test.ini"), C.QSettings.IniFormat), dest)
