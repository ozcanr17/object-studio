import base64
import json
import os
from pathlib import Path
import re
import sys

from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W


TABS = ("General", "Appearance", "Lists", "Validation", "Advanced", "Graphics")
OPTIONS = ["Örnek {:02d} · Long multi word inventory option".format(i) for i in range(1, 65)]
FIXTURE_VERSION = "1.0.0"
NUMBER_MIN, NUMBER_MAX = 10, 100


def tag(widget, title):
    widget.setAccessibleName(title)
    if isinstance(widget, W.QComboBox):
        widget.setAccessibleDescription("os-control-name:" + title)
    return widget


def add_tooltip(widget, text):
    widget.setToolTip(text)
    widget.setAccessibleDescription("os-tooltip:" + widget.toolTip())


class Geometry(W.QWidget):
    changed = C.pyqtSignal()

    def __init__(self):
        super().__init__()
        tag(self, "Geometry canvas")
        self.setFixedSize(410, 185)
        self.alternate = False

    def paintEvent(self, event):
        painter = G.QPainter(self)
        painter.setRenderHint(G.QPainter.Antialiasing)
        painter.fillRect(self.rect(), G.QColor("#eef3fa"))
        painter.setPen(C.Qt.NoPen)
        painter.setBrush(G.QColor("#ee923e" if self.alternate else "#2c63cf"))
        painter.drawEllipse(46, 54, 70, 70)
        painter.setBrush(G.QColor("#219477"))
        painter.drawRoundedRect(166, 54, 70, 70, 4, 4)
        painter.setBrush(G.QColor("#b65872"))
        painter.drawPolygon(G.QPolygon([C.QPoint(322, 49), C.QPoint(282, 124), C.QPoint(362, 124)]))

    def mousePressEvent(self, event):
        self.alternate = not self.alternate
        self.update()
        self.changed.emit()

    def reset(self):
        self.alternate = False
        self.update()
        self.changed.emit()

    def showEvent(self, event):
        super().showEvent(event)
        self.changed.emit()

    def pixel_samples(self):
        image = G.QImage(self.size(), G.QImage.Format_ARGB32)
        image.fill(C.Qt.transparent)
        self.render(image)
        samples = (("Background", 15, 15), ("Circle", 81, 89),
                   ("Square", 201, 89), ("Triangle", 322, 88))
        return {name: image.pixelColor(x, y).name() for name, x, y in samples}


