"""Searchable checkbox list for fields observed in the current export scope."""

from PyQt5 import QtCore as C, QtWidgets as W

from .i18n import translate as tr_text
from .ui_text import export_field_text, search_text


GROUP_ORDER = {"properties": 1, "locator": 2, "scope_names": 3, "observation": 4}


def field_order(path):
    group = 0 if len(path) == 1 else GROUP_ORDER.get(path[0], 5)
    return group, "provider_properties" in path, path


class FieldPicker(W.QWidget):
    selection_changed = C.pyqtSignal(bool)

    def __init__(self, inventory, selected, record_count):
        super().__init__()
        layout = W.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.query = W.QLineEdit(placeholderText=tr_text("Alanları, anahtarları veya açıklamaları ara"))
        self.query.setAccessibleName(self.query.placeholderText())
        self.query.setClearButtonEnabled(True)
        layout.addWidget(self.query)

        self.tree = W.QTreeWidget(objectName="exportFieldList")
        self.tree.setAccessibleName(tr_text("Dışa aktarılacak alanlar"))
        self.tree.setHeaderLabels([tr_text("Alan"), tr_text("Anahtar yolu"), tr_text("Kayıt")])
        self.tree.setRootIsDecorated(False)
        self.tree.setUniformRowHeights(True)
        self.tree.setMinimumHeight(110)
        self.tree.header().setSectionResizeMode(1, W.QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(2, W.QHeaderView.ResizeToContents)
        self.tree.header().setStretchLastSection(False)
        self.tree.setColumnWidth(0, 215)
        layout.addWidget(self.tree, 1)

        actions = W.QHBoxLayout()
        self.check_visible = W.QPushButton(tr_text("Görünenleri İşaretle"))
        self.uncheck_visible = W.QPushButton(tr_text("Görünenleri Kaldır"))
        self.check_visible.setAutoDefault(False)
        self.uncheck_visible.setAutoDefault(False)
        self.check_visible.clicked.connect(lambda: self.set_visible_checked(C.Qt.Checked))
        self.uncheck_visible.clicked.connect(lambda: self.set_visible_checked(C.Qt.Unchecked))
        self.count = W.QLabel()
        self.count.setObjectName("muted")
        actions.addWidget(self.check_visible)
        actions.addWidget(self.uncheck_visible)
        actions.addStretch()
        actions.addWidget(self.count)
        layout.addLayout(actions)

        self.entries = []
        for path, count in sorted(inventory.items(), key=lambda entry: field_order(entry[0])):
            name, description = export_field_text(path)
            key_path = path[0] + "".join("[{!r}]".format(part) for part in path[1:])
            node = W.QTreeWidgetItem([name, key_path, "{}/{}".format(count, record_count)])
            node.setCheckState(0, C.Qt.Checked if selected is None or path in selected else C.Qt.Unchecked)
            node.setToolTip(0, description)
            node.setToolTip(1, key_path + "\n" + description)
            node.setToolTip(2, tr_text("Sayı, alanın kapsamda kaç bileşende bulunduğunu gösterir."))
            self.tree.addTopLevelItem(node)
            self.entries.append((path, node, search_text(" ".join((name, key_path, description)))))
        self.query.textChanged.connect(self.filter_fields)
        self.tree.itemChanged.connect(self.update_count)
        self.update_count()

    def selection(self):
        return {path for path, node, _ in self.entries if node.checkState(0) == C.Qt.Checked}

    def update_count(self):
        count = len(self.selection())
        self.count.setText(tr_text("{} / {} alan seçili").format(count, len(self.entries)))
        self.selection_changed.emit(bool(count))

    def filter_fields(self, text):
        query = search_text(text.strip())
        visible = False
        for _, node, search_key in self.entries:
            matches = query in search_key
            node.setHidden(not matches)
            visible = visible or matches
        self.check_visible.setEnabled(visible)
        self.uncheck_visible.setEnabled(visible)

    def set_visible_checked(self, state):
        blocked = self.tree.blockSignals(True)
        for _, node, _ in self.entries:
            if not node.isHidden():
                node.setCheckState(0, state)
        self.tree.blockSignals(blocked)
        self.update_count()
