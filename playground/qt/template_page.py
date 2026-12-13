"""Optional widget gallery for the SikuliX template checks."""
from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W


class Swatch(W.QWidget):
    def paintEvent(self, event):
        G.QPainter(self).fillRect(self.rect(), G.QColor("#468bd7"))


class TemplatePage(W.QWidget):
    def __init__(self):
        super().__init__()
        self.setAccessibleName("Coverage")
        self.setAccessibleDescription("os-tab-scope:Coverage")
        layout = W.QGridLayout(self)
        self.menu = W.QMenuBar()
        self.menu.setNativeMenuBar(False)
        self.file_menu = self.menu.addMenu("File")
        self.file_menu.addAction("Close")
        self.help_action = self.menu.addAction("Help")
        layout.addWidget(self.menu, 0, 0, 1, 3)
        self.notes = W.QPlainTextEdit("One\nTwo")
        self.document = W.QTextBrowser()
        self.document.setHtml("<h3>Inventory</h3>Reference document")
        self.split = W.QToolButton()
        self.split.setText("Options")
        self.split.setPopupMode(W.QToolButton.MenuButtonPopup)
        popup = W.QMenu(self.split)
        popup.addAction("Preview")
        self.split.setMenu(popup)
        self.icon = W.QLabel()
        self.icon.setPixmap(self.style().standardIcon(W.QStyle.SP_DirIcon).pixmap(32, 32))
        self.icon.setFixedSize(32, 32)
        self.link = W.QLabel('<a href="#index">Index</a>')
        self.hyperlink = W.QLabel('<a href="#contents">Contents</a>')
        self.swatch = Swatch()
        self.swatch.setFixedSize(44, 28)
        self.progress = W.QProgressBar()
        self.progress.setValue(65)
        self.units = W.QComboBox()
        self.units.setAccessibleName("Temperature Unit")
        self.units.addItems(["°C", "°F"])
        self.temperature = W.QLabel("20")
        self.units.currentIndexChanged.connect(lambda i: self.temperature.setText("68" if i else "20"))
        self.table = W.QTableWidget(1, 1)
        self.table.setHorizontalHeaderLabels(["Item"])
        self.table.setItem(0, 0, W.QTableWidgetItem("Notebook"))
        self.items = W.QListWidget()
        self.items.addItem("Paper")
        self.tree = W.QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.addTopLevelItem(W.QTreeWidgetItem(["Office"]))
        for i, widget in enumerate((self.notes, self.document, self.table, self.items, self.tree,
                                   self.progress, self.icon, self.link, self.hyperlink,
                                   self.swatch, self.split, self.temperature, self.units)):
            layout.addWidget(widget, 1 + i // 3, i % 3)

    def snapshot(self):
        rows = []

        def add(role, widget, rect=None, label=None, **fields):
            rect = widget.rect() if rect is None else rect.intersected(widget.rect())
            if not widget.isVisible() or rect.isEmpty():
                return
            point = widget.mapToGlobal(rect.topLeft())
            fields.update(visible=True, enabled=widget.isEnabled())
            rows.append(dict(role=role, label=label or "Sample " + role, fields=fields,
                             bounds=[point.x(), point.y(), rect.width(), rect.height()]))

        add("menu", self.menu, self.menu.actionGeometry(self.file_menu.menuAction()))
        add("menuitem", self.menu, self.menu.actionGeometry(self.help_action))
        add("textarea", self.notes, label="Notes", value=self.notes.toPlainText())
        add("progressbar", self.progress, label="Import progress", value=self.progress.value())
        add("combobox", self.units, label="Temperature Unit", unit_for="Temperature",
            options=[self.units.itemText(i) for i in range(self.units.count())],
            selection=[self.units.currentText()])
        for role, widget in (("image", self.icon), ("link", self.link), ("hyperlink", self.hyperlink),
                             ("document", self.document), ("custom", self.swatch), ("split_button", self.split)):
            add(role, widget)
        add("header", self.table.horizontalHeader())
        add("cell", self.table.viewport(), self.table.visualItemRect(self.table.item(0, 0)))
        add("listitem", self.items.viewport(), self.items.visualItemRect(self.items.item(0)))
        add("treeitem", self.tree.viewport(), self.tree.visualItemRect(self.tree.topLevelItem(0)))
        return rows