class Playground(W.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Settings Window · Qt")
        self.resize(638, 535)
        self.inspector_path = os.environ.get("OBJECT_STUDIO_FIXTURE_DATA")
        self.inspector_data = {"app_version": FIXTURE_VERSION}
        self.outline = None
        self.outline_timer = C.QTimer(self, singleShot=True)
        self.outline_timer.timeout.connect(self.hide_outline)
        layout = W.QVBoxLayout(self)
        title = W.QLabel("Component Playground")
        title.setStyleSheet("font-size: 22px; font-weight: 600; padding: 6px 2px;")
        layout.addWidget(title)
        self.tabs = tag(W.QTabWidget(), "Settings sections")
        layout.addWidget(self.tabs)
        self.forms = {}
        for title in TABS:
            page = tag(W.QWidget(), title)
            page.setAccessibleDescription("os-tab-scope:" + title)
            form = W.QFormLayout(page)
            form.setContentsMargins(16, 16, 16, 16)
            form.setFieldGrowthPolicy(W.QFormLayout.ExpandingFieldsGrow)
            self.forms[title] = form
            self.tabs.addTab(page, title)

        self.secondary = W.QWidget(self, C.Qt.Window)
        self.secondary.setWindowTitle("Secondary Window · Qt")
        self.secondary.resize(380, 145)
        detail = W.QFormLayout(self.secondary)
        self.secondary_name = self.field(detail, "Name", W.QLineEdit())
        self.secondary_status = tag(W.QLineEdit(), "Secondary Status")
        self.secondary_status.setReadOnly(True)
        self.button(detail, "Apply", lambda: self.secondary_status.setText(self.secondary_name.text()))
        detail.addRow(self.secondary_status)

        general = self.forms["General"]
        self.name = self.field(general, "Name", W.QLineEdit())
        self.description = self.field(general, "Description", W.QTextEdit())
        self.description.setFixedHeight(70)
        self.enabled = self.field(general, "Enabled", W.QCheckBox())
        self.standard = W.QRadioButton("Standard")
        self.extended = W.QRadioButton("Extended")
        self.toggle = tag(W.QPushButton(), "Toggle")
        self.toggle.setCheckable(True)
        self.toggle.toggled.connect(self.describe_switch)
        for widget in (self.standard, self.extended, self.toggle):
            general.addRow(widget)
        self.status = self.field(general, "Status", W.QLineEdit())
        self.status.setReadOnly(True)
        self.button(general, "Apply", lambda: self.status.setText("Applied: " + self.name.text()))
        self.button(general, "Reset", self.reset)
        self.button(general, "Open Secondary Window", self.secondary.show)

        appearance = self.forms["Appearance"]
        self.theme = self.field(appearance, "Theme", W.QComboBox())
        self.theme.addItems(["Dark Mode", "Light Mode", "System Default"])
        self.font = self.field(appearance, "Font Size", W.QSpinBox())
        self.font.setRange(8, 36)
        self.scale = self.field(appearance, "Preview scale", W.QSlider(C.Qt.Horizontal))
        self.scale.setRange(50, 150)
        self.scale.setValue(100)
        self.delivery = self.field(appearance, "Delivery Date", W.QDateEdit())
        self.delivery.setDisplayFormat("yyyy-MM-dd")
        self.delivery.setCalendarPopup(True)
        self.font.valueChanged.connect(self.describe_values)
        self.scale.valueChanged.connect(self.describe_values)
        self.delivery.dateChanged.connect(self.describe_values)
        self.color = tag(W.QLabel("Foreground sample"), "Foreground sample")
        self.color_index = 0
        appearance.addRow(self.color)
        self.button(appearance, "Next color", self.next_color)
        self.button(appearance, "Apply", self.apply_appearance)

        lists = self.forms["Lists"]
        self.option = self.field(lists, "Inventory Option", W.QComboBox())
        self.option.addItems(OPTIONS)
        self.option.setMaxVisibleItems(12)
        self.option.setStyleSheet("QComboBox { combobox-popup: 0; }")
        self.option.view().setVerticalScrollMode(W.QAbstractItemView.ScrollPerItem)
        self.option.view().setVerticalScrollBarPolicy(C.Qt.ScrollBarAsNeeded)
        self.options = tag(W.QListWidget(), "Inventory List")
        self.options.addItems(OPTIONS)
        self.options.setFixedHeight(80)
        lists.addRow(self.options)
        self.selection = tag(W.QLineEdit(), "Inventory Selection")
        self.selection.setReadOnly(True)
        self.options.itemSelectionChanged.connect(lambda: self.selection.setText(
            self.options.selectedItems()[0].text() if self.options.selectedItems() else "No selection"))
        W.QShortcut(G.QKeySequence.Copy, self.options, activated=self.copy_selection)
        lists.addRow(self.selection)
        self.search = self.field(lists, "Search Inventory", W.QLineEdit())
        self.table = tag(W.QTableWidget(40, 4), "Inventory Table")
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Category", "Value"])
        self.table.setEditTriggers(W.QAbstractItemView.DoubleClicked | W.QAbstractItemView.EditKeyPressed)
        self.table.horizontalHeader().setSectionResizeMode(W.QHeaderView.Stretch)
        for i in range(1, 41):
            for j, value in enumerate([i, "Inventory Item {}".format(i), "Group {}".format(i % 4 + 1), i * 5]):
                cell = W.QTableWidgetItem(str(value))
                if j != 1:
                    cell.setFlags(cell.flags() & ~C.Qt.ItemIsEditable)
                self.table.setItem(i - 1, j, cell)
        self.hide_value = W.QCheckBox("Hide Value column")
        self.hide_value.toggled.connect(self.hide_table_value)
        lists.addRow(self.hide_value)
        lists.addRow(self.table)
        self.table.itemChanged.connect(self.describe_table)
        self.search.textChanged.connect(self.filter_table)
        self.theme.currentIndexChanged.connect(self.describe_collections)
        self.option.currentIndexChanged.connect(self.describe_collections)
        self.options.itemSelectionChanged.connect(self.describe_collections)

        validation = self.forms["Validation"]
        self.number = self.field(validation, "Numeric Value", W.QLineEdit())
        self.number_palette = G.QPalette(self.number.palette())
        self.applied_number = None
        caption = validation.labelForField(self.number)
        add_tooltip(caption, "Number used by this validation example.")
        add_tooltip(self.number, "Enter 1–9 digits (0–9). Accepted range: 10–100.")
        self.inspector_data["tooltips"] = [
            ["label", caption.text(), caption.toolTip()],
            ["textbox", self.number.accessibleName(), self.number.toolTip()],
        ]
        self.field(validation, "Disabled Field", W.QLineEdit("Disabled example")).setEnabled(False)
        self.field(validation, "Read-only Field", W.QLineEdit("Read-only example")).setReadOnly(True)
        validation.addRow("Reference Note", tag(W.QLineEdit(), "Field"))
        self.validity = tag(W.QLabel(), "Validation Status")
        validation.addRow(self.validity)
        self.button(validation, "Apply", self.validate_number)
        self.button(validation, "Reset", self.reset)
        self.number.textChanged.connect(self.refresh_number)

        self.dynamic = None
        self.tabs.currentChanged.connect(self.hide_outline)
        self.tabs.currentChanged.connect(self.tab_changed)
        graphics = self.forms["Graphics"]
        self.canvas = Geometry()
        self.canvas.changed.connect(self.describe_canvas)
        graphics.addRow(self.canvas)
        self.button(graphics, "Reset Shapes", self.canvas.reset)
        if self.inspector_path and os.environ.get("OBJECT_STUDIO_DRAFT_LAB") == "1":
            from template_page import TemplatePage
            self.coverage = TemplatePage()
            self.tabs.addTab(self.coverage, "Coverage")
            self.coverage_timer = C.QTimer(self, interval=150)
            self.coverage_timer.timeout.connect(self.publish_inspector_data)
            self.coverage_timer.start()
        self.reset()
        self.describe_collections()
        self.describe_values()
        self.describe_switch()
        action_path = os.environ.get("OBJECT_STUDIO_FIXTURE_ACTION")
        if action_path:
            self.action_path = Path(action_path)
            self.action_timer = C.QTimer(self, interval=40)
            self.action_timer.timeout.connect(self.poll_action)
            self.action_timer.start()
        if self.inspector_path:
            self.secondary.installEventFilter(self)
            self.tabs.currentChanged.connect(self.publish_inspector_data)

    def showEvent(self, event):
        super().showEvent(event)
        if self.inspector_path:
            C.QTimer.singleShot(0, self.publish_inspector_data)

    def eventFilter(self, watched, event):
        if watched is self.secondary and event.type() in (C.QEvent.Show, C.QEvent.Hide):
            C.QTimer.singleShot(0, self.publish_inspector_data)
        return super().eventFilter(watched, event)

    def poll_action(self):
        try:
            data = self.action_path.read_bytes()
            self.action_path.unlink()
        except OSError:
            return
        try:
            fields = [base64.b64decode(field, validate=True).decode("utf-8") for field in data.splitlines()]
            if len(fields) not in (7, 8):
                return
            title, panel, label, role, action, value, token = fields[:7]
            tab = fields[7] if len(fields) == 8 else None
        except (ValueError, UnicodeError):
            return
        if not re.fullmatch("[a-f0-9]{32}", token):
            return
        result = self.apply_inspector_action(title, panel, label, role, action, value, tab=tab)
        reply = C.QSaveFile(str(self.action_path.with_name(token + ".reply")))
        if reply.open(C.QIODevice.WriteOnly):
            reply.write(b"ok" if result else b"rejected")
            reply.commit()

    def widget_tab(self, widget):
        """Read the tab path from the widget's actual parent pages."""
        path = []
        parent = widget.parentWidget()
        while parent is not None:
            if isinstance(parent, W.QTabWidget):
                for index in range(parent.count()):
                    page = parent.widget(index)
                    if page is widget or page.isAncestorOf(widget):
                        path.append(parent.tabText(index))
                        break
            parent = parent.parentWidget()
        return " › ".join(reversed(path))

    def apply_inspector_action(self, title, panel, label, role, action, value, *, tab=None):
        kinds = {
            ("text", "textbox"): (W.QLineEdit, W.QTextEdit, W.QPlainTextEdit),
            ("clear", "textbox"): (W.QLineEdit, W.QTextEdit, W.QPlainTextEdit),
            ("click", "button"): W.QAbstractButton, ("click", "checkbox"): W.QAbstractButton,
            ("click", "radio"): W.QRadioButton, ("click", "toggle"): W.QAbstractButton,
            ("select", "combobox"): W.QComboBox, ("select", "list"): W.QListWidget,
            ("select", "tree"): W.QTreeWidget, ("expand", "tree"): W.QTreeWidget,
            ("collapse", "tree"): W.QTreeWidget,
            ("check", "checkbox"): W.QCheckBox, ("uncheck", "checkbox"): W.QCheckBox,
            ("value", "spinbox"): W.QSpinBox, ("value", "date"): W.QDateEdit, ("value", "slider"): W.QSlider,
            ("increment", "spinbox"): W.QSpinBox, ("decrement", "spinbox"): W.QSpinBox,
        }
        if action == "reveal":
            self.hide_outline()
        if action in ("navigate", "reveal") and role == "tabitem" and title == self.windowTitle() and self.isVisible():
            if tab is not None and tab != label:
                return False
            parts = label.split(" › ")
            tabs = self.tabs
            for part in parts:
                matches = [i for i in range(tabs.count()) if tabs.tabText(i) == part]
                if len(matches) != 1:
                    return False
                tabs.setCurrentIndex(matches[0])
                if part != parts[-1]:
                    children = tabs.currentWidget().findChildren(W.QTabWidget)
                    if len(children) != 1:
                        return False
                    tabs = children[0]
            if action == "navigate":
                return True
            bar = tabs.tabBar()
            return self.show_outline(self, bar, bar.tabRect(tabs.currentIndex()), value)
        kind = kinds.get((action, role))
        if action == "reveal":
            kind = {"textbox": (W.QLineEdit, W.QTextEdit, W.QPlainTextEdit), "button": W.QAbstractButton,
                    "checkbox": W.QAbstractButton, "radio": W.QRadioButton, "toggle": W.QAbstractButton,
                    "combobox": W.QComboBox, "list": W.QListWidget, "table": W.QTableWidget, "tree": W.QTreeWidget,
                    "group": W.QGroupBox,
                    "slider": W.QSlider, "spinbox": W.QSpinBox, "date": W.QDateEdit,
                    "label": W.QLabel, "canvas": Geometry}.get(role)
        windows = [window for window in (self, self.secondary) if window.windowTitle() == title and window.isVisible()]
        if action == "focus" and role == "window" and len(windows) == 1 and label == title:
            self.focus_window(windows[0])
            return True
        if action == "reveal" and role == "window" and len(windows) == 1 and label == title:
            return self.show_outline(windows[0], windows[0], windows[0].rect(), value)
        if not kind or len(windows) != 1:
            return False
        window = windows[0]
        matches = []
        for widget in window.findChildren(W.QWidget):
            if (not isinstance(widget, kind) or widget.window() is not window or not widget.isVisible()
                    or (action != "reveal" and not widget.isEnabled()) or (widget.accessibleName() or
                    (widget.text() if isinstance(widget, (W.QAbstractButton, W.QLabel)) else "")) != label):
                continue
            if tab is not None and self.widget_tab(widget) != tab:
                continue
            if (role == "button" and (isinstance(widget, (W.QRadioButton, W.QCheckBox)) or widget.isCheckable())
                    or role == "toggle" and not widget.isCheckable()
                    or role == "textbox" and isinstance(widget.parentWidget(), W.QAbstractSpinBox)):
                continue
            parent = widget if role == "group" else widget.parentWidget()
            while panel and parent is not None and parent.accessibleName() != panel:
                parent = parent.parentWidget()
            if not panel or parent is not None:
                matches.append(widget)
        if len(matches) != 1:
            return False
        widget = matches[0]
        if action == "reveal":
            return self.show_outline(window, widget, widget.rect(), value)
        if action in ("text", "clear"):
            if widget.isReadOnly():
                return False
            if action == "clear":
                widget.clear()
            elif isinstance(widget, W.QLineEdit):
                widget.setText(value)
            else:
                widget.setPlainText(value)
        elif action == "click":
            widget.click()
        elif action in ("check", "uncheck"):
            if widget.isChecked() != (action == "check"):
                widget.click()
        elif action in ("increment", "decrement"):
            if widget.isReadOnly():
                return False
            widget.stepBy(1 if action == "increment" else -1)
        elif action == "value":
            if hasattr(widget, "isReadOnly") and widget.isReadOnly():
                return False
            if isinstance(widget, W.QDateEdit):
                date = C.QDate.fromString(value, "yyyy-MM-dd")
                if not date.isValid() or not widget.minimumDate() <= date <= widget.maximumDate():
                    return False
                widget.setDate(date)
            else:
                try:
                    number = int(value)
                except ValueError:
                    return False
                if not widget.minimum() <= number <= widget.maximum():
                    return False
                widget.setValue(number)
        elif isinstance(widget, W.QTreeWidget):
            matches = [item for path, item in self.tree_entries(widget) if path == value]
            if len(matches) != 1 or (action != "select" and not matches[0].childCount()):
                return False
            item = matches[0]
            if action == "select":
                parent = item.parent()
                while parent is not None:
                    parent.setExpanded(True)
                    parent = parent.parent()
                widget.setCurrentItem(item, 0, C.QItemSelectionModel.ClearAndSelect)
                widget.scrollToItem(item)
                widget.setFocus()
            else:
                item.setExpanded(action == "expand")
        else:
            if isinstance(widget, W.QComboBox):
                choices = [widget.itemText(i) for i in range(widget.count())]
                if choices.count(value) != 1:
                    return False
                widget.setCurrentIndex(choices.index(value))
                widget.activated[int].emit(widget.currentIndex())
            else:
                choices = [widget.item(i).text() for i in range(widget.count())]
                if choices.count(value) != 1:
                    return False
                widget.setCurrentRow(choices.index(value), C.QItemSelectionModel.ClearAndSelect)
                widget.scrollToItem(widget.currentItem())
                widget.setFocus()
                widget.itemClicked.emit(widget.currentItem())
        return True

    def hide_outline(self):
        if self.outline is not None:
            self.outline.hide()

    @staticmethod
    def focus_window(window):
        if window.isMinimized():
            window.showNormal()
        window.raise_()
        window.activateWindow()

    def show_outline(self, window, widget, rect, duration):
        try:
            milliseconds = int(duration)
        except ValueError:
            return False
        if not 100 <= milliseconds <= 60000:
            return False
        self.focus_window(window)
        if self.outline is None:
            self.outline = W.QFrame(window)
            self.outline.setAttribute(C.Qt.WA_TransparentForMouseEvents)
            self.outline.setFocusPolicy(C.Qt.NoFocus)
            self.outline.setStyleSheet("border: 3px solid #ffdb39; background: transparent;")
        elif self.outline.parentWidget() is not window:
            self.outline.setParent(window)
        if widget is window:
            bounds = window.rect().adjusted(2, 2, -2, -2)
        else:
            origin = widget.mapTo(window, rect.topLeft())
            bounds = C.QRect(origin, rect.size()).adjusted(-2, -2, 2, 2).intersected(window.rect())
        self.outline.setGeometry(bounds)
        self.outline.show()
        self.outline.raise_()
        self.outline_timer.start(milliseconds)
        return True

    def describe_collections(self):
        if not self.inspector_path:
            return
        for combo in (self.theme, self.option):
            data = {"items": [combo.itemText(i) for i in range(combo.count())],
                    "selected": [combo.currentIndex()] if combo.currentIndex() >= 0 else []}
            if combo is self.option:
                data["scrollable_popup"] = combo.count() > combo.maxVisibleItems()
            self.inspector_data[combo.accessibleName()] = "os-options:" + json.dumps(data, ensure_ascii=False)
        data = {"items": [self.options.item(i).text() for i in range(self.options.count())],
                "selected": [self.options.row(item) for item in self.options.selectedItems()]}
        self.inspector_data[self.options.accessibleName()] = "os-options:" + json.dumps(data, ensure_ascii=False)
        self.publish_inspector_data()

    def copy_selection(self):
        selected = self.options.selectedItems()
        if selected:
            W.QApplication.clipboard().setText("\n".join(item.text() for item in selected))

    @staticmethod
    def tree_entries(tree):
        def visit(item, parent):
            path = "{} › {}".format(parent, item.text(0)) if parent else item.text(0)
            yield path, item
            for i in range(item.childCount()):
                yield from visit(item.child(i), path)
        for i in range(tree.topLevelItemCount()):
            yield from visit(tree.topLevelItem(i), "")

    def describe_tree(self, tree):
        if not self.inspector_path:
            return
        entries = list(self.tree_entries(tree))
        data = {"options": [path for path, item in entries],
                "selection": [path for path, item in entries if item.isSelected()],
                "expanded": [path for path, item in entries if item.isExpanded()]}
        self.inspector_data[tree.accessibleName()] = "os-tree:" + json.dumps(data, ensure_ascii=False)
        self.publish_inspector_data()

    def describe_values(self):
        if not self.inspector_path:
            return
        for widget in (self.font, self.scale):
            data = {"value": widget.value(), "minimum": widget.minimum(), "maximum": widget.maximum()}
            if isinstance(widget, W.QAbstractSpinBox):
                data["read_only"] = widget.isReadOnly()
            self.inspector_data[widget.accessibleName()] = "os-range:" + json.dumps(data)
        self.inspector_data["Delivery Date"] = "os-value:" + json.dumps({
            "value": self.delivery.date().toString("yyyy-MM-dd"), "read_only": self.delivery.isReadOnly()})
        self.publish_inspector_data()

    def describe_switch(self):
        active = self.toggle.isChecked()
        title, foreground, background = (("Active", "#ffffff", "#16734e") if active
                                         else ("Inactive", "#d1d7dd", "#515964"))
        self.toggle.setText(title)
        self.toggle.setMinimumWidth(92)
        self.toggle.setStyleSheet("color:{}; background-color:{}; border:1px solid {}; border-radius:3px;"
                                  .format(foreground, background, background))
        if self.inspector_path:
            self.inspector_data["Toggle"] = "os-switch:" + json.dumps({
                "selected": active, "display_text": title, "foreground": foreground, "background": background})
            self.publish_inspector_data()

    def describe_canvas(self):
        if not self.inspector_path or not self.canvas.isVisible():
            return
        samples = self.canvas.pixel_samples()
        self.inspector_data[self.canvas.accessibleName()] = "os-canvas:" + json.dumps(samples)
        self.publish_inspector_data()

    def publish_inspector_data(self):
        current = self.tabs.currentWidget()
        title = self.tabs.tabText(self.tabs.currentIndex())
        active_tabs = [title]
        nested = current.findChild(W.QTabWidget, options=C.Qt.FindDirectChildrenOnly)
        if nested is not None and nested.currentIndex() >= 0:
            active_tabs.append(title + " › " + nested.tabText(nested.currentIndex()))
        self.inspector_data["active_tabs"] = active_tabs
        if hasattr(self, "coverage"):
            self.inspector_data["coverage"] = self.coverage.snapshot() if title == "Coverage" else []
        self.inspector_data["window_ids"] = {
            window.windowTitle(): int(window.winId()) for window in (self, self.secondary) if window.isVisible()
        }
        file = C.QSaveFile(self.inspector_path)
        if file.open(C.QIODevice.WriteOnly):
            data = json.dumps(self.inspector_data, ensure_ascii=False).encode("utf-8")
            if file.write(data) == len(data):
                file.commit()
            else:
                file.cancelWriting()

    @staticmethod
    def field(form, label, widget):
        tag(widget, label)
        caption = W.QLabel(label)
        caption.setBuddy(widget)
        form.addRow(caption, widget)
        return widget

    @staticmethod
    def button(form, title, action):
        button = W.QPushButton(title)
        button.clicked.connect(action)
        form.addRow(button)
        return button

    def filter_table(self, query):
        for index in range(self.table.rowCount()):
            self.table.setRowHidden(index, query.casefold() not in
                                    self.table.item(index, 1).text().casefold())
        self.describe_table()

    def hide_table_value(self, hidden):
        self.table.setColumnHidden(3, hidden)
        self.describe_table()

    def describe_table(self):
        if not self.inspector_path:
            return
        columns = [i for i in range(self.table.columnCount()) if not self.table.isColumnHidden(i)]
        data = {"headers": [self.table.horizontalHeaderItem(i).text() for i in columns],
                "rows": [[self.table.item(row, column).text()
                for column in columns] for row in range(self.table.rowCount())
                if not self.table.isRowHidden(row)]}
        self.inspector_data[self.table.accessibleName()] = "os-table:" + json.dumps(data, ensure_ascii=False)
        self.publish_inspector_data()

    def validate_number(self):
        value = self.number.text()
        if self.valid_number(value):
            self.applied_number = value
        self.refresh_number()

    @staticmethod
    def valid_number(value):
        return bool(re.fullmatch(r"[0-9]{1,9}", value)) and NUMBER_MIN <= int(value) <= NUMBER_MAX

    def refresh_number(self):
        value = self.number.text()
        if not self.valid_number(value):
            state, status, foreground, border = "invalid", "Invalid · enter 10–100", "#bc252f", "#bc252f"
        elif value == self.applied_number:
            state, status = "applied", "Applied: " + value
            foreground = self.number_palette.color(G.QPalette.Text).name()
            border = self.number_palette.color(G.QPalette.Mid).name()
        else:
            state, status, foreground, border = "valid", "Valid · awaiting Apply", "#16734e", "#16734e"
        self.number.setStyleSheet("color:{}; border:2px solid {};".format(foreground, border))
        self.validity.setText(status)
        if self.inspector_path:
            data = {"value": value, "validation_state": state, "minimum": NUMBER_MIN, "maximum": NUMBER_MAX,
                    "foreground": foreground, "border": border,
                    "apply_confirmation": "confirmed" if state == "applied" else "pending"}
            if self.applied_number is not None:
                data["applied_value"] = self.applied_number
            self.inspector_data["Numeric Value"] = "os-validation:" + json.dumps(data)
            self.inspector_data["Validation Status"] = "os-label:" + json.dumps({"value": status})
            self.publish_inspector_data()

    def apply_appearance(self):
        foreground, background = [
            ("#ffffff", "#a52336"), ("#242018", "#ffa347"), ("#ffffff", "#16734e"),
            ("#242018", "#f3d24a"), ("#242018", "#ffffff"),
        ][self.color_index]
        self.color.setStyleSheet("color:{}; background-color:{}; font-size:{}pt; padding:4px;".format(
            foreground, background, self.font.value()))
        if self.inspector_path:
            self.inspector_data["Foreground sample"] = "os-colors:" + foreground + "," + background
            self.publish_inspector_data()

    def next_color(self):
        self.color_index = (self.color_index + 1) % 5
        self.apply_appearance()

    def tab_changed(self, index):
        if self.tabs.tabText(index) != "Advanced" or self.dynamic is not None:
            return
        form = self.forms["Advanced"]
        first = tag(W.QGroupBox("Panel A"), "Panel A")
        second = tag(W.QGroupBox("Panel B"), "Panel B")
        for group in (first, second):
            group.setAccessibleDescription("os-group")
        self.field(W.QFormLayout(first), "Name", W.QLineEdit())
        self.dynamic = W.QFormLayout(second)
        form.addRow(first)
        form.addRow(second)
        self.toggle_dynamic()
        self.button(form, "Remove / Recreate", self.toggle_dynamic)
        nested = tag(W.QTabWidget(), "Advanced sections")
        nested.currentChanged.connect(self.hide_outline)
        for title in ("Profiles", "Defaults"):
            page = tag(W.QWidget(), title)
            page.setAccessibleDescription("os-tab-scope:Advanced › " + title)
            self.field(W.QFormLayout(page), "Mode", W.QLineEdit(title))
            if title == "Defaults":
                tree = tag(W.QTreeWidget(), "Deployment Tree")
                tree.setHeaderLabel("Node / Computer / Application")
                root = W.QTreeWidgetItem(tree, ["Node A"])
                for computer in ("Computer 01", "Computer 02"):
                    branch = W.QTreeWidgetItem(root, [computer])
                    W.QTreeWidgetItem(branch, ["Inventory App"])
                for signal in (tree.itemSelectionChanged, tree.itemExpanded, tree.itemCollapsed):
                    signal.connect(lambda *args, tree=tree: self.describe_tree(tree))
                page.layout().addRow(tree)
                self.describe_tree(tree)
            nested.addTab(page, title)
        form.addRow(nested)
        if self.inspector_path:
            nested.currentChanged.connect(self.publish_inspector_data)

    def toggle_dynamic(self):
        if self.dynamic.rowCount():
            self.dynamic.removeRow(0)
        else:
            self.field(self.dynamic, "Name", W.QLineEdit())

    def reset(self):
        self.tabs.setCurrentIndex(0)
        self.name.setText("Sample")
        self.description.clear()
        self.enabled.setChecked(True)
        self.standard.setChecked(True)
        self.toggle.setChecked(False)
        self.status.setText("Ready")
        self.theme.setCurrentIndex(2)
        self.font.setValue(12)
        self.delivery.setDate(C.QDate(2026, 1, 15))
        self.color_index = 0
        self.apply_appearance()
        self.option.setCurrentIndex(0)
        self.options.setCurrentRow(-1)
        self.selection.setText("No selection")
        self.search.clear()
        self.hide_value.setChecked(False)
        self.describe_table()
        self.table.clearSelection()
        self.number.setText("12")
        self.validate_number()
        advanced = self.forms["Advanced"]
        while advanced.rowCount():
            advanced.removeRow(0)
        self.dynamic = None
        self.secondary_name.setText("Secondary")
        self.secondary_status.setText("Ready")
        self.secondary.hide()
        self.canvas.reset()


def self_test(fixture):
    from PyQt5.QtTest import QTest

    assert fixture.isVisible()
    fixture.name.clear()
    QTest.keyClicks(fixture.name, "Edited")
    fixture.description.setPlainText("Örnek")
    assert fixture.name.text() == "Edited" and fixture.description.toPlainText() == "Örnek"
    fixture.description.clear()
    fixture.enabled.click()
    fixture.extended.click()
    fixture.toggle.click()
    assert not fixture.enabled.isChecked() and not fixture.standard.isChecked() and fixture.toggle.isChecked()
    fixture.tabs.setCurrentIndex(2)
    fixture.option.showPopup()
    QTest.qWait(20)
    scrollbar = fixture.option.view().verticalScrollBar()
    assert scrollbar.maximum() > 0
    scrollbar.setValue(scrollbar.maximum())
    assert scrollbar.value() > 0
    fixture.option.hidePopup()
    fixture.option.setCurrentIndex(63)
    fixture.options.setCurrentRow(62)
    assert fixture.option.currentText() == OPTIONS[63] and fixture.selection.text() == OPTIONS[62]
    fixture.options.setCurrentItem(fixture.options.item(1), C.QItemSelectionModel.NoUpdate)
    clipboard = W.QApplication.clipboard()
    previous = clipboard.text()
    try:
        fixture.copy_selection()
        assert clipboard.text() == OPTIONS[62]
        assert fixture.apply_inspector_action(fixture.windowTitle(), "", "Inventory List", "list", "select", OPTIONS[1], tab="Lists")
        fixture.copy_selection()
        assert clipboard.text() == OPTIONS[1] == fixture.selection.text()
    finally:
        if previous or clipboard.mimeData().hasText():
            clipboard.setText(previous)
    assert fixture.table.rowCount() == 40 and fixture.table.columnCount() == 4
    fixture.search.setText("Inventory Item 40")
    assert fixture.table.isRowHidden(0) and not fixture.table.isRowHidden(39)
    assert fixture.table.item(39, 3).text() == "200"
    fixture.tabs.setCurrentIndex(3)
    fixture.number.setText("invalid")
    fixture.validate_number()
    assert fixture.validity.text().startswith("Invalid") and "#bc252f" in fixture.number.styleSheet()
    assert fixture.dynamic is None
    fixture.tabs.setCurrentIndex(4)
    assert fixture.dynamic.rowCount() == 1
    fixture.toggle_dynamic()
    assert fixture.dynamic.rowCount() == 0
    fixture.toggle_dynamic()
    assert fixture.dynamic.rowCount() == 1
    fixture.secondary.show()
    assert fixture.secondary.isVisible()
    fixture.tabs.setCurrentIndex(5)
    QTest.mouseClick(fixture.canvas, C.Qt.LeftButton)
    assert fixture.canvas.alternate
    fixture.reset()
    assert fixture.dynamic is None and not fixture.secondary.isVisible() and not fixture.canvas.alternate
    assert fixture.enabled.isChecked() and fixture.standard.isChecked() and not fixture.toggle.isChecked()
    assert fixture.name.text() == "Sample" and fixture.validity.text() == "Applied: 12"
    assert fixture.apply_inspector_action(fixture.windowTitle(), "", "Advanced › Defaults", "tabitem", "reveal", "120")
    assert fixture.outline.isVisible()
    QTest.qWait(180)
    assert not fixture.outline.isVisible()
    assert fixture.apply_inspector_action(fixture.windowTitle(), "", "Mode", "textbox", "reveal", "120")
    assert fixture.outline.isVisible()
    for window in (fixture, fixture.secondary):
        window.show()
        title = window.windowTitle()
        assert fixture.apply_inspector_action(title, "", title, "window", "reveal", "120")
        assert fixture.outline.parentWidget() is window
        assert fixture.outline.geometry() == window.rect().adjusted(2, 2, -2, -2)
    fixture.hide_outline()
    print("PASS Qt fixture oracle: window, text, checkbox, radio, toggle, combo, list, table, validation, lazy, canvas, reset")
    print("PASS Qt fixture oracle: nested tab, component and whole-window outlines")


if __name__ == "__main__":
    private_bus = os.environ.get("OBJECT_STUDIO_PRIVATE_ATSPI")
    if private_bus:
        from PyQt5.QtDBus import QDBusConnection
        if not QDBusConnection.connectToBus(private_bus, "a11y").isConnected():
            sys.exit("Object Studio could not connect its Qt fixture to the private AT-SPI bus.")
    app = W.QApplication(sys.argv)
    window = Playground()
    window.show()
    if "--self-test" in sys.argv:
        app.processEvents()
        self_test(window)
    else:
        sys.exit(app.exec_())
