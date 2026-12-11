import json
from pathlib import Path
import sys
from threading import Event

from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W

from . import capture
from .catalog import Catalog, FIXTURE_TABS, key
from .export import Preview, definitions


DARK = {
    "app": "#101722", "surface": "#172131", "input": "#121b29", "border": "#334358",
    "text": "#eaf0fa", "muted": "#a0b2cb", "accent": "#8edccb", "accent_text": "#092b2a",
    "hover": "#25374e", "selection": "#2b4857", "warning": "#ffc986",
}
LIGHT = {
    "app": "#edf2f7", "surface": "#ffffff", "input": "#f5f8fb", "border": "#c7d3e0",
    "text": "#172940", "muted": "#4f657d", "accent": "#17665b", "accent_text": "#ffffff",
    "hover": "#e6edf5", "selection": "#d7ece9", "warning": "#8b4500",
}
TITLES = {
    "qt": "Qt Component Playground", "swing": "Swing Component Playground", "gtk": "GTK Component Playground",
}
DETAIL_FIELDS = ("class", "value", "enabled", "visible", "selected", "selection", "read_only",
                 "rows", "columns", "foreground", "background", "border", "shapes", "options_coverage")
FIELD_NAMES = {"read_only": "Read only", "options_coverage": "Options coverage"}


def stylesheet(theme):
    return """
        QWidget {{ color:{text}; font-size:13px; }}
        QMainWindow, QDialog, QWidget#shell {{ background:{app}; }}
        QFrame#panel, QFrame#header, QStatusBar {{ background:{surface}; border:1px solid {border}; border-radius:9px; }}
        QLabel#brand {{ font-size:24px; font-weight:700; }}
        QLabel#heading {{ font-size:15px; font-weight:700; }}
        QLabel#muted {{ color:{muted}; }}
        QLabel#notice {{ color:{warning}; }}
        QLineEdit, QComboBox, QPlainTextEdit, QTextEdit, QTreeWidget, QListWidget {{
            background:{input}; border:1px solid {border}; border-radius:6px;
            selection-background-color:{selection}; selection-color:{text};
        }}
        QLineEdit, QComboBox {{ padding:4px 8px; min-height:22px; }}
        QComboBox QAbstractItemView, QMenu {{ background:{surface}; border:1px solid {border}; selection-background-color:{hover}; }}
        QMenu::item {{ padding:6px 18px; }}
        QPushButton {{ background:{surface}; border:1px solid {border}; border-radius:6px;
                       padding:5px 10px; min-height:21px; font-weight:600; }}
        QPushButton:hover, QToolButton:hover {{ background:{hover}; }}
        QPushButton#primary {{ background:{accent}; color:{accent_text}; border-color:{accent}; }}
        QPushButton#primary:hover {{ border-color:{text}; }}
        QPushButton#primary:disabled {{ background:{input}; color:{muted}; border-color:{border}; }}
        QPushButton:disabled, QLineEdit:disabled, QComboBox:disabled {{ color:{muted}; background:{input}; }}
        QPushButton:focus, QLineEdit:focus, QComboBox:focus, QTreeWidget:focus, QListWidget:focus {{ border:1px solid {accent}; }}
        QHeaderView::section {{ background:{surface}; border:0; padding:5px; color:{muted}; }}
        QTreeView::item, QListView::item {{ padding:3px 2px; }}
        QTreeView::item:selected, QListView::item:selected {{ background:{selection}; color:{text}; }}
        QTabWidget::pane {{ border:1px solid {border}; background:{surface}; }}
        QTabBar::tab {{ background:{input}; color:{muted}; padding:6px 12px; margin-right:2px; }}
        QTabBar::tab:selected {{ background:{surface}; color:{text}; border-bottom:2px solid {accent}; }}
        QSplitter::handle {{ background:{app}; }}
        QScrollArea {{ border:0; }}
        QProgressBar {{ border:0; background:{input}; max-height:3px; }}
        QProgressBar::chunk {{ background:{accent}; }}
        QToolTip {{ background:{surface}; color:{text}; border:1px solid {border}; padding:4px; }}
    """.format(**theme)


def label(text, name):
    widget = W.QLabel(text)
    widget.setObjectName(name)
    return widget


def panel():
    frame = W.QFrame()
    frame.setObjectName("panel")
    layout = W.QVBoxLayout(frame)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(8)
    return frame, layout


def editor(read_only=True):
    box = W.QPlainTextEdit()
    box.setReadOnly(read_only)
    box.setFont(G.QFontDatabase.systemFont(G.QFontDatabase.FixedFont))
    box.setLineWrapMode(W.QPlainTextEdit.NoWrap)
    return box


def button(text, handler, tooltip="", primary=False):
    widget = W.QPushButton(text)
    widget.clicked.connect(handler)
    widget.setToolTip(tooltip)
    if primary:
        widget.setObjectName("primary")
    return widget


def property_text(cell):
    if cell["status"] != "supported":
        return cell["status"].replace("_", " ")
    item = cell.get("value")
    if isinstance(item, bool):
        return "True" if item else "False"
    if isinstance(item, (list, dict)):
        return json.dumps(item, ensure_ascii=False)
    return str(item) if item != "" else "(empty text)"


class Map(W.QWidget):
    selected = C.pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.theme = DARK
        self.bounds = None
        self.items = []
        self.selection = set()
        self.regions = []
        self.setMinimumSize(215, 180)
        self.setSizePolicy(W.QSizePolicy.Expanding, W.QSizePolicy.Expanding)

    def paintEvent(self, event):
        painter = G.QPainter(self)
        painter.setRenderHint(G.QPainter.Antialiasing)
        area = C.QRectF(self.rect()).adjusted(1, 1, -1, -1)
        painter.setPen(G.QColor(self.theme["border"]))
        painter.setBrush(G.QColor(self.theme["input"]))
        painter.drawRoundedRect(area, 7, 7)
        self.regions = []
        if not self.bounds:
            painter.setPen(G.QColor(self.theme["muted"]))
            painter.drawText(area.adjusted(18, 10, -18, -10), C.Qt.AlignCenter | C.Qt.TextWordWrap,
                             "Launch a fixture and scan its window to inspect the accessible layout.")
            return
        x, y, width, height = self.bounds
        scale = min((area.width() - 20) / width, (area.height() - 20) / height)
        view = C.QRectF(area.center().x() - width * scale / 2, area.center().y() - height * scale / 2,
                        width * scale, height * scale)
        painter.setBrush(G.QColor(self.theme["surface"]))
        painter.drawRoundedRect(view, 5, 5)
        painter.setClipRect(view)
        queue = sorted(self.items, key=lambda item: (key(item[0]) in self.selection, item[2]))
        for record, bounds, depth in queue:
            if not bounds or record["availability"] == "hidden":
                continue
            bx, by, bw, bh = bounds
            rect = C.QRectF(view.x() + (bx - x) * scale, view.y() + (by - y) * scale,
                            bw * scale, bh * scale).intersected(view)
            if rect.isEmpty():
                continue
            selected = key(record) in self.selection
            painter.setPen(G.QPen(G.QColor(self.theme["accent"] if selected else self.theme["border"]),
                                  2 if selected else 1))
            painter.setBrush(G.QColor(self.theme["selection"] if selected else self.theme["input"]))
            painter.drawRoundedRect(rect, 3, 3)
            if rect.height() >= 12:
                painter.setPen(G.QColor(self.theme["text"] if selected else self.theme["muted"]))
                text = painter.fontMetrics().elidedText(record["label"] or record["role"],
                                                       C.Qt.ElideRight, max(0, int(rect.width() - 8)))
                painter.drawText(rect.adjusted(4, 0, -4, 0), C.Qt.AlignVCenter, text)
            self.regions.append((rect, key(record), depth))

    def mousePressEvent(self, event):
        matches = [(depth, -rect.width() * rect.height(), identity)
                   for rect, identity, depth in self.regions if rect.contains(C.QPointF(event.pos()))]
        matches.sort(reverse=True)
        if matches and (len(matches) == 1 or matches[0][:2] > matches[1][:2]):
            self.selected.emit(matches[0][2])


class ScanSignals(C.QObject):
    done = C.pyqtSignal(object, object)
    failed = C.pyqtSignal(object, str)


class ScanJob(C.QRunnable):
    def __init__(self, session, title):
        super().__init__()
        self.session = session
        self.title = title
        self.cancelled = Event()
        self.signals = ScanSignals()

    def run(self):
        try:
            platform = capture.adapter()
            titles = [self.title] if self.title else list(platform.windows(self.session))
            if not titles:
                raise RuntimeError("The backend found no open fixture windows.")
            snapshots = [(title, capture.scan(self.session, title, self.cancelled)) for title in titles]
            self.signals.done.emit(self, snapshots)
        except Exception as error:
            self.signals.failed.emit(self, str(error))


class Studio(W.QMainWindow):
    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else C.QSettings()
        self.setWindowTitle("Object Studio")
        self.resize(1320, 790)
        self.setMinimumSize(900, 590)
        self.catalog = Catalog()
        self.session = None
        self.job = None
        self.live = False
        self.live_pending = None
        self.live_catalog = None
        self.live_log = []
        self.pick_armed = False
        self.pick_point = None
        self.active_record = None
        self.source = "Idle"
        self.repository = False
        self.snapshots = {}
        self.preview = None
        self.export_files = None
        self.code_payload = ""
        self.items = {}
        self.dark = self.settings.value("theme", "dark") == "dark"

        shell = W.QWidget(objectName="shell")
        self.setCentralWidget(shell)
        layer = W.QVBoxLayout(shell)
        layer.setContentsMargins(12, 10, 12, 8)
        layer.setSpacing(8)
        layer.addWidget(self.build_header())
        self.progress = W.QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.hide()
        layer.addWidget(self.progress)
        self.columns = W.QSplitter(C.Qt.Horizontal)
        self.columns.setChildrenCollapsible(False)
        for part in (self.build_tree(), self.build_map(), self.build_details()):
            self.columns.addWidget(part)
        self.columns.setSizes([315, 500, 335])
        self.columns.setStretchFactor(1, 1)
        self.rows = W.QSplitter(C.Qt.Vertical)
        self.rows.setChildrenCollapsible(False)
        self.rows.addWidget(self.columns)
        self.rows.addWidget(self.build_output())
        self.rows.setSizes([520, 170])
        self.rows.setStretchFactor(0, 1)
        layer.addWidget(self.rows, 1)
        self.statusBar().setSizeGripEnabled(True)
        self.counts = label("", "muted")
        self.statusBar().addPermanentWidget(self.counts)

        self.live_timer = C.QTimer(self)
        self.live_timer.setInterval(1100)
        self.live_timer.timeout.connect(self.live_tick)
        self.pick_timer = C.QTimer(self)
        self.pick_timer.setInterval(35)
        self.pick_timer.timeout.connect(self.pick_tick)
        for keys, action in [("Ctrl+P", self.arm_pick), ("Ctrl+R", self.scan_window),
                             ("Ctrl+L", self.toggle_live), ("Esc", self.cancel),
                             ("Ctrl+F", self.search.setFocus), ("Ctrl+E", self.prepare_selected),
                             ("Ctrl+Shift+E", self.prepare_project)]:
            W.QShortcut(G.QKeySequence(keys), self, activated=action)
        for splitter, name in ((self.columns, "columns"), (self.rows, "rows")):
            state = self.settings.value(name)
            if state:
                splitter.restoreState(state)
        self.apply_theme()
        self.rebuild()
        self.controls()

    def build_header(self):
        frame, layout = panel()
        frame.setObjectName("header")
        heading = W.QHBoxLayout()
        heading.addWidget(label("Object Studio", "brand"))
        heading.addStretch()
        self.theme_button = button("", self.toggle_theme, "Switch the workspace color theme")
        heading.addWidget(self.theme_button)
        layout.addLayout(heading)
        bar = W.QHBoxLayout()
        self.fixture = W.QComboBox()
        kinds = ["qt", "swing"] + (["gtk"] if sys.platform.startswith("linux") else [])
        for kind in kinds:
            self.fixture.addItem(TITLES[kind], kind)
        self.fixture.setToolTip("Choose a bundled synthetic fixture")
        self.fixture.currentIndexChanged.connect(self.fixture_changed)
        bar.addWidget(self.fixture)
        self.launch = button("Launch", self.launch_fixture, "Start the selected fixture as a new local process", True)
        bar.addWidget(self.launch)
        self.pick_button = button("Pick Element", self.arm_pick, "Click a fixture element · Ctrl+P")
        self.scan_button = button("Scan Window", self.scan_window, "Read the selected fixture window · Ctrl+R")
        self.live_button = button("Live Capture", self.toggle_live, "Collect fixture changes while navigating · Ctrl+L")
        self.repository_button = button("Repository", self.toggle_repository, "Browse records from every fixture")
        self.export_button = button("Export Selected", self.prepare_selected, "Preview the selection · Ctrl+E")
        self.project_button = button("Generate Project", self.prepare_project, "Preview all catalog records · Ctrl+Shift+E")
        for item in (self.pick_button, self.scan_button, self.live_button, self.repository_button,
                     self.export_button, self.project_button):
            bar.addWidget(item)
        bar.addStretch()
        layout.addLayout(bar)
        return frame

    def build_tree(self):
        frame, layout = panel()
        self.tree_title = label("Explorer", "heading")
        layout.addWidget(self.tree_title)
        self.search = W.QLineEdit(placeholderText="Search label or alias")
        self.search.setAccessibleName("Search components")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.rebuild)
        layout.addWidget(self.search)
        self.role = W.QComboBox()
        self.role.setAccessibleName("Filter by component role")
        self.role.addItem("All roles", "")
        self.role.currentIndexChanged.connect(self.rebuild)
        layout.addWidget(self.role)
        self.tree = W.QTreeWidget()
        self.tree.setHeaderLabels(["Component", "State"])
        self.tree.header().setStretchLastSection(False)
        self.tree.header().setSectionResizeMode(0, W.QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(1, W.QHeaderView.Interactive)
        self.tree.setColumnWidth(1, 90)
        self.tree.setIndentation(13)
        self.tree.setSelectionMode(W.QAbstractItemView.ExtendedSelection)
        self.tree.setUniformRowHeights(True)
        self.tree.itemSelectionChanged.connect(self.selection_changed)
        self.tree.currentItemChanged.connect(self.selection_changed)
        layout.addWidget(self.tree)
        return frame

    def build_map(self):
        frame, layout = panel()
        top = W.QHBoxLayout()
        top.addWidget(label("Fixture window", "heading"))
        top.addStretch()
        self.show_button = button("Bring forward", self.show_fixture, "Bring only this fixture window forward")
        top.addWidget(self.show_button)
        layout.addLayout(top)
        self.window_choice = W.QComboBox()
        self.window_choice.setAccessibleName("Fixture window")
        self.window_choice.currentIndexChanged.connect(self.show_snapshot)
        layout.addWidget(self.window_choice)
        self.map = Map()
        self.map.selected.connect(self.select_key)
        layout.addWidget(self.map, 1)
        self.map_hint = label("Accessible layout", "muted")
        layout.addWidget(self.map_hint)
        return frame

    def build_details(self):
        frame, layout = panel()
        layout.addWidget(label("Inspector", "heading"))
        self.detail_title = label("Select a component", "muted")
        self.detail_title.setWordWrap(True)
        layout.addWidget(self.detail_title)
        self.alias = W.QLineEdit(placeholderText="snake_case_alias")
        self.alias.setAccessibleName("Python alias")
        self.alias.textEdited.connect(self.edit_record)
        alias_label = W.QLabel("Python alias")
        alias_label.setBuddy(self.alias)
        layout.addWidget(alias_label)
        layout.addWidget(self.alias)
        self.description = W.QLineEdit(placeholderText="Optional description")
        self.description.setAccessibleName("Catalog description")
        self.description.textEdited.connect(self.edit_record)
        layout.addWidget(self.description)
        self.inspector = W.QTabWidget()
        self.properties = W.QTreeWidget()
        self.properties.setHeaderLabels(["Property", "Observed value"])
        self.properties.header().setSectionResizeMode(0, W.QHeaderView.ResizeToContents)
        self.properties.header().setStretchLastSection(True)
        self.properties.setRootIsDecorated(False)
        self.properties.setAlternatingRowColors(False)
        self.inspector.addTab(self.properties, "Properties")
        self.locator = editor()
        self.inspector.addTab(self.locator, "Locator")
        self.options = W.QListWidget()
        self.options.setSelectionMode(W.QAbstractItemView.ExtendedSelection)
        self.options.itemSelectionChanged.connect(self.controls)
        self.inspector.addTab(self.options, "Options")
        self.cells = W.QTreeWidget()
        self.cells.setHeaderLabels(["Row", "Column", "Observed cell"])
        self.cells.setRootIsDecorated(False)
        self.inspector.addTab(self.cells, "Table")
        layout.addWidget(self.inspector, 1)
        return frame

    def build_output(self):
        frame, layout = panel()
        frame.setMinimumHeight(118)
        top = W.QHBoxLayout()
        top.addWidget(label("Output", "heading"))
        top.addStretch()
        self.open_button = button("Open Catalog", self.open_catalog, "Import an Object Studio components.json")
        self.mode = W.QComboBox()
        for name, value in (("Selection", "selected"), ("Window", "window"), ("Catalog", "catalog"),
                            ("Selected options", "options"), ("All observed options", "all_options")):
            self.mode.addItem(name, value)
        self.mode.setAccessibleName("Export scope")
        self.preview_button = button("Preview", self.prepare_export, "Preview code, JSON and destination changes")
        self.copy_button = button("Copy Code", self.copy_code)
        self.destination_button = button("Destination…", self.choose_export_destination, "Choose a folder and see file changes")
        self.write_button = button("Save Export", self.write_export, "Confirm and save the reviewed files", True)
        self.merge_button = button("Apply Merge", self.apply_merge, "Add the Live Capture observations to the catalog")
        self.discard_button = button("Discard", self.discard_merge, "Discard the pending Live Capture changes")
        for widget in (self.open_button, self.mode, self.preview_button, self.copy_button, self.destination_button,
                       self.write_button,
                       self.merge_button, self.discard_button):
            top.addWidget(widget)
        layout.addLayout(top)
        self.output = W.QTabWidget()
        self.code, self.json_preview, self.diff, self.log, self.validation = (editor() for _ in range(5))
        for widget, name in ((self.code, "Code"), (self.json_preview, "Catalog JSON"), (self.diff, "File Changes"),
                             (self.log, "Capture Log"), (self.validation, "Validation / Merge")):
            self.output.addTab(widget, name)
        self.code.setPlaceholderText("Select components to generate an export preview.")
        self.log.setPlaceholderText("Fixture launch and capture results appear here.")
        layout.addWidget(self.output, 1)
        return frame

    def apply_theme(self):
        theme = DARK if self.dark else LIGHT
        palette = G.QPalette()
        for role, color in ((G.QPalette.Window, "surface"), (G.QPalette.WindowText, "text"),
                            (G.QPalette.Base, "input"), (G.QPalette.AlternateBase, "hover"),
                            (G.QPalette.Text, "text"), (G.QPalette.Button, "surface"),
                            (G.QPalette.ButtonText, "text"), (G.QPalette.Highlight, "selection"),
                            (G.QPalette.HighlightedText, "text"), (G.QPalette.ToolTipBase, "surface"),
                            (G.QPalette.ToolTipText, "text")):
            palette.setColor(role, G.QColor(theme[color]))
        W.QApplication.instance().setPalette(palette)
        self.setStyleSheet(stylesheet(theme))
        self.map.theme = theme
        self.map.update()
        self.theme_button.setText("Light theme" if self.dark else "Dark theme")

    def toggle_theme(self):
        self.dark = not self.dark
        self.apply_theme()

    def notify(self, message, log=False):
        self.statusBar().showMessage(message)
        if log:
            self.log.appendPlainText(message)

    def report(self, message):
        self.notify(message, True)
        self.validation.setPlainText(message)
        self.output.setCurrentWidget(self.validation)

    def controls(self):
        busy = self.job is not None or self.pick_armed
        pending = self.live_pending is not None
        session = self.session is not None
        editing = not self.live and not pending
        self.progress.setVisible(busy)
        self.fixture.setEnabled(not busy and editing)
        self.launch.setEnabled(not busy and editing)
        self.window_choice.setEnabled(session and not self.pick_armed)
        self.show_button.setEnabled(session)
        for widget in (self.pick_button, self.scan_button):
            widget.setEnabled(session and not busy and editing)
        self.live_button.setEnabled(session and not pending and (not busy or self.live or self.pick_armed))
        self.live_button.setText("Stop Capture" if self.live else "Cancel Pick" if self.pick_armed else "Live Capture")
        self.alias.setEnabled(editing and self.active_record is not None)
        self.description.setEnabled(editing and self.active_record is not None)
        self.export_button.setEnabled(editing and bool(self.selected_records()))
        self.project_button.setEnabled(editing and bool(self.catalog.records))
        self.preview_button.setEnabled(editing and bool(self.catalog.records))
        self.open_button.setEnabled(editing and not busy)
        self.copy_button.setEnabled(editing and bool(self.code_payload))
        self.destination_button.setEnabled(editing and self.export_files is not None)
        self.write_button.setEnabled(editing and self.preview is not None)
        self.merge_button.setVisible(pending)
        self.discard_button.setVisible(pending)
        self.update_counts()

    def update_counts(self):
        count = len(self.catalog.records)
        selected = len(self.selected_records())
        conflicts = len(self.catalog.issues(self.catalog.records))
        self.counts.setText("{}  ·  {} records  ·  {} selected  ·  {} issues".format(
            self.source, count, selected, conflicts))

    def launch_fixture(self):
        try:
            if self.session is not None:
                self.session.close()
                self.session = None
            self.session = capture.FixtureSession(self.fixture.currentData())
            self.snapshots = {}
            self.source = "Awaiting real capture"
            self.window_choice.clear()
            self.window_choice.addItems(self.session.titles)
            self.notify("{} launched. Choose Scan Window or Pick Element.".format(TITLES[self.session.kind]), True)
            self.show_snapshot()
            self.rebuild()
        except (RuntimeError, OSError) as error:
            self.report(str(error))
        self.controls()

    def fixture_changed(self):
        if self.session is not None:
            self.session.close()
            self.session = None
        self.source = "Idle"
        self.snapshots = {}
        self.window_choice.clear()
        self.show_snapshot()
        self.rebuild()
        self.controls()

    def show_fixture(self):
        if self.session:
            try:
                if not capture.adapter().show_window(self.session, self.window_choice.currentText()):
                    self.notify("Open or focus this window from the selected fixture.")
            except Exception as error:
                self.report(str(error))

    def show_snapshot(self):
        snapshot = self.snapshots.get(self.window_choice.currentText())
        self.map.items = snapshot[0] if snapshot else []
        self.map.bounds = snapshot[2] if snapshot else None
        hint = "{} accessible observations · {}".format(len(snapshot[0]), snapshot[3]) if snapshot else "Accessible layout"
        self.map_hint.setText(hint)
        self.map.update()

    def scan_window(self):
        if self.session and not self.job and not self.live and not self.pick_armed and self.live_pending is None:
            self.run_scan(self.window_choice.currentText())

    def run_scan(self, title=None):
        self.job = ScanJob(self.session, title)
        self.job.signals.done.connect(self.scan_done)
        self.job.signals.failed.connect(self.scan_failed)
        self.notify("Reading fixture accessibility…")
        self.controls()
        C.QThreadPool.globalInstance().start(self.job)

    def scan_done(self, job, snapshots):
        if job is not self.job:
            return
        self.job = None
        if job.cancelled.is_set():
            self.controls()
            return
        for title, snapshot in snapshots:
            self.snapshots[title] = snapshot
            self.source = snapshot[3]
        self.show_snapshot()
        if self.pick_point is not None:
            point, self.pick_point = self.pick_point, None
            try:
                title, snapshot = snapshots[0]
                record = capture.pick(snapshot[0], point)
                # Preserve ambiguity from the full observation even for a one-element pick.
                matches = [row for row, _, _ in snapshot[0] if key(row) == key(record)]
                if len(matches) != 1:
                    raise ValueError("Multiple elements match this locator. Scan the window to inspect them.")
                self.catalog, _ = self.catalog.merge([record], record["fixture"], record["window"])
                self.rebuild()
                self.select_key(key(record))
                self.notify("Picked {}".format(record["label"] or record["role"]), True)
            except ValueError as error:
                self.report(str(error))
        else:
            catalog = self.live_catalog if self.live else self.catalog
            changes = []
            for title, (rows, coverage, bounds, source) in snapshots:
                records = [row for row, _, _ in rows]
                catalog, delta = catalog.merge(records, self.session.kind, title.split(" · ")[0], coverage)
                changes.extend(delta)
            if self.live:
                self.live_catalog = catalog
                if changes:
                    self.live_log.extend(changes)
                    self.notify("Live Capture · {} catalog observations changed".format(len(changes)), True)
                else:
                    self.notify("Live Capture · listening to the fixture")
            else:
                self.catalog = catalog
                self.rebuild()
                self.notify("Scan complete · {} observations".format(sum(len(s[0]) for _, s in snapshots)), True)
        self.controls()

    def scan_failed(self, job, message):
        if job is self.job:
            self.job = None
            self.pick_point = None
            if not job.cancelled.is_set():
                if self.live:
                    self.stop_live()
                self.source = "Blocked" if "BLOCKED" in message else "Scan error"
                self.report(message)
            self.controls()

    def arm_pick(self):
        if not self.session or self.job or self.live or self.pick_armed or self.live_pending is not None:
            return
        try:
            platform = capture.adapter()
            _, self.pick_foreground = platform.pick_scope(self.session)
            self.pick_pressed = platform.point()[1]
            self.pick_has_fixture = False
            self.pick_armed = True
            self.notify("Click an element in the fixture. Esc cancels.")
            self.pick_timer.start()
            self.controls()
        except Exception as error:
            self.report(str(error))

    def pick_tick(self):
        try:
            platform = capture.adapter()
            point, pressed = platform.point()
            title, foreground = platform.pick_scope(self.session)
            if title:
                self.pick_has_fixture = True
            elif self.pick_has_fixture or foreground != self.pick_foreground:
                self.cancel()
                return
            if pressed and not self.pick_pressed:
                title, _ = platform.pick_scope(self.session, point)
                self.pick_timer.stop()
                self.pick_armed = False
                if not title:
                    self.notify("Pick canceled · click was outside the fixture.", True)
                else:
                    self.window_choice.setCurrentText(title)
                    self.pick_point = point
                    self.run_scan(title)
                self.controls()
            self.pick_pressed = pressed
        except Exception as error:
            self.cancel()
            self.report(str(error))

    def toggle_live(self):
        if self.pick_armed:
            self.cancel()
        elif self.live:
            self.stop_live()
        elif self.session and not self.job and self.live_pending is None:
            self.live = True
            self.live_catalog = Catalog(self.catalog.records)
            self.live_log = []
            self.live_timer.start()
            self.live_tick()

    def live_tick(self):
        if self.live and self.job is None:
            self.run_scan()

    def stop_live(self):
        self.live = False
        self.live_timer.stop()
        if self.job:
            self.job.cancelled.set()
        if self.live_log:
            self.live_pending = self.live_catalog
            self.validation.setPlainText("\n".join("{} · {}".format(*entry) for entry in dict.fromkeys(self.live_log)))
            self.output.setCurrentWidget(self.validation)
            self.notify("Live Capture stopped · review the proposed merge", True)
        else:
            self.notify("Live Capture stopped · no changes to merge", True)
        self.controls()

    def apply_merge(self):
        if self.live_pending is not None:
            self.catalog = self.live_pending
            self.rebuild()
            self.discard_merge()
            self.notify("Live Capture merge applied", True)

    def discard_merge(self):
        self.live_pending = None
        self.live_catalog = None
        self.live_log = []
        self.controls()

    def cancel(self):
        if self.live:
            self.stop_live()
        elif self.job or self.pick_armed:
            if self.job:
                self.job.cancelled.set()
            self.pick_point = None
            self.pick_timer.stop()
            self.pick_armed = False
            self.notify("Capture canceled", True)
            self.controls()

    def toggle_repository(self):
        self.repository = not self.repository
        self.rebuild()

    def rebuild(self):
        selected = {key(record) for record in self.selected_records()}
        self.tree_title.setText("Repository" if self.repository else "Explorer")
        query = self.search.text().casefold()
        kind = self.fixture.currentData()
        scope = [record for record in self.catalog.records if self.repository or record["fixture"] == kind]
        role = self.role.currentData() or ""
        role_signals = self.role.blockSignals(True)
        self.role.clear()
        self.role.addItem("All roles", "")
        for name in sorted({record["role"] for record in scope}):
            self.role.addItem(name, name)
        self.role.setCurrentIndex(max(0, self.role.findData(role)))
        role = self.role.currentData()
        self.role.blockSignals(role_signals)
        tree_signals = self.tree.blockSignals(True)
        self.tree.clear()
        self.items = {}
        groups = {(): self.tree.invisibleRootItem()}

        def group(path, state=""):
            if path not in groups:
                node = W.QTreeWidgetItem(group(path[:-1]), [path[-1], state])
                node.setToolTip(0, path[-1])
                if state == "Not seen":
                    node.setToolTip(1, "Not yet discovered in the fixture accessibility tree")
                node.setFlags(node.flags() & ~C.Qt.ItemIsSelectable)
                groups[path] = node
            return groups[path]

        for record in sorted(scope, key=lambda row: (row["fixture"], row["window"], row["tab"], row["panel"],
                                                     row["label"].casefold(), row["role"])):
            if role and record["role"] != role:
                continue
            if query and query not in " ".join(record[field] for field in
                                               ("label", "alias", "role", "window", "tab", "panel")).casefold():
                continue
            path = (record["fixture"].capitalize(),) if self.repository else ()
            path += (record["window"],)
            path += tuple(part for part in (record["tab"], record["panel"]) if part)
            state = ("Ambiguous" if record.get("ambiguous") else record["availability"].capitalize())
            if state == "Observed" and record["properties"].get("enabled", {}).get("value") is False:
                state = "Disabled"
            name = record["label"] or "(unlabeled)"
            node = W.QTreeWidgetItem(group(path), ["{} · {}".format(name, record["role"]), state])
            node.setData(0, C.Qt.UserRole, len(self.items))
            node.setToolTip(0, "{} · {}\n{}".format(name, record["role"], record["alias"] or "alias required"))
            self.items[len(self.items)] = (node, record)
            if key(record) in selected and not record.get("ambiguous"):
                node.setSelected(True)
        if not query and not role and not self.repository and self.session:
            discovered = {record["tab"] for record in scope if record["window"] == "Settings Window"}
            for tab in FIXTURE_TABS[kind]:
                if tab not in discovered:
                    group(("Settings Window", tab), "Not seen")
        self.tree.expandAll()
        self.tree.blockSignals(tree_signals)
        self.selection_changed()

    def selected_records(self):
        if not hasattr(self, "tree"):
            return []
        return [self.items[index][1] for index in
                (item.data(0, C.Qt.UserRole) for item in self.tree.selectedItems()) if index in self.items]

    def select_key(self, identity):
        matches = [node for node, record in self.items.values() if key(record) == identity]
        if len(matches) == 1:
            self.tree.setCurrentItem(matches[0])
            self.tree.scrollToItem(matches[0])
        elif len(matches) > 1:
            self.report("Multiple rows share this locator.")
        else:
            self.notify("Clear the Explorer filters to reveal this component.")

    def selection_changed(self, *args):
        selection = self.selected_records()
        current = self.tree.currentItem()
        index = current.data(0, C.Qt.UserRole) if current and current.isSelected() else None
        record = self.items[index][1] if index in self.items else selection[0] if selection else None
        self.active_record = record
        if record and self.session and record["fixture"] == self.session.kind:
            title = record["window"] + " · " + capture.SUFFIX[self.session.kind]
            if title in self.snapshots:
                self.window_choice.setCurrentText(title)
        self.map.selection = {key(row) for row in selection}
        self.map.update()
        self.properties.clear()
        self.cells.clear()
        self.options.clear()
        self.alias.setText(record["alias"] if record else "")
        self.description.setText(record["description"] if record else "")
        self.locator.setPlainText(json.dumps(record["locator"], indent=2, ensure_ascii=False) if record else "")
        self.detail_title.setText("{} · {}".format(record["label"] or "Unlabeled", record["role"])
                                  if record else "Select a component")
        if record:
            props = record["properties"]
            fields = [("Visible label", record["label"]), ("Source", record["source"]),
                             ("State", record["availability"]), ("Locator",
                       "Ambiguous" if record.get("ambiguous") else "Unique in the observed scope")]
            if "options" in props and props["options"]["status"] == "supported":
                fields.append(("Options seen", str(len(props["options"]["value"]))))
            fields.extend((FIELD_NAMES.get(name, name.capitalize()), property_text(props[name]))
                          for name in DETAIL_FIELDS if name in props)
            for name, value in fields:
                item = W.QTreeWidgetItem(self.properties, [name, value])
                item.setToolTip(1, value)
            for name, value in props.items():
                source = value.get("source", "")
                if source and name in DETAIL_FIELDS:
                    matches = self.properties.findItems(FIELD_NAMES.get(name, name.capitalize()), C.Qt.MatchExactly, 0)
                    if matches:
                        matches[0].setToolTip(1, "{} · {}".format(property_text(value), source))
            for title in props.get("options", {}).get("value", []):
                item = W.QListWidgetItem(title)
                visible = props.get("visible_options", {}).get("value", [])
                item.setToolTip("Visible in the latest observation" if title in visible
                                else "Seen in an earlier or offscreen observation")
                self.options.addItem(item)
            if not self.options.count() and self.inspector.currentWidget() is self.options:
                self.inspector.setCurrentWidget(self.properties)
            for cell in props.get("cells", {}).get("value", []):
                row, column = cell.get("row"), cell.get("column")
                W.QTreeWidgetItem(self.cells, [str(row + 1) if isinstance(row, int) else "—",
                                               str(column + 1) if isinstance(column, int) else "—",
                                               cell["label"]])
        self.controls()

    def edit_record(self):
        if self.active_record is not None:
            self.active_record["alias"] = self.alias.text()
            self.active_record["description"] = self.description.text()
            self.update_counts()

    def open_catalog(self):
        path, _ = W.QFileDialog.getOpenFileName(self, "Open fixture catalog", "", "Catalog (components.json)")
        if path:
            try:
                self.catalog = Catalog.load(Path(path))
                self.repository = True
                self.rebuild()
                self.notify("Opened {} fixture records".format(len(self.catalog.records)), True)
            except (ValueError, OSError) as error:
                self.report(str(error))

    def prepare_project(self):
        self.prepare_export(project=True)

    def prepare_selected(self):
        self.prepare_export(mode_override="selected")

    def prepare_export(self, checked=False, project=False, mode_override=None):
        if self.live or self.live_pending is not None:
            return
        self.preview = None
        self.export_files = None
        self.code_payload = ""
        mode = "catalog" if project else mode_override or self.mode.currentData()
        records = self.export_records(mode)
        choices = []
        if mode in ("options", "all_options"):
            if self.active_record is None:
                self.report("Select a component with observed options.")
                return
            values = self.active_record["properties"].get("options", {}).get("value", [])
            if mode == "options":
                values = [item.text() for item in self.options.selectedItems()]
            if not values:
                self.report("Select one or more observed options in the Inspector.")
                return
            choices = [(self.active_record, values)]
        try:
            files = definitions(records, choices, project)
        except ValueError as error:
            self.report(str(error))
            self.controls()
            return
        self.code_payload = next(body.decode("utf-8") for file, body in files.items() if file.name == "components_lib.py")
        json_text = next(body.decode("utf-8") for file, body in files.items() if file.name == "components.json")
        self.code.setPlainText(self.code_payload)
        self.json_preview.setPlainText(json_text)
        self.diff.clear()
        self.export_files = files
        self.output.setCurrentWidget(self.code)
        self.notify("Review the code or catalog, then choose Destination to see file changes.")
        self.controls()

    def choose_export_destination(self):
        if self.export_files is None:
            return
        destination = W.QFileDialog.getExistingDirectory(self, "Choose export destination",
                                                        self.settings.value("export_path", str(Path.home())))
        if destination:
            self.settings.setValue("export_path", destination)
            try:
                self.preview = Preview(Path(destination), self.export_files)
                self.diff.setPlainText(self.preview.diff())
                self.output.setCurrentWidget(self.diff)
                self.notify("Review file changes, then choose Save Export.")
            except (ValueError, UnicodeError, OSError) as error:
                self.preview = None
                self.report(str(error))
        self.controls()

    def export_records(self, mode):
        if mode == "catalog":
            return self.catalog.records
        if mode == "window":
            if self.session:
                fixture, window = self.session.kind, self.window_choice.currentText().split(" · ")[0]
            elif self.active_record:
                fixture, window = self.active_record["fixture"], self.active_record["window"]
            else:
                return []
            return [record for record in self.catalog.records if record["fixture"] == fixture and record["window"] == window]
        if mode in ("options", "all_options"):
            return [self.active_record] if self.active_record else []
        return self.selected_records()

    def copy_code(self):
        W.QApplication.clipboard().setText(self.code_payload)
        self.notify("Code preview copied.")

    def write_export(self):
        if self.preview is None:
            return
        answer = W.QMessageBox.question(self, "Save export",
                                        "Write the reviewed files to {}?".format(self.preview.root))
        if answer != W.QMessageBox.Yes:
            return
        try:
            backups = self.preview.write()
            self.notify("Export saved · {} backups".format(len(backups)), True)
        except (ValueError, OSError) as error:
            self.report(str(error))
        self.preview = None
        self.controls()

    def closeEvent(self, event):
        self.pick_timer.stop()
        self.live_timer.stop()
        if self.job:
            self.job.cancelled.set()
        if self.session:
            self.session.close()
        self.settings.setValue("theme", "dark" if self.dark else "light")
        self.settings.setValue("columns", self.columns.saveState())
        self.settings.setValue("rows", self.rows.saveState())
        super().closeEvent(event)
