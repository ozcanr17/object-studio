from collections import Counter
import csv
import io
import json
from math import cos, tau
from pathlib import Path
import re
import sys
from threading import Event
from time import monotonic

from PyQt5 import QtCore as C, QtGui as G, QtWidgets as W
from PyQt5.QtSvg import QSvgRenderer

from . import capture
from .catalog import (COLORS, Catalog, FIXTURE_TABS, display_role, display_tab, generic_label, key,
                      naming_label, object_order, option_names, review_records,
                      scope_title, suggest_missing_names, valid_alias)
from .comparison import compare
from .colors import color_family
from .drafts import TYPES, catalog_targets, draft_types, technical_type
from .function_templates import (catalog_function_module, default_source, definitions, function_module,
                                 object_draft_key, render, source_for_object)
from .export import Preview
from .export_fields import CORE_FIELDS, field_inventory
from .field_picker import FieldPicker
from .fixture_registry import clicked_target
from .i18n import set_language, translate as tr_text
from .objects import (LARGE_LITERAL, catalog_document, check_script, load_objects, objects_file,
                      preview_catalog_save, project_name)
from .recognition import ScanReport, assess
from .typography import Typography
from .ui_text import CONFIDENCE, evidence_text
from .ui_text import CHANGES, FIELDS, REVIEW, ROLES, SOURCES, STATES, error_text, export_field_text, help_html, search_text


DARK = {
    "app": "#11171d", "surface": "#192229", "input": "#141c22", "border": "#303e48",
    "text": "#e8eff2", "muted": "#a6b6c1", "accent": "#68d5b6", "accent_text": "#092922",
    "hover": "#26363f", "selection": "#20413c", "warning": "#ffc986", "stripe": "#1d2830",
    "close_hover": "#71323d", "error": "#ff9aa4",
}
COLUMNS = ("Etiket", "Tür", "Pencere", "Sekme", "Grup", "Python adı", "Durum")
ALIAS_COLUMN = COLUMNS.index("Python adı")
ALIAS_HINT = "Python adını ayrıntılarda düzenlemek için çift tıklayın veya F2’ye basın."
ACTION_TITLES = {
    "read": "Oku", "text": "Yaz", "clear": "Sil", "click": "Tıkla", "select": "Seç",
    "check": "İşaretle", "uncheck": "Kaldır", "value": "Değer Ata",
    "increment": "Artır", "decrement": "Azalt", "check_value": "Kontrol", "open_tab": "Sekmeyi Aç",
    "expand": "Dalı Aç", "collapse": "Dalı Kapat",
}
ASSETS = Path(__file__).with_name("assets")
APP_ICON = ASSETS / "object-studio.svg"


def stylesheet(theme):
    return """
        QWidget {{ color:{text}; font-size:{font_size}px; }}
        QMainWindow, QDialog, QWidget#shell {{ background:{app}; }}
        QFrame#panel, QFrame#header, QStatusBar {{ background:{surface}; border:1px solid {border}; border-radius:9px; }}
        QLabel#brand {{ font-size:{title_size}px; font-weight:600; }}
        QLabel#dialogTitle {{ font-size:{heading_size}px; font-weight:600; }}
        QFrame#captionDivider {{ background:{border}; border:0; }}
        QFrame#dialogShell {{ background:{app}; border:1px solid {border}; border-radius:8px; }}
        QFrame#dialogFooter {{ background:{surface}; border-radius:6px; }}
        QWidget#filePicker {{ background:{app}; }}
        QLabel#heading {{ font-size:{heading_size}px; font-weight:700; }}
        QLabel#componentTitle {{ font-size:{component_size}px; font-weight:700; }}
        QLabel#muted {{ color:{muted}; }}
        QLabel#notice {{ color:{warning}; }}
        QLabel#aliasErrorTip {{ color:{text}; background:{surface}; border:1px solid {error};
                                border-radius:5px; padding:5px 8px; }}
        QFrame#empty {{ background:{input}; border:1px solid {border}; border-radius:7px; }}
        QLineEdit, QComboBox, QPlainTextEdit, QTextEdit, QTreeWidget, QListWidget, QTableWidget {{
            background:{input}; border:1px solid {border}; border-radius:6px;
            selection-background-color:{selection}; selection-color:{text};
        }}
        QTableWidget {{ background:{surface}; alternate-background-color:{stripe}; }}
        QTableWidget::item {{ padding:0 7px; border-bottom:1px solid {app}; }}
        QTableWidget::item:selected {{ background:{selection}; color:{text}; }}
        QTableWidget QHeaderView::section {{ background:{input}; padding:5px 7px;
            border-right:1px solid {border}; border-bottom:1px solid {border}; font-weight:600; }}
        QTextBrowser#help {{ border:0; background:{surface}; }}
        QLineEdit, QComboBox {{ padding:3px 8px; min-height:{control_height}px; }}
        QComboBox {{ padding-right:28px; }}
        /* List-box mode respects the visible row limit and uses a scrollbar. */
        QComboBox#inspectorChoice, QComboBox#exportObjectJump, QComboBox#objectTypeFilter {{ combobox-popup:0; }}
        QComboBox::drop-down {{ subcontrol-origin:padding; subcontrol-position:top right;
                               width:26px; border:none; background:transparent; }}
        QComboBox::down-arrow {{ image:url("{chevron}"); width:12px; height:12px; }}
        QLineEdit#alias {{ color:{text}; font-family:monospace; }}
        QLineEdit#alias:disabled {{ color:{muted}; }}
        QLineEdit#alias[editState="dirty"] {{ color:{warning}; }}
        QTreeWidget#navigation {{ background:{surface}; border:1px solid transparent; }}
        QTreeWidget#navigation:focus {{ border-color:{border}; }}
        QTreeWidget#navigation::item {{ min-height:{tree_height}px; padding:1px 3px; border:0; background:transparent; }}
        QTreeWidget#navigation::item:selected {{ background:{selection}; color:{text}; }}
        QTreeWidget#navigation QHeaderView::section {{ border-bottom:1px solid {border}; padding:4px 5px; }}
        QToolButton#inspectorAction {{ border:1px solid {border}; border-radius:5px; padding:2px 5px;
                                       min-height:{button_height}px; }}
        QComboBox QAbstractItemView, QMenu {{ background:{surface}; border:1px solid {border}; selection-background-color:{hover}; }}
        QMenu::item {{ padding:6px 18px; }}
        QPushButton {{ background:{surface}; border:1px solid {border}; border-radius:5px;
                       padding:2px 7px; min-height:{button_height}px; font-weight:600; }}
        QPushButton:hover, QToolButton:hover {{ background:{hover}; }}
        QPushButton#aliasIcon {{ padding:0; min-height:25px; }}
        QPushButton#captionButton, QPushButton#captionClose {{ background:transparent; border-radius:6px;
                                                               border:0; min-height:30px; padding:0; }}
        QPushButton#captionButton:hover {{ background:{hover}; }}
        QPushButton#captionClose:hover {{ background:{close_hover}; }}
        QPushButton#captionButton:focus, QPushButton#captionClose:focus {{ border:1px solid {accent}; }}
        QPushButton#captionButton:disabled {{ background:transparent; }}
        QPushButton#primary {{ background:{accent}; color:{accent_text}; border-color:{accent}; }}
        QPushButton#primary:hover {{ border-color:{text}; }}
        QPushButton#primary:disabled {{ background:{input}; color:{muted}; border-color:{border}; }}
        QPushButton:disabled, QLineEdit:disabled, QComboBox:disabled {{ color:{muted}; background:{input}; }}
        QPushButton:focus, QLineEdit:focus, QComboBox:focus, QTreeWidget:focus, QListWidget:focus {{ border:1px solid {accent}; }}
        QLineEdit#alias[editState="error"] {{ color:{error}; border-color:{error}; }}
        QHeaderView::section {{ background:{surface}; border:0; padding:5px; color:{muted}; }}
        QTreeView::item, QListView::item {{ padding:3px 2px; }}
        QTreeView::item:selected, QListView::item:selected {{ background:{selection}; color:{text}; }}
        QTabWidget::pane {{ border:1px solid {border}; background:{surface}; }}
        QTabWidget#workspace::pane, QTabWidget#exportSections::pane {{ border:0; background:{app}; }}
        QTabWidget#inspector::pane {{ border:0; background:{surface}; }}
        QTabBar::tab {{ background:{input}; color:{muted}; padding:4px 9px; margin-right:2px;
                       font-size:{tab_size}px; }}
        QTabWidget#workspace > QTabBar::tab {{ padding:3px 9px; }}
        QTabBar::tab:selected {{ background:{surface}; color:{text}; border-bottom:2px solid {accent}; }}
        QSplitter::handle {{ background:{app}; }}
        QScrollArea {{ border:0; }}
        QStatusBar::item {{ border:none; }}
        QLabel#actionFeedback {{ color:{text}; background:{selection}; padding:6px 8px; border-radius:6px; }}
        QLabel#actionFeedback[warning="true"] {{ color:{warning}; background:{input}; border:1px solid {border}; }}
        QToolTip {{ background:{surface}; color:{text}; border:1px solid {border}; padding:4px; }}
    """.format(**theme)


def label(text, name):
    widget = W.QLabel(text)
    widget.setObjectName(name)
    widget.setTextFormat(C.Qt.PlainText)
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


def caption_button(name, handler, close=False):
    control = button("", handler, name)
    control.setAutoDefault(False)
    control.setFocusPolicy(C.Qt.TabFocus)
    control.setAccessibleName(name)
    control.setObjectName("captionClose" if close else "captionButton")
    control.setFixedSize(34, 30)
    control.setIconSize(C.QSize(16, 16))
    return control


def material_icon(name, color):
    return tinted_icon(ASSETS / "material" / (name + ".svg"), color)


def tinted_icon(path, color):
    renderer = QSvgRenderer(str(path))
    pixmap = G.QPixmap(24, 24)
    pixmap.fill(C.Qt.transparent)
    painter = G.QPainter(pixmap)
    renderer.render(painter)
    painter.setCompositionMode(G.QPainter.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), G.QColor(color))
    painter.end()
    return G.QIcon(pixmap)


def property_text(cell):
    if cell["status"] != "supported":
        return tr_text(STATES.get(cell["status"], cell["status"]))
    item = cell.get("value")
    if isinstance(item, bool):
        return tr_text("Evet") if item else tr_text("Hayır")
    if isinstance(item, (list, dict)):
        return json.dumps(item, ensure_ascii=False)
    return str(item) if item != "" else tr_text("(boş metin)")


def check_states(record, field):
    if field == "enabled":
        return "Etkin", "Devre dışı"
    return {
        "tabitem": ("Sekme açık", "Sekme kapalı"),
        "toggle": ("Açık", "Kapalı"),
        "checkbox": ("İşaretli", "İşaretli değil"),
        "radio": ("Seçili", "Seçili değil"),
    }.get(record["role"], ("Evet", "Hayır"))


def check_value_text(record, field, observation):
    if observation is None:
        return tr_text("Okunamadı")
    value = observation.get("value")
    if isinstance(value, bool):
        yes, no = check_states(record, field)
        return tr_text(yes if value else no)
    if field == "validation_state" and isinstance(value, str) and value in VALIDATION_STATES:
        return tr_text(VALIDATION_STATES[value])
    if field == "selection" and value == []:
        return tr_text("Seçim yok")
    return property_text(observation)


APPLY_STATES = {"confirmed": "Doğrulandı", "pending": "Değişiklik bekliyor", "unconfirmed": "Henüz doğrulanmadı"}
VALIDATION_STATES = {"valid": "Geçerli taslak", "invalid": "Aralık dışında veya geçersiz",
                     "applied": "Uygulandı"}


def summary_alias(alias):
    if not valid_alias(alias):
        return tr_text("Geçerli bir Python adı girin. Örnek ad · ornek_dugme")
    return "{}\n{}".format(alias, tr_text(ALIAS_HINT))


def role_text(record):
    return technical_type(display_role(record))


class ObjectTypeFilter(W.QComboBox):
    def __init__(self):
        super().__init__(objectName="objectTypeFilter")
        self.setMaxVisibleItems(10)
        self.view().setVerticalScrollBarPolicy(C.Qt.ScrollBarAsNeeded)
        self.view().setVerticalScrollMode(W.QAbstractItemView.ScrollPerItem)

    def showPopup(self):
        super().showPopup()
        popup = self.view().window()
        if not self.view().isVisible():
            return
        anchor = self.mapToGlobal(C.QPoint(0, self.height()))
        available = self.window().windowHandle().screen().availableGeometry()
        # Qt can place the popup above the anchor to fit a long list.
        popup.resize(popup.width(), min(popup.height(), max(1, available.bottom() - anchor.y() + 1)))
        popup.move(popup.x(), anchor.y())


class DataItem(W.QTableWidgetItem):
    def __lt__(self, other):
        def parts(text):
            return [(0, int(part)) if part.isdecimal() else (1, part.casefold())
                    for part in re.split(r"([0-9]+)", text)]
        return parts(self.text()) < parts(other.text())


class NavigationDelegate(W.QStyledItemDelegate):
    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        if index.column() == 0 and option.state & W.QStyle.State_Selected and option.font.weight() < G.QFont.DemiBold:
            option.font.setWeight(G.QFont.DemiBold)
            option.fontMetrics = G.QFontMetrics(option.font)


class CaptionBar(W.QWidget):
    def __init__(self, window):
        super().__init__(window)
        self.offset = None

    def can_drag_at(self, point):
        widget = self.childAt(point)
        while widget is not None and widget is not self:
            if widget.property("noCaptionDrag"):
                return False
            widget = widget.parentWidget()
        return True

    def mouseDoubleClickEvent(self, event):
        window = self.window()
        if event.button() == C.Qt.LeftButton and self.can_drag_at(event.pos()) and isinstance(window, W.QMainWindow):
            window.toggle_maximized()
            event.accept()

    def mousePressEvent(self, event):
        if event.button() != C.Qt.LeftButton or not self.can_drag_at(event.pos()):
            return
        window = self.window()
        if window.windowHandle().startSystemMove():
            event.accept()
            return
        if window.isMaximized():
            window.showNormal()
            window.move(event.globalPos() - C.QPoint(window.width() // 2, 18))
        self.offset = event.globalPos() - window.frameGeometry().topLeft()
        event.accept()

    def mouseMoveEvent(self, event):
        if self.offset is not None and event.buttons() & C.Qt.LeftButton:
            self.window().move(event.globalPos() - self.offset)

    def mouseReleaseEvent(self, event):
        self.offset = None


class StudioDialog(W.QDialog):
    def __init__(self, parent, title):
        super().__init__(parent, C.Qt.Dialog | C.Qt.FramelessWindowHint)
        self.setWindowTitle(title)
        self.setMinimumWidth(390)
        root = W.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        shell = W.QFrame(objectName="dialogShell")
        root.addWidget(shell)
        outer = W.QVBoxLayout(shell)
        outer.setContentsMargins(1, 1, 1, 1)
        outer.setSpacing(0)
        bar = CaptionBar(self)
        heading = W.QHBoxLayout(bar)
        heading.setContentsMargins(15, 4, 4, 4)
        title_label = label(title, "dialogTitle")
        title_label.setAttribute(C.Qt.WA_TransparentForMouseEvents)
        heading.addWidget(title_label)
        heading.addStretch()
        close = caption_button(tr_text("Kapat"), self.reject, close=True)
        close.setIcon(tinted_icon(ASSETS / "chrome" / "close.svg", parent.palette().windowText().color()))
        heading.addWidget(close)
        outer.addWidget(bar)
        divider = W.QFrame(objectName="captionDivider")
        divider.setFixedHeight(1)
        outer.addWidget(divider)
        self.body = W.QWidget()
        self.content = W.QVBoxLayout(self.body)
        self.content.setContentsMargins(16, 14, 16, 16)
        self.content.setSpacing(12)
        outer.addWidget(self.body, 1)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        shape = G.QPainterPath()
        shape.addRoundedRect(C.QRectF(self.rect()), 8, 8)
        self.setMask(G.QRegion(shape.toFillPolygon().toPolygon()))


class StatusPulse(W.QWidget):
    def __init__(self):
        super().__init__()
        self.setAccessibleName(tr_text("İşlem sürüyor"))
        self.setToolTip(tr_text("İşlem sürüyor"))
        self.cycle = C.QVariantAnimation(self, startValue=0.0, endValue=1.0,
                                         duration=2700, loopCount=-1)
        self.cycle.valueChanged.connect(lambda value: self.update())
        self.color = G.QColor()

    def showEvent(self, event):
        super().showEvent(event)
        self.cycle.start()

    def hideEvent(self, event):
        self.cycle.stop()
        super().hideEvent(event)

    def paintEvent(self, event):
        painter = G.QPainter(self)
        painter.setRenderHint(G.QPainter.Antialiasing)
        painter.setPen(C.Qt.NoPen)
        phase = self.cycle.currentValue() or 0.0
        for i in range(3):
            color = G.QColor(self.color)
            color.setAlphaF(0.28 + 0.56 * (1 + cos(tau * (phase - 0.14 * i))) / 2)
            painter.setBrush(color)
            painter.drawEllipse(C.QPointF(self.width() / 2 + (i - 1) * 8, self.height() / 2), 2, 2)


class ScanSignals(C.QObject):
    done = C.pyqtSignal(object, object)
    failed = C.pyqtSignal(object, str)


class ValueCheck(C.QRunnable):
    def __init__(self, session, record, field, expected, seconds):
        super().__init__()
        self.session, self.record, self.field = session, record, field
        self.expected, self.seconds = expected, seconds
        self.cancelled = Event()
        self.signals = ScanSignals()

    def run(self):
        title = self.record["window"] + " · " + capture.SUFFIX[self.session.kind]
        try:
            snapshot = capture.wait_for_property(self.session, title, self.record, self.field, self.expected,
                                                 self.seconds, self.cancelled)
        except capture.PropertyCheckTimeout as error:
            result = False, error.observation
        except Exception as error:
            if not self.cancelled.is_set():
                self.signals.failed.emit(self, str(error))
            return
        else:
            result = True, capture.snapshot_observation(snapshot, self.record, self.field, self.expected)
        if not self.cancelled.is_set():
            self.signals.done.emit(self, result)


class ActionEditor(W.QPlainTextEdit):
    submitted = C.pyqtSignal()

    def keyPressEvent(self, event):
        if event.key() in (C.Qt.Key_Return, C.Qt.Key_Enter):
            if event.modifiers() & C.Qt.ShiftModifier:
                self.insertPlainText("\n")
            else:
                self.submitted.emit()
            event.accept()
        else:
            super().keyPressEvent(event)


class Highlight(W.QWidget):
    def __init__(self, parent):
        super().__init__(parent, C.Qt.Tool | C.Qt.FramelessWindowHint | C.Qt.WindowStaysOnTopHint
                         | C.Qt.WindowTransparentForInput | C.Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(C.Qt.WA_TranslucentBackground)
        self.setAttribute(C.Qt.WA_ShowWithoutActivating)
        self.timer = C.QTimer(self, singleShot=True, interval=1000)
        self.timer.timeout.connect(self.hide)

    def show_bounds(self, bounds, platform):
        self.hide()
        x, y, width, height = bounds
        if sys.platform == "win32":
            self.show()
            platform.position_highlight(int(self.winId()), x, y, width, height)
        else:
            screen = W.QApplication.screenAt(C.QPoint(x, y)) or W.QApplication.primaryScreen()
            scale = screen.devicePixelRatio()
            origin = screen.geometry().topLeft()
            self.setGeometry(round(origin.x() + (x - origin.x()) / scale),
                             round(origin.y() + (y - origin.y()) / scale),
                             max(1, round(width / scale)), max(1, round(height / scale)))
            self.show()
        self.timer.start()

    def paintEvent(self, event):
        painter = G.QPainter(self)
        painter.setPen(G.QPen(G.QColor("#272009"), 5))
        painter.drawRect(self.rect().adjusted(2, 2, -3, -3))
        painter.setPen(G.QPen(G.QColor("#ffdb39"), 3))
        painter.drawRect(self.rect().adjusted(2, 2, -3, -3))


class InspectorHeading(W.QWidget):
    def __init__(self, title):
        super().__init__()
        self.title = title
        self.tools = []
        self.rows = W.QVBoxLayout(self)
        self.rows.setContentsMargins(0, 0, 0, 0)
        self.rows.setSpacing(6)
        self.arrangement = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.arrange()

    def arrange(self):
        spacing = 8
        visible = [tool for tool in self.tools if not tool.isHidden()]
        widths = [tool.sizeHint().width() for tool in visible]
        inline = self.title.sizeHint().width() + sum(widths) + spacing * len(visible) <= self.width()
        groups = [[]]
        used = 0
        for tool, width in zip(visible, widths):
            if used and used + spacing + width > self.width():
                groups.append([])
                used = 0
            groups[-1].append(tool)
            used = used + spacing + width if used else width
        arrangement = inline, groups
        if self.arrangement == arrangement:
            return
        self.arrangement = arrangement
        while self.rows.count():
            item = self.rows.takeAt(0)
            row = item.layout()
            if row is not None:
                while row.count():
                    row.takeAt(0)
        if not inline:
            self.rows.addWidget(self.title)
        for group in groups:
            if not inline and not group:
                continue
            row = W.QHBoxLayout()
            row.setSpacing(spacing)
            self.rows.addLayout(row)
            if inline:
                row.addWidget(self.title, 1)
            else:
                row.addStretch(1)
            for tool in group:
                row.addWidget(tool)


class TargetJob(C.QRunnable):
    def __init__(self, point, session, live):
        super().__init__()
        self.point = point
        self.session = session
        self.live = live
        self.action = None
        self.cancelled = Event()
        self.signals = ScanSignals()

    def run(self):
        try:
            target = clicked_target(self.point, self.session)
        except Exception as error:
            self.signals.failed.emit(self, str(error))
        else:
            self.signals.done.emit(self, target)


class ScanJob(C.QRunnable):
    def __init__(self, session, title, action=None, live_scope=None, check_prompt=False):
        super().__init__()
        self.session = session
        self.title = title
        self.action = action
        self.live_scope = live_scope
        self.check_prompt = check_prompt
        self.applied = False
        self.fixture_highlight = False
        self.cancelled = Event()
        self.signals = ScanSignals()

    def run(self):
        try:
            started = monotonic()
            if self.action:
                record, action, value = self.action
                if action == "highlight":
                    if (self.session.kind in ("qt", "javafx") and self.session.action_path
                            and not getattr(self.session, "preloader", False)):
                        result = capture.reveal_in_fixture(self.session, self.title, record, value, self.cancelled)
                        self.fixture_highlight = True
                    else:
                        if getattr(self.session, "preloader", False) and not capture.focus_fixture(
                                self.session, self.title, self.cancelled):
                            raise RuntimeError(tr_text("Pencere öne getirilemedi."))
                        result = capture.highlight_snapshot(self.session, self.title, record, self.cancelled)
                elif action == "navigate":
                    capture.open_fixture_tab(self.session, record["window"], value, self.cancelled)
                    result = None
                else:
                    result = capture.perform_action(self.session, record, action, value, self.cancelled)
                if action in ("read", "highlight"):
                    self.signals.done.emit(self, [(self.title, result)])
                    return
                self.applied = True
            titles = [self.title] if self.title else list(capture.session_windows(self.session, self.cancelled))
            if self.live_scope is not None:
                titles = [title for title in self.live_scope if title in titles]
            snapshots = []
            for title in titles:
                try:
                    snapshot = capture.scan(self.session, title, self.cancelled)
                except (RuntimeError, OSError):
                    if self.live_scope is None or self.cancelled.is_set() or title in capture.session_windows(self.session, self.cancelled):
                        raise
                else:
                    snapshots.append((title, snapshot))
            if not snapshots:
                raise RuntimeError(tr_text("Açık bir pencere bulunamadı."))
            self.scan_seconds = monotonic() - started
            self.signals.done.emit(self, snapshots)
        except Exception as error:
            self.signals.failed.emit(self, str(error))


class Studio(W.QMainWindow):
    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings if settings is not None else C.QSettings()
        self.setWindowFlag(C.Qt.FramelessWindowHint)
        self.setWindowTitle("Object Studio")
        self.setWindowIcon(G.QIcon(str(APP_ICON)))
        self.resize(1280, 720)
        self.setMinimumSize(960, 570)
        self.catalog = Catalog()
        self.template_choices = {}
        self.template_edits = {}
        self.editing_template = False
        self.editing_template_object = None
        self.template_focus = None
        self.reference_catalog = None
        self.reference_name = ""
        self.comparison = None
        self.session = None
        self.pick_live = False
        self.active_title = None
        self.job = None
        self.value_check = None
        self.feedback_timer = C.QTimer(self, singleShot=True, interval=5000, timerType=C.Qt.PreciseTimer)
        self.feedback_timer.timeout.connect(self.clear_action_feedback)
        self.export_notice_timer = C.QTimer(self, singleShot=True, interval=5000, timerType=C.Qt.PreciseTimer)
        self.export_notice_timer.timeout.connect(self.update_export_status)
        self.live = False
        self.live_log = []
        self.pick_armed = False
        self.pick_point = None
        self.active_record = None
        self.alias_drafts = {}
        self.alias_error_timer = C.QTimer(self, singleShot=True, interval=1400)
        self.alias_error_timer.timeout.connect(self.clear_alias_error)
        self.highlight = Highlight(self)
        self.source = "Pencere seçilmedi"
        self.preview = None
        self.export_files = None
        self.export_field_selection = None
        self.opened_catalog = None
        self.export_findings = []
        self.ambiguous_rows = set()
        self.export_counts = None
        self.saved_objects_path = None
        self.code_payload = ""
        self.items = []
        self.open_tabs = {}
        self.live_seen = set()
        self.scan_report = ScanReport()
        self.typography = Typography()
        self.font_family, self.font_style = self.typography.resolve(
            self.settings.value("font_family", "Noto Sans"), self.settings.value("font_style", "Regular"))
        self.font_size = max(9, min(18, self.settings.value("font_points", 12, type=int)))
        self.highlight_ms = max(200, min(10000, self.settings.value("highlight_ms", 1000, type=int)))

        self.language = "en" if self.settings.value("language", "tr") == "en" else "tr"
        self.apply_language()
        self.build_workspace()
        self.statusBar().setSizeGripEnabled(True)
        self.statusBar().setMinimumHeight(30)
        self.status_notice_timer = C.QTimer(self, singleShot=True, interval=5000, timerType=C.Qt.PreciseTimer)
        self.status_notice_timer.timeout.connect(self.statusBar().clearMessage)
        self.status_activity = W.QStackedWidget()
        self.status_activity.setFixedSize(32, 12)
        self.status_activity.addWidget(W.QWidget())
        self.progress = StatusPulse()
        self.status_activity.addWidget(self.progress)
        self.statusBar().addPermanentWidget(self.status_activity)
        self.source_label = label("", "muted")
        self.statusBar().addPermanentWidget(self.source_label)

        self.live_timer = C.QTimer(self, interval=1100)
        self.live_timer.timeout.connect(self.live_tick)
        self.pick_timer = C.QTimer(self, interval=15, timerType=C.Qt.PreciseTimer)
        self.pick_timer.timeout.connect(self.pick_tick)
        self.target_timer = C.QTimer(self, interval=1200)
        self.target_timer.timeout.connect(self.check_target)
        for keys, action in [("Ctrl+1", self.arm_pick),
                             ("Ctrl+2", self.toggle_live), ("Esc", self.cancel),
                             ("Ctrl+F", self.focus_search), ("Ctrl+E", self.prepare_selected),
                             ("F1", self.show_help)]:
            W.QShortcut(G.QKeySequence(keys), self, activated=action)
        state = self.settings.value("table_columns")
        if state:
            self.table.horizontalHeader().restoreState(state)
        self.apply_theme()
        self.target_timer.start()
        self.rebuild()
        W.QApplication.instance().installEventFilter(self)
        self.notify(tr_text("Canlı Tarama veya Tıklayarak Seç ile başlayın, ardından pencereye tıklayın."))

    def build_workspace(self):
        shell = W.QWidget(objectName="shell")
        self.capture_toolbar = None
        self.setCentralWidget(shell)
        layer = W.QVBoxLayout(shell)
        layer.setContentsMargins(16, 8, 16, 8)
        layer.setSpacing(8)
        self.header = self.build_header()
        layer.addWidget(self.header)
        self.capture_overflow = W.QWidget()
        self.capture_overflow_layout = W.QHBoxLayout(self.capture_overflow)
        self.capture_overflow_layout.setContentsMargins(0, 0, 0, 0)
        self.capture_overflow_layout.addStretch()
        layer.addWidget(self.capture_overflow)
        self.capture_toolbar = self.build_capture_toolbar()
        self.capture_overflow_layout.insertWidget(0, self.capture_toolbar)
        self.pages = W.QTabWidget(objectName="workspace")
        self.components_page = self.build_components()
        self.export_page = W.QTabWidget(objectName="exportSections")
        self.catalog_page = self.build_output()
        self.templates_page = self.build_templates()
        self.export_page.addTab(self.catalog_page, tr_text("Nesne kataloğu"))
        self.export_page.addTab(self.templates_page, tr_text("Fonksiyon Taslakları"))
        self.history_page = self.build_history()
        self.help_page = self.build_help()
        for page, name in ((self.components_page, tr_text("Nesneler")), (self.export_page, tr_text("Dışa Aktar")),
                           (self.history_page, tr_text("İşlem Geçmişi")), (self.help_page, tr_text("Yardım"))):
            self.pages.addTab(page, name)
        self.pages.currentChanged.connect(self.refresh_templates)
        self.export_page.currentChanged.connect(self.refresh_templates)
        layer.addWidget(self.pages, 1)
        self.header_title.setFocus(C.Qt.OtherFocusReason)
        self.arrange_capture_toolbar()

    def build_header(self):
        bar = CaptionBar(self)
        heading = W.QHBoxLayout(bar)
        heading.setContentsMargins(0, 0, 0, 0)
        heading.setSpacing(4)
        self.header_brand = W.QWidget()
        self.header_brand.setAttribute(C.Qt.WA_TransparentForMouseEvents)
        brand = W.QHBoxLayout(self.header_brand)
        brand.setContentsMargins(0, 0, 0, 0)
        brand.setSpacing(6)
        logo = W.QLabel()
        logo.setAttribute(C.Qt.WA_TransparentForMouseEvents)
        logo.setPixmap(self.windowIcon().pixmap(23, 23))
        brand.addWidget(logo, alignment=C.Qt.AlignVCenter)
        self.header_title = label("Object Studio", "brand")
        self.header_title.setFocusPolicy(C.Qt.ClickFocus)
        self.header_title.setAttribute(C.Qt.WA_TransparentForMouseEvents)
        brand.addWidget(self.header_title)
        heading.addWidget(self.header_brand)
        self.header_inline = W.QHBoxLayout()
        self.header_inline.setContentsMargins(12, 0, 0, 0)
        heading.addLayout(self.header_inline)
        heading.addStretch()
        self.header_actions = W.QWidget()
        self.header_actions.setProperty("noCaptionDrag", True)
        actions = W.QHBoxLayout(self.header_actions)
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(4)
        heading.addWidget(self.header_actions)
        self.open_button = caption_button(tr_text("Katalog Aç · Ctrl+O"), self.open_catalog)
        self.save_catalog_button = button(tr_text("Kataloğu Kaydet"), self.save_catalog)
        self.settings_button = caption_button(tr_text("Görünüm Ayarları"), self.show_settings)
        for control in (self.open_button, self.save_catalog_button, self.settings_button):
            actions.addWidget(control)
        actions.addSpacing(4)
        divider = W.QFrame(objectName="captionDivider")
        divider.setFixedSize(1, 19)
        actions.addWidget(divider, alignment=C.Qt.AlignVCenter)
        actions.addSpacing(4)
        W.QShortcut(G.QKeySequence(G.QKeySequence.Open), bar, activated=self.open_button.click)
        W.QShortcut(G.QKeySequence(G.QKeySequence.Save), bar, activated=self.save_catalog_button.click)
        self.caption_controls = {}
        for icon, action, purpose in (("minimize", self.showMinimized, tr_text("Küçült")),
                                       ("maximize", self.toggle_maximized, tr_text("Büyüt")),
                                       ("close", self.close, tr_text("Kapat"))):
            control = caption_button(purpose, action, close=icon == "close")
            actions.addWidget(control)
            self.caption_controls[icon] = control
        return bar

    def toggle_maximized(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_window_shape()
        if getattr(self, "capture_toolbar", None) is not None:
            self.arrange_capture_toolbar()

    def arrange_capture_toolbar(self):
        needed = (self.header_brand.sizeHint().width() + self.capture_toolbar.sizeHint().width()
                  + self.header_actions.sizeHint().width() + 40)
        margins = self.centralWidget().layout().contentsMargins()
        inline = self.width() - margins.left() - margins.right() >= needed
        target = self.header_inline if inline else self.capture_overflow_layout
        if target.indexOf(self.capture_toolbar) < 0:
            target.insertWidget(0, self.capture_toolbar)
            self.capture_toolbar.show()
        self.capture_overflow.setVisible(not inline)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == C.QEvent.WindowStateChange:
            self.update_window_shape()
            if hasattr(self, "caption_controls"):
                self.update_caption_icons(DARK)

    def update_caption_icons(self, theme):
        for name, control in self.caption_controls.items():
            icon = "restore" if name == "maximize" and self.isMaximized() else name
            control.setIcon(tinted_icon(ASSETS / "chrome" / (icon + ".svg"), theme["text"]))
            if name == "maximize":
                purpose = tr_text("Geri Yükle") if icon == "restore" else tr_text("Büyüt")
                control.setAccessibleName(purpose)
                control.setToolTip(purpose)

    def update_window_shape(self):
        if self.isMaximized() or self.isFullScreen():
            self.clearMask()
        else:
            shape = G.QPainterPath()
            shape.addRoundedRect(C.QRectF(self.rect()), 7, 7)
            self.setMask(G.QRegion(shape.toFillPolygon().toPolygon()))

    def nativeEvent(self, event_type, message):
        if sys.platform == "win32" and not self.isMaximized() and not self.isFullScreen():
            from ctypes import wintypes
            native = wintypes.MSG.from_address(int(message))
            if native.message == 0x84:  # WM_NCHITTEST
                point = self.mapFromGlobal(G.QCursor.pos())
                x, y = point.x(), point.y()
                edge = 5
                left, right = x < edge, x >= self.width() - edge
                top, bottom = y < edge, y >= self.height() - edge
                hit = {(True, False, False, False): 10, (False, True, False, False): 11,
                       (False, False, True, False): 12, (True, False, True, False): 13,
                       (False, True, True, False): 14, (False, False, False, True): 15,
                       (True, False, False, True): 16, (False, True, False, True): 17}.get((left, right, top, bottom))
                if hit is not None:
                    return True, hit
        return super().nativeEvent(event_type, message)

    def build_capture_toolbar(self):
        toolbar = W.QWidget()
        toolbar.setProperty("noCaptionDrag", True)
        capture_bar = W.QHBoxLayout(toolbar)
        capture_bar.setContentsMargins(0, 0, 0, 0)
        capture_bar.setSpacing(8)
        self.live_button = button(tr_text("Canlı Tarama"), self.toggle_live,
                                  tr_text("Canlı taramayı başlatmak için pencereye tıklayın. Ctrl+2"), True)
        capture_bar.addWidget(self.live_button)

        self.pick_button = button(tr_text("Tıklayarak Seç"), self.arm_pick,
                                  tr_text("Açık hedefte tıkladığınız nesneyi kataloğa ekleyin veya seçin. Ctrl+1"))
        capture_bar.addWidget(self.pick_button)
        capture_bar.addSpacing(6)
        self.target_name = label("", "muted")
        self.target_name.setAccessibleName(tr_text("Hedef pencere"))
        self.target_name.setMinimumWidth(0)
        capture_bar.addWidget(self.target_name)
        return toolbar

    def build_components(self):
        frame = W.QWidget()
        layout = W.QVBoxLayout(frame)
        layout.setContentsMargins(0, 5, 0, 0)
        layout.setSpacing(10)

        explorer, browse = panel()
        explorer.setMinimumWidth(265)
        self.search = W.QLineEdit(placeholderText=tr_text("Etiket, değer veya Python adı"))
        self.search.setAccessibleName(tr_text("Nesneleri ara"))
        self.search.setToolTip(tr_text("Etiket, tür, Python adı ve pencere kapsamına göre arayın. Ctrl+F"))
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.rebuild)
        self.role = ObjectTypeFilter()
        self.role.setAccessibleName(tr_text("Nesne türü"))
        self.role.setToolTip(tr_text("Yalnızca seçtiğiniz türdeki nesneleri gösterin."))
        self.role.currentIndexChanged.connect(self.rebuild)
        self.flat_view = False
        self.repository_button = W.QCheckBox(tr_text("Tüm hedefleri göster"))
        self.repository_button.setToolTip(tr_text("Katalogdaki tüm uygulamaların nesnelerini listeleyin."))
        self.repository_button.toggled.connect(self.rebuild)
        browse.addWidget(self.search)
        type_row = W.QHBoxLayout()
        type_row.setSpacing(5)
        type_row.addWidget(self.role, 1)
        self.collapse_button = self.alias_icon(tr_text("Tüm dalları daralt"), lambda: self.expand_tree(False))
        self.expand_button = self.alias_icon(tr_text("Tüm dalları genişlet"), lambda: self.expand_tree(True))
        type_row.addWidget(self.collapse_button)
        type_row.addWidget(self.expand_button)
        browse.addLayout(type_row)

        self.navigation = W.QTreeWidget(objectName="navigation")
        self.navigation.setItemDelegate(NavigationDelegate(self.navigation))
        self.navigation.setAccessibleName(tr_text("Pencere, sekme ve nesne ağacı"))
        self.navigation.setHeaderLabels([tr_text("Nesne"), tr_text("Tür")])
        self.navigation.header().setSectionResizeMode(0, W.QHeaderView.Stretch)
        self.navigation.header().setSectionResizeMode(1, W.QHeaderView.ResizeToContents)
        self.navigation.header().setStretchLastSection(False)
        self.navigation.setSelectionMode(W.QAbstractItemView.ExtendedSelection)
        self.navigation.setSelectionBehavior(W.QAbstractItemView.SelectRows)
        self.navigation.setUniformRowHeights(True)
        self.navigation.setIndentation(13)
        self.navigation.itemSelectionChanged.connect(self.navigation_selected)
        self.navigation.setContextMenuPolicy(C.Qt.CustomContextMenu)
        self.navigation.customContextMenuRequested.connect(self.scope_menu)
        W.QShortcut(G.QKeySequence("F2"), self.navigation,
                    context=C.Qt.WidgetWithChildrenShortcut, activated=self.focus_alias)
        self.nav_items = {}
        self.expand_all_default = None
        self.tree_overrides = {}
        self.navigation.itemExpanded.connect(lambda item: self.remember_tree_branch(item, True))
        self.navigation.itemCollapsed.connect(lambda item: self.remember_tree_branch(item, False))

        self.table = W.QTableWidget(0, len(COLUMNS))
        self.table.setAccessibleName(tr_text("Nesne tablosu"))
        self.table.setHorizontalHeaderLabels([tr_text(column) for column in COLUMNS])
        self.table.setSelectionMode(W.QAbstractItemView.ExtendedSelection)
        self.table.setSelectionBehavior(W.QAbstractItemView.SelectRows)
        self.table.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(31)
        headers = self.table.horizontalHeader()
        headers.setMinimumSectionSize(88)
        headers.setSectionResizeMode(W.QHeaderView.Interactive)
        for column, width in enumerate([171, 121, 130, 120, 90, 270, 109]):
            self.table.setColumnWidth(column, width)
        headers.setSectionResizeMode(ALIAS_COLUMN, W.QHeaderView.Stretch)
        for column, hint in enumerate([
            tr_text("Uygulamanın bildirdiği özgün etiket"), tr_text("Nesnenin türü"), tr_text("Nesnenin bulunduğu pencere"),
            tr_text("Pencerenin içindeki sekme"), tr_text("Sekme içindeki grup"), tr_text(ALIAS_HINT), tr_text("Son gözlemdeki erişilebilirlik durumu"),
        ]):
            self.table.horizontalHeaderItem(column).setToolTip(hint)
        self.table.setSortingEnabled(True)
        self.table.sortItems(-1, C.Qt.AscendingOrder)
        self.table.itemSelectionChanged.connect(self.selection_changed)
        self.table.currentCellChanged.connect(self.selection_changed)
        self.table.cellDoubleClicked.connect(self.show_row_details)
        W.QShortcut(G.QKeySequence("F2"), self.table, activated=self.focus_alias)

        self.empty = W.QFrame(objectName="empty")
        empty_layout = W.QVBoxLayout(self.empty)
        empty_layout.setAlignment(C.Qt.AlignCenter)
        self.empty_title = label("", "heading")
        self.empty_message = label("", "muted")
        self.empty_message.setWordWrap(True)
        for widget in (self.empty_title, self.empty_message):
            widget.setAlignment(C.Qt.AlignCenter)
            widget.setMaximumWidth(440)
            empty_layout.addWidget(widget)
        self.list_view = W.QStackedWidget()
        self.list_view.addWidget(self.navigation)
        self.list_view.addWidget(self.table)
        self.list_view.addWidget(self.empty)
        browse.addWidget(self.list_view, 1)
        browse.addWidget(self.repository_button, 0, C.Qt.AlignLeft)
        navigation_footer = W.QHBoxLayout()
        self.order_button = button(tr_text("Ekran Sırası"), self.reset_order, tr_text("Tabloyu ekran sırasına döndür."))
        self.order_button.hide()
        self.view_button = button(tr_text("Tablo Görünümü"), self.switch_component_view,
                                  tr_text("Nesneleri sekmelere göre ağaçta veya tek tabloda gösterin."))
        navigation_footer.addWidget(self.view_button)
        navigation_footer.addStretch()
        navigation_footer.addWidget(self.order_button)
        browse.addLayout(navigation_footer)

        self.columns = W.QSplitter(C.Qt.Horizontal)
        self.columns.setChildrenCollapsible(False)
        self.columns.addWidget(explorer)
        self.details = self.build_details()
        self.columns.addWidget(self.details)
        self.columns.setStretchFactor(0, 1)
        self.columns.setStretchFactor(1, 1)
        self.restore_split()
        self.columns.splitterMoved.connect(self.save_split)
        layout.addWidget(self.columns, 1)

        footer = W.QHBoxLayout()
        self.table_summary = label("", "muted")
        footer.addWidget(self.table_summary, 1)
        self.report_button = button(tr_text("Tarama Raporu"), self.show_scan_report,
                                    tr_text("Son taramadaki nesneleri ve tanıma dayanaklarını inceleyin."))
        footer.addWidget(self.report_button)
        self.review_button = button("", lambda: self.show_review(self.findings),
                                    tr_text("Tüm katalogdaki uyarıları inceleyin."))
        footer.addWidget(self.review_button)
        self.tab_summary = label("", "muted")
        footer.addWidget(self.tab_summary)
        self.details_button = button(tr_text("Ayrıntıları Gizle"), self.toggle_details,
                                     tr_text("Seçili nesnenin özelliklerini, seçeneklerini ve teknik seçicisini açın."))
        self.export_button = button(tr_text("Dışa Aktar…"), self.prepare_selected,
                                    tr_text("Seçili nesnelerin veya tüm kataloğun veri dosyasını önizleyin. Ctrl+E"), True)
        footer.addWidget(self.details_button)
        footer.addWidget(self.export_button)
        layout.addLayout(footer)
        return frame

    def build_details(self):
        frame, layout = panel()
        frame.setMinimumWidth(290)
        layout.setContentsMargins(19, 16, 19, 14)
        self.breadcrumb = label("", "muted")
        self.breadcrumb.setWordWrap(True)
        layout.addWidget(self.breadcrumb)
        self.detail_title = label(tr_text("Bir nesne seçin"), "componentTitle")
        self.detail_title.setWordWrap(True)
        self.action_header = InspectorHeading(self.detail_title)
        self.action_tools = {}
        for action, title in ACTION_TITLES.items():
            tool = W.QToolButton(self.action_header, objectName="inspectorAction")
            tool.setText(tr_text(title))
            tool.setToolTip(tr_text(title) + tr_text(" · seçili nesneyi"))
            tool.setToolButtonStyle(C.Qt.ToolButtonTextBesideIcon)
            tool.setIconSize(C.QSize(16, 16))
            tool.clicked.connect(lambda checked, name=action: self.choose_action(name))
            tool.hide()
            self.action_tools[action] = tool
            self.action_header.tools.append(tool)
        layout.addWidget(self.action_header)
        self.detail_status = label("", "muted")
        self.detail_status.setWordWrap(True)
        layout.addWidget(self.detail_status)
        self.alias = W.QLineEdit(placeholderText=tr_text("Python adı"), objectName="alias")
        self.alias.setAccessibleName(tr_text("Python adı"))
        self.alias.setToolTip(tr_text("Nesnenin katalogdaki Python adı. Enter ile kaydedin, Esc ile vazgeçin."))
        self.alias.textEdited.connect(self.edit_alias_draft)
        self.alias.returnPressed.connect(self.apply_alias)
        self.alias.installEventFilter(self)
        self.alias_error_tip = label("", "aliasErrorTip")
        self.alias_error_tip.setParent(frame)
        self.alias_error_tip.setWordWrap(True)
        self.alias_error_tip.setAttribute(C.Qt.WA_TransparentForMouseEvents)
        self.alias_error_tip.hide()
        alias_row = W.QHBoxLayout()
        alias_row.addWidget(self.alias, 1)
        self.copy_alias_button = self.alias_icon(tr_text("Kaydedilen Python adını kopyala"), self.copy_alias)
        self.apply_alias_button = self.alias_icon(tr_text("Python adını kaydet · Enter"), self.apply_alias)
        self.discard_alias_button = self.alias_icon(tr_text("Değişiklikten vazgeç · Esc"), self.discard_alias)
        for control in (self.copy_alias_button, self.apply_alias_button, self.discard_alias_button):
            alias_row.addWidget(control)
        self.reveal_button = button(tr_text("Göster"), self.reveal_window,
                                    tr_text("İlgili sekmeyi açın ve nesneyi sarı çerçeveyle gösterin."))
        alias_row.addWidget(self.reveal_button)
        self.suggest_name_button = button(tr_text("Ad Öner"), self.suggest_names,
                                          tr_text("Eksik adları nesnenin bağlamından önerin."))
        alias_row.addWidget(self.suggest_name_button)
        self.rename_scope_button = button(tr_text("Katalog adını değiştir…"), self.rename_selected_scope,
                                          tr_text("Pencere veya sekme adını ve bağlı otomatik Python adlarını güncelleyin."))
        self.rename_scope_button.hide()
        alias_row.addWidget(self.rename_scope_button)
        layout.addLayout(alias_row)
        self.action_panel = W.QWidget()
        action_row = W.QHBoxLayout(self.action_panel)
        action_row.setContentsMargins(0, 3, 0, 3)
        self.action_hint = label("", "muted")
        action_row.addWidget(self.action_hint)
        self.action_text = ActionEditor(placeholderText=tr_text("Yeni metin"))
        self.action_text.setAccessibleName(tr_text("Nesnenin yeni metni"))
        self.action_text.setToolTip(tr_text("Enter uygular. Shift+Enter yeni satır ekler."))
        self.action_text.submitted.connect(self.run_component_action)
        self.action_text.blockCountChanged.connect(self.resize_action_editor)
        action_row.addWidget(self.action_text, 1, C.Qt.AlignVCenter)
        self.action_choice = W.QComboBox(objectName="inspectorChoice")
        self.action_choice.setMaxVisibleItems(10)
        self.action_choice.view().setVerticalScrollBarPolicy(C.Qt.ScrollBarAsNeeded)
        self.action_choice.view().setVerticalScrollMode(W.QAbstractItemView.ScrollPerItem)
        self.action_choice.setAccessibleName(tr_text("Uygulamada seçilecek seçenek"))
        self.action_choice.setSizePolicy(W.QSizePolicy.Expanding, W.QSizePolicy.Fixed)
        action_row.addWidget(self.action_choice, 1)
        self.action_button = button(tr_text("Uygula"), self.run_component_action, tr_text("Seçili nesnede işlemi uygula."), True)
        action_row.addWidget(self.action_button)
        layout.addWidget(self.action_panel)
        self.action_panel.hide()
        self.action_feedback = label("", "actionFeedback")
        self.action_feedback.setWordWrap(True)
        self.action_feedback.setTextInteractionFlags(C.Qt.TextSelectableByMouse | C.Qt.TextSelectableByKeyboard)
        self.action_feedback.setAccessibleName(tr_text("Nesne işleminin sonucu"))
        self.action_feedback_row = W.QWidget()
        feedback_layout = W.QHBoxLayout(self.action_feedback_row)
        feedback_layout.setContentsMargins(0, 0, 0, 0)
        feedback_layout.addWidget(self.action_feedback, 1)
        self.cancel_check_button = button(tr_text("İptal Et"), self.cancel_value_check)
        feedback_layout.addWidget(self.cancel_check_button, alignment=C.Qt.AlignVCenter)
        self.action_feedback_row.hide()
        layout.addWidget(self.action_feedback_row)
        self.description = W.QLineEdit(placeholderText=tr_text("İsteğe bağlı açıklama"))
        self.description.setAccessibleName(tr_text("Katalog açıklaması"))
        self.description.setToolTip(tr_text("Bu nesnenin kullanım amacını yazabilirsiniz."))
        self.description.textEdited.connect(self.edit_record)
        self.inspector = W.QTabWidget(objectName="inspector")
        self.summary_page = W.QWidget()
        summary_layout = W.QVBoxLayout(self.summary_page)
        summary_layout.setContentsMargins(4, 14, 4, 4)
        self.summary_text = label(tr_text("Taranan nesnelerin verileri burada görünür."), "muted")
        self.summary_text.setWordWrap(True)
        summary_layout.addWidget(self.summary_text)
        self.confidence_reason = label("", "muted")
        self.confidence_reason.setWordWrap(True)
        self.confidence_reason.setTextInteractionFlags(C.Qt.TextSelectableByMouse | C.Qt.TextSelectableByKeyboard)
        summary_layout.addWidget(self.confidence_reason)
        summary_layout.addWidget(self.description)
        summary_layout.addStretch()
        self.inspector.addTab(self.summary_page, tr_text("Özet"))
        self.properties = W.QTreeWidget()
        self.properties.setHeaderLabels([tr_text("Özellik"), tr_text("Gözlemlenen değer")])
        self.properties.header().setSectionResizeMode(0, W.QHeaderView.ResizeToContents)
        self.properties.header().setStretchLastSection(True)
        self.properties.setRootIsDecorated(True)
        self.inspector.addTab(self.properties, tr_text("Özellikler"))
        self.locator = editor()
        self.locator.setToolTip(tr_text("Nesneyi ayırt etmek için kullanılan teknik alanlar."))
        self.inspector.addTab(self.locator, tr_text("Seçici"))
        self.options_page = W.QWidget()
        options_layout = W.QVBoxLayout(self.options_page)
        options_layout.setContentsMargins(4, 5, 4, 4)
        options_toolbar = W.QHBoxLayout()
        self.option_search = W.QLineEdit(placeholderText=tr_text("Seçeneklerde ara"))
        self.option_search.setAccessibleName(tr_text("Okunan seçeneklerde ara"))
        self.option_search.setClearButtonEnabled(True)
        self.option_search.textChanged.connect(self.filter_options)
        self.option_count = label("", "muted")
        options_toolbar.addWidget(self.option_search, 1)
        options_toolbar.addWidget(self.option_count)
        self.copy_options_button = button(tr_text("Listeyi Kopyala"), self.copy_options,
                                          tr_text("Aramayla eşleşen seçenekleri satır satır kopyala."))
        options_toolbar.addWidget(self.copy_options_button)
        self.apply_option_button = button(tr_text("Seçimi Uygula"), self.apply_list_option,
                                          tr_text("İşaretlediğiniz seçeneği hedefte seçin. Çift tıklama veya Enter da uygular."))
        options_toolbar.addWidget(self.apply_option_button)
        options_layout.addLayout(options_toolbar)
        self.option_source = label("", "muted")
        options_layout.addWidget(self.option_source)
        self.options = W.QListWidget()
        self.options.setAccessibleName(tr_text("Uygulamadan okunan seçenekler"))
        self.options.itemActivated.connect(lambda item: self.apply_list_option())
        self.options.currentItemChanged.connect(self.update_option_button)
        self.options.itemSelectionChanged.connect(self.update_option_button)
        options_layout.addWidget(self.options, 1)
        self.inspector.addTab(self.options_page, tr_text("Seçenekler"))
        self.target_tree = W.QTreeWidget()
        self.target_tree.setHeaderHidden(True)
        self.target_tree.setAccessibleName(tr_text("Uygulamanın ağacı"))
        self.target_tree.setUniformRowHeights(True)
        self.target_tree.setItemsExpandable(False)
        self.target_tree.setExpandsOnDoubleClick(False)
        self.target_tree.itemActivated.connect(lambda item: self.apply_tree_action("select"))
        self.inspector.addTab(self.target_tree, tr_text("Ağaç"))
        self.data_page = W.QWidget()
        data_layout = W.QVBoxLayout(self.data_page)
        data_layout.setContentsMargins(4, 5, 4, 4)
        self.data_summary = label("", "muted")
        data_toolbar = W.QHBoxLayout()
        data_toolbar.addWidget(self.data_summary, 1)
        data_toolbar.addWidget(button(tr_text("CSV Kopyala"), lambda: self.copy_table("csv"), tr_text("Görüntülenen tabloyu CSV olarak panoya kopyala.")))
        data_toolbar.addWidget(button(tr_text("JSON Kopyala"), lambda: self.copy_table("json"), tr_text("Görüntülenen tabloyu JSON olarak panoya kopyala.")))
        data_layout.addLayout(data_toolbar)
        self.cells = W.QTableWidget()
        self.cells.horizontalHeader().setDefaultAlignment(C.Qt.AlignLeft | C.Qt.AlignVCenter)
        self.cells.setAccessibleName(tr_text("Okunan tablo verisi"))
        self.cells.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
        self.cells.setSelectionMode(W.QAbstractItemView.SingleSelection)
        self.cells.setAlternatingRowColors(True)
        self.cells.verticalHeader().hide()
        self.cells.horizontalHeader().setMinimumSectionSize(55)
        self.cells.setSortingEnabled(True)
        data_layout.addWidget(self.cells, 1)
        coordinates = W.QHBoxLayout()
        self.data_row = W.QSpinBox()
        self.data_column = W.QSpinBox()
        for field, title in ((self.data_row, tr_text("Satır")), (self.data_column, tr_text("Sütun"))):
            field.setRange(1, 1)
            field.setAccessibleName(tr_text("Kaynak {} numarası (sıralamadan önce)").format(title.lower()))
            field.setToolTip(tr_text("Kaynak {} numarası (sıralamadan önce)").format(title.lower()))
            coordinates.addWidget(W.QLabel(title))
            coordinates.addWidget(field)
        coordinates.addWidget(button(tr_text("Git"), self.locate_cell, tr_text("Kaynak satır ve sütundaki hücreyi seç.")))
        coordinates.addStretch()
        coordinates.addWidget(button(tr_text("Hücreyi Kopyala"), self.copy_cell, tr_text("Seçili hücrenin özgün değerini kopyala.")))
        data_layout.addLayout(coordinates)
        self.inspector.insertTab(1, self.data_page, tr_text("Tablo Verisi"))
        layout.addWidget(self.inspector, 1)
        return frame

    @staticmethod
    def alias_icon(name, handler):
        control = button("", handler, name)
        control.setObjectName("aliasIcon")
        control.setAccessibleName(name)
        control.setFixedSize(28, 25)
        control.setIconSize(C.QSize(15, 15))
        return control

    def build_output(self):
        frame, layout = panel()
        top = W.QHBoxLayout()
        scope_label = W.QLabel(tr_text("Kapsam"))
        self.mode = W.QComboBox()
        for name, value in ((tr_text("Tüm katalog"), "catalog"), (tr_text("Seçilen nesneler"), "selected"), (tr_text("Pencere"), "window")):
            self.mode.addItem(name, value)
        self.mode.setAccessibleName(tr_text("Dışa aktarma kapsamı"))
        self.mode.setToolTip(tr_text("Veri dosyasına hangi nesnelerin ekleneceğini belirleyin."))
        scope_label.setBuddy(self.mode)
        fields_label = W.QLabel(tr_text("Alan kapsamı"))
        self.field_mode = W.QComboBox()
        self.field_mode.addItem(tr_text("Temel alanlar"), "core")
        self.field_mode.addItem(tr_text("Tüm alanlar"), "all")
        self.field_mode.addItem(tr_text("Alanları seç"), "selected")
        self.field_mode.setAccessibleName(fields_label.text())
        fields_label.setBuddy(self.field_mode)
        self.edit_fields_button = button(tr_text("Alanları Düzenle…"),
                                         lambda: self.choose_export_fields(self.export_records(self.mode.currentData())))
        self.preview_button = button(tr_text("Önizle…"), self.prepare_export, tr_text("Proje adını verip nesne verilerini önizleyin."))
        for widget in (scope_label, self.mode, fields_label, self.field_mode, self.edit_fields_button, self.preview_button):
            top.addWidget(widget)
        top.addStretch()
        layout.addLayout(top)

        preview_header = W.QHBoxLayout()
        self.export_summary = label("", "muted")
        self.export_summary.setWordWrap(True)
        preview_header.addWidget(self.export_summary, 1)
        self.export_review = button("", lambda: self.show_review(self.export_findings),
                                    tr_text("Önizleme kapsamındaki nesneleri inceleyin."))
        preview_header.addWidget(self.export_review)
        self.export_jump = W.QComboBox(objectName="exportObjectJump")
        self.export_jump.setAccessibleName(tr_text("Önizlemede nesneye git"))
        self.export_jump.setMaxVisibleItems(10)
        self.export_jump.setMaximumWidth(340)
        self.export_jump.setSizeAdjustPolicy(W.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.export_jump.setMinimumContentsLength(21)
        self.export_jump.setEditable(True)
        self.export_jump.lineEdit().setPlaceholderText(tr_text("Nesneye git…"))
        self.export_jump.setInsertPolicy(W.QComboBox.NoInsert)
        self.export_jump.completer().setFilterMode(C.Qt.MatchContains)
        self.export_jump.activated.connect(self.go_to_export_object)
        preview_header.addWidget(self.export_jump)
        layout.addLayout(preview_header)
        self.output = W.QTabWidget()
        self.code, self.diff = editor(), editor()
        for widget, name in ((self.code, tr_text("Nesne Verileri")), (self.diff, tr_text("Dosya Değişiklikleri"))):
            widget.setLineWrapMode(W.QPlainTextEdit.WidgetWidth)
            widget.setWordWrapMode(G.QTextOption.WrapAtWordBoundaryOrAnywhere)
            self.output.addTab(widget, name)
        self.code.setPlaceholderText(tr_text("Bir kapsam seçip Önizle’ye basın."))
        self.diff.setPlaceholderText(tr_text("Dosya değişikliklerini görmek için kayıt klasörünü seçin."))
        layout.addWidget(self.output, 1)

        self.export_location = W.QLineEdit(readOnly=True)
        self.export_location.setAccessibleName(tr_text("Dosya konumu"))
        layout.addWidget(self.export_location)
        bottom = W.QHBoxLayout()
        self.export_note = label("", "muted")
        self.export_note.setWordWrap(True)
        self.export_note.setTextInteractionFlags(C.Qt.TextSelectableByMouse)
        bottom.addWidget(self.export_note, 1)
        self.copy_button = button(tr_text("Kodu Kopyala"), self.copy_code, tr_text("Nesne verilerinin önizlemesini panoya kopyalayın."))
        self.open_export_button = button(tr_text("Kayıt Klasörünü Aç"), self.open_export_folder,
                                         tr_text("Kaydedilen nesne dosyasının bulunduğu klasörü açın."))
        self.destination_button = button(tr_text("Klasör Seç…"), self.choose_export_destination,
                                         tr_text("Kayıt klasörünü seçip değişecek dosyaları inceleyin."))
        self.write_button = button(tr_text("Kaydet"), self.write_export, tr_text("İncelediğiniz nesne dosyasını kaydedin."), True)
        for widget in (self.copy_button, self.open_export_button, self.destination_button, self.write_button):
            bottom.addWidget(widget)
        layout.addLayout(bottom)
        self.mode.currentIndexChanged.connect(self.clear_export)
        self.field_mode.currentIndexChanged.connect(self.clear_export)
        return frame

    def build_templates(self):
        page = W.QSplitter(C.Qt.Horizontal)
        left, sidebar = panel()
        right, body = panel()
        page.addWidget(left)
        page.addWidget(right)
        page.setChildrenCollapsible(False)
        page.setSizes([235, 980])
        sidebar.addWidget(label(tr_text("Nesne türü"), "dialogTitle"))
        self.template_list = W.QListWidget()
        self.template_list.setAccessibleName(tr_text("Nesne türü"))
        scroll = ("QScrollBar:vertical { background: " + DARK["surface"] + "; width: 10px; margin: 0; }"
                  "QScrollBar::handle:vertical { background: " + DARK["border"] + "; min-height: 24px; border-radius: 4px; }"
                  "QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }"
                  "QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }")
        self.template_list.setStyleSheet("QListWidget::item { padding: 6px 10px; }" + scroll)
        self.template_list.addItems([tr_text("Tüm taslaklar") + "  ·  " + str(len(TYPES)),
                                     tr_text("Fonksiyon Kataloğu")] + list(TYPES))
        sidebar.addWidget(self.template_list)
        self.template_list.setCurrentRow(2 + TYPES.index("textbox"))
        body.addWidget(label(tr_text("Fonksiyon Taslakları") + "  ·  Python / SikuliX", "heading"))
        self.template_target = ObjectTypeFilter()
        self.template_target.setAccessibleName(tr_text("Katalog değişkeni"))
        self.template_target.setSizeAdjustPolicy(W.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.template_target.setMinimumContentsLength(18)
        body.addWidget(self.template_target)
        self.template_tip = label("", "muted")
        self.template_tip.setWordWrap(True)
        body.addWidget(self.template_tip)
        self.template_code = editor()
        self.template_code.setAccessibleName(tr_text("Fonksiyon kodu"))
        self.template_code.setStyleSheet("QPlainTextEdit { font-family: monospace; padding: 10px; }" + scroll)
        body.addWidget(self.template_code, 1)
        footer = W.QHBoxLayout()
        self.template_edit_button = button(tr_text("Tür Taslağını Düzenle"), self.edit_template)
        self.template_object_button = button(tr_text("Nesneye Özel Düzenle"), self.edit_object_template)
        self.template_update_button = button(tr_text("Taslağı Kaydet"), self.update_template, primary=True)
        self.template_preview_button = button(tr_text("Önizlemeye Dön"), self.preview_template)
        self.template_reset_button = button(tr_text("Varsayılanı Getir"), self.reset_template)
        self.template_inherit_button = button(tr_text("Türden Fonksiyon Al…"), self.insert_inherited_template)
        for control in (self.template_edit_button, self.template_object_button,
                        self.template_update_button, self.template_inherit_button,
                        self.template_preview_button, self.template_reset_button):
            footer.addWidget(control)
        footer.addStretch()
        self.template_copy_button = button(tr_text("Kodu kopyala"), self.copy_template)
        self.template_save_button = button(tr_text("Dışa Aktar…"), self.save_template, primary=True)
        footer.addWidget(self.template_copy_button)
        footer.addWidget(self.template_save_button)
        body.addLayout(footer)
        self.template_list.currentRowChanged.connect(self.change_template_type)
        self.template_target.activated.connect(self.bind_template)
        self.template_code.textChanged.connect(self.remember_template_edit)
        return page

    def refresh_templates(self):
        if self.pages.currentWidget() is not self.export_page or self.export_page.currentWidget() is not self.templates_page:
            return
        self.template_targets = catalog_targets(self.catalog.records)
        self.template_choices = {kind: name for kind, name in self.template_choices.items()
                                 if name is None or name in self.template_targets.get(kind, {})}
        focus = (key(self.active_record), self.active_record["alias"]) if self.active_record else None
        if focus and focus != self.template_focus:
            name = self.active_record["alias"]
            for kind in draft_types(self.active_record):
                if name in self.template_targets.get(kind, {}):
                    self.template_choices[kind] = name
                    if self.template_list.currentRow() != 1:
                        self.template_list.setCurrentRow(2 + TYPES.index(kind))
                    break
        self.template_focus = focus
        self.show_template()

    def bind_template(self):
        row = self.template_list.currentRow()
        if row >= 2:
            self.template_choices[TYPES[row - 2]] = self.template_target.currentData()
            self.show_template()

    def template_sources(self):
        return {kind: self.settings.value("function_templates/" + kind) for kind in TYPES
                if self.settings.contains("function_templates/" + kind)}

    def object_template_sources(self):
        prefix = "object_function_templates/"
        return {setting[len(prefix):]: self.settings.value(setting)
                for setting in self.settings.allKeys() if setting.startswith(prefix)}

    def template_context(self):
        kind = TYPES[self.template_list.currentRow() - 2]
        record = self.editing_template_object
        if record is not None:
            return kind, "object_function_templates/" + object_draft_key(record), ""
        return kind, "function_templates/" + kind, default_source(kind)

    def remember_template_edit(self):
        row = self.template_list.currentRow()
        if row >= 2 and self.editing_template:
            _, setting, default = self.template_context()
            code = self.template_code.toPlainText()
            if code == self.settings.value(setting, default):
                self.template_edits.pop(setting, None)
            else:
                self.template_edits[setting] = code

    def change_template_type(self):
        if self.editing_template_object is not None:
            self.preview_template()
        else:
            self.show_template()

    def edit_template(self):
        self.editing_template = True
        self.show_template()

    def edit_object_template(self):
        row = self.template_list.currentRow()
        if row < 2:
            return
        kind = TYPES[row - 2]
        record = self.template_targets.get(kind, {}).get(self.template_target.currentData())
        if record is None or kind != next(draft_types(record)):
            return
        self.editing_template_object = record
        self.edit_template()
        self.template_code.setFocus()

    def preview_template(self):
        self.editing_template = False
        self.editing_template_object = None
        self.show_template()

    def reset_template(self):
        _, _, default = self.template_context()
        self.template_code.setPlainText(default)

    def insert_inherited_template(self):
        kind, _, _ = self.template_context()
        record = self.editing_template_object
        source = self.settings.value("function_templates/" + kind, default_source(kind, record))
        try:
            inherited = {item[0]: item for item in definitions(kind, source)}
            code = self.template_code.toPlainText().strip()
            if code:
                for operation, _, _, _ in definitions(kind, code):
                    inherited.pop(operation, None)
        except ValueError as error:
            self.report(tr_text("Fonksiyonlar oluşturulamadı · {}").format(error))
            return
        if not inherited:
            self.notify(tr_text("Alınabilecek başka tür fonksiyonu yok."))
            return
        name, ok = W.QInputDialog.getItem(self, tr_text("Türden Fonksiyon Al…"),
                                         tr_text("Fonksiyon"), sorted(inherited), 0, False)
        if ok:
            _, args, body, _ = inherited[name]
            params = ", ".join(part for part in ("session, target", args) if part)
            self.template_code.appendPlainText("\ndef {}_{}({}):\n{}\n".format(name, kind, params, body))

    def update_template(self):
        kind, setting, default = self.template_context()
        code = self.template_code.toPlainText()
        try:
            record = self.editing_template_object
            if record is None:
                render(kind, code)
            else:
                render(kind, self.settings.value("function_templates/" + kind), record,
                       object_source=code if code.strip() else None)
        except ValueError as error:
            self.report(tr_text("Taslak kaydedilemedi · {}").format(error))
            return
        if code.strip() == default.strip():
            self.settings.remove(setting)
        else:
            self.settings.setValue(setting, code)
        self.settings.sync()
        if self.settings.status() != C.QSettings.NoError:
            self.report(tr_text("Taslak ayarlara yazılamadı."))
            return
        self.template_edits.pop(setting, None)
        self.preview_template()
        self.notify(tr_text("Fonksiyon taslağı kaydedildi."))

    def show_template(self):
        try:
            self.render_template()
        except ValueError as error:
            self.template_code.clear()
            self.template_tip.setText(tr_text("Fonksiyonlar oluşturulamadı · {}").format(error))
            self.template_copy_button.setEnabled(False)
            self.template_save_button.setEnabled(False)

    def render_template(self):
        row = self.template_list.currentRow()
        if row < 0:
            return
        editing = row >= 2 and self.editing_template
        self.template_code.setReadOnly(not editing)
        self.template_target.setVisible(row >= 2 and not editing)
        self.template_target.clear()
        self.template_edit_button.setVisible(row >= 2 and not editing)
        self.template_object_button.hide()
        self.template_inherit_button.setVisible(editing and self.editing_template_object is not None)
        for control in (self.template_update_button, self.template_preview_button, self.template_reset_button):
            control.setVisible(editing)
        self.template_save_button.setVisible(not editing)
        self.template_copy_button.setVisible(not editing)
        sources = self.template_sources()
        if editing:
            _, setting, default = self.template_context()
            code = self.template_edits.get(setting, self.settings.value(setting, default))
            record = self.editing_template_object
            self.template_reset_button.setText(tr_text("Özeli Temizle" if record else "Varsayılanı Getir"))
            if record:
                text = tr_text("Yalnızca objects.{} · Bir def ekleyin veya türden alın. Aynı adlı fonksiyon bu nesne için değiştirilir.").format(record["alias"])
                self.template_code.setPlaceholderText("def read_trimmed(session, target):\n    return session.get(target).strip()")
            else:
                text = tr_text("Fonksiyonları düzenleyin veya yeni bir def ekleyin. İlk parametreler session ve target olmalı. Pencere ve bölge parametreleri dışa aktarırken eklenir.")
            self.template_tip.setText(text)
            blocked = self.template_code.blockSignals(True)
            if self.template_code.toPlainText() != code:
                self.template_code.setPlainText(code)
            self.template_code.blockSignals(blocked)
            return
        self.template_code.setPlaceholderText("")
        object_sources = self.object_template_sources()
        available = True
        if row == 1:
            code, included, excluded = catalog_function_module(self.catalog.records, sources, object_sources)
            available = bool(included)
            text = tr_text("{} nesne için fonksiyon hazır · {} nesne kapsam dışında.").format(included, excluded)
            if available:
                text += " " + self.template_objects_hint()
            else:
                text += " " + tr_text("Geçerli alias ve benzersiz seçicisi olan bir katalog nesnesi ekleyin.")
                code = ""
            self.template_filename = "object_studio_catalog_functions.py"
        elif row >= 2:
            kind = TYPES[row - 2]
            targets = self.template_targets.get(kind, {})
            name = self.template_choices.get(kind)
            if kind not in self.template_choices and len(targets) == 1:
                name = next(iter(targets))
            bindings = {kind: targets[name]} if name is not None else {}
            self.template_target.addItem(tr_text("Genel taslak · Nesneyi parametre olarak verin"))
            for alias in sorted(targets):
                self.template_target.addItem("objects." + alias, alias)
            if bindings:
                self.template_target.setCurrentIndex(self.template_target.findData(name))
            text = (self.template_objects_hint() if bindings else
                    tr_text("target parametresine katalogdaki nesneyi verin. Örnek: objects.nesne_adi"))
            record = bindings.get(kind)
            self.template_object_button.setVisible(bool(record and kind == next(draft_types(record))))
            if source_for_object(kind, record, object_sources):
                text += " " + tr_text("Bu nesnenin özel fonksiyonları var.")
            code = function_module((kind,), bindings, sources, object_sources)
            self.template_filename = "{}_template.py".format(kind)
        else:
            bindings = {kind: self.template_targets[kind][name] for kind, name in self.template_choices.items()
                        if name is not None}
            text = tr_text("{} taslak katalog değişkenine bağlı. Diğerleri target parametresini kullanır.").format(len(bindings))
            if bindings:
                text += " " + self.template_objects_hint()
            code = function_module(TYPES, bindings, sources, object_sources)
            self.template_filename = "object_studio_functions.py"
        self.template_tip.setText(text + " " + tr_text("Taslaklar kendiliğinden çalışmaz. İşlemler sağlayıcı desteğine bağlıdır."))
        self.template_code.setPlainText(code)
        self.template_copy_button.setEnabled(available)
        self.template_save_button.setEnabled(available)

    def template_objects_hint(self):
        project = self.settings.value("objects_project", "playground")
        return tr_text("Dışa aktardığınız {}_objects_lib.py modülünü objects parametresine verin.").format(project)

    def copy_template(self):
        W.QApplication.clipboard().setText(self.template_code.toPlainText())
        self.notify(tr_text("Kopyalandı"))

    def save_template(self):
        filename = Path(self.template_filename)
        payload = self.template_code.toPlainText().encode("utf-8")
        folder = self.choose_folder(tr_text("Kayıt klasörünü seçin"), self.settings.value("export_path", str(Path.home())))
        if not folder:
            return
        try:
            root = Path(folder).resolve()
            path = root / filename
            preview = Preview(root, {filename: payload}, create_only=(filename,))
            if preview.files[path][0] is not None:
                self.report(tr_text("Dosya zaten var. Taslağı korumak için başka bir klasör seçin."))
                return
            if self.confirm_dialog(tr_text("Fonksiyon Taslakları"), tr_text("Yeni dosya oluşturulsun mu?\n\n{}").format(path)):
                preview.write()
                self.settings.setValue("export_path", folder)
                self.notify(tr_text("Kaydedildi · {}").format(path), True)
        except (OSError, ValueError) as error:
            self.report(str(error))

    def build_history(self):
        frame, layout = panel()
        self.history = W.QTabWidget()
        self.log, self.validation = editor(), editor()
        self.validation.setLineWrapMode(W.QPlainTextEdit.WidgetWidth)
        self.log.setPlaceholderText(tr_text("Hedef seçimi, tarama ve kaydetme işlemleri burada görünür."))
        self.validation.setPlaceholderText(tr_text("Tarama uyarıları ve canlı tarama değişiklikleri burada görünür."))
        self.history.addTab(self.log, tr_text("İşlemler"))
        self.history.addTab(self.validation, tr_text("Uyarılar ve Değişiklikler"))
        self.history.addTab(self.build_comparison(), tr_text("Karşılaştırma"))
        layout.addWidget(self.history)
        return frame

    def build_comparison(self):
        page = W.QWidget()
        layout = W.QVBoxLayout(page)
        toolbar = W.QHBoxLayout()
        self.reference_take = button(tr_text("Referans Al"), self.take_reference,
                                     tr_text("Geçerli kataloğun bir kopyasını karşılaştırma için saklayın."))
        self.reference_open = button(tr_text("Referans Aç…"), self.open_reference)
        self.compare_button = button(tr_text("Karşılaştır"), self.compare_catalogs, primary=True)
        self.compare_copy = button(tr_text("JSON Raporu Kopyala"), self.copy_comparison)
        for control in (self.reference_take, self.reference_open, self.compare_button, self.compare_copy):
            toolbar.addWidget(control)
        toolbar.addStretch()
        layout.addLayout(toolbar)
        self.compare_status = label("", "muted")
        self.compare_status.setWordWrap(True)
        layout.addWidget(self.compare_status)
        self.compare_table = W.QTableWidget(0, 4)
        self.compare_table.setAccessibleName(tr_text("Katalog karşılaştırma sonuçları"))
        self.compare_table.setHorizontalHeaderLabels([tr_text(text) for text in ("Pencere", "Etiket", "Özellik", "Durum")])
        self.compare_table.horizontalHeader().setSectionResizeMode(W.QHeaderView.Stretch)
        self.compare_table.verticalHeader().hide()
        self.compare_table.setSelectionMode(W.QAbstractItemView.SingleSelection)
        self.compare_table.setSelectionBehavior(W.QAbstractItemView.SelectRows)
        self.compare_table.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
        self.compare_table.currentCellChanged.connect(self.show_comparison_detail)
        layout.addWidget(self.compare_table, 3)
        details = W.QHBoxLayout()
        self.compare_values = {}
        for field, title in (("before", "Önce"), ("after", "Sonra")):
            side = W.QVBoxLayout()
            side.addWidget(label(tr_text(title), "muted"))
            view = editor()
            view.setAccessibleName(tr_text(title))
            view.setPlaceholderText(tr_text("Ayrıntılar için bir satır seçin."))
            side.addWidget(view)
            details.addLayout(side, 1)
            self.compare_values[field] = view
        layout.addLayout(details, 2)
        self.render_comparison()
        return page

    def set_reference(self, catalog, name=""):
        self.reference_catalog = catalog
        self.reference_name = name
        self.comparison = None
        self.render_comparison()
        self.controls()

    def take_reference(self):
        self.set_reference(Catalog(self.catalog.records))

    def open_reference(self):
        path = self.open_catalog_path()
        if path:
            try:
                self.set_reference(load_objects(Path(path)), Path(path).name)
            except (ValueError, OSError) as error:
                self.report(str(error))

    def compare_catalogs(self):
        reference, current = self.reference_catalog.records, self.catalog.records
        self.comparison = {"format": "object-studio-comparison", "schema": 1,
                           "reference": {"file": self.reference_name or None, "count": len(reference)},
                           "current": {"count": len(current)}, "changes": compare(reference, current)}
        self.render_comparison()
        self.controls()

    def render_comparison(self):
        self.compare_table.setRowCount(0)
        for view in self.compare_values.values():
            view.clear()
        if self.reference_catalog is None:
            self.compare_status.setText(tr_text("Karşılaştırmak için bir referans alın veya kayıtlı bir katalog açın."))
            return
        reference = self.reference_name or tr_text("Oturumda alınan katalog")
        summary = tr_text("Referans · {} · {} kayıt").format(reference, len(self.reference_catalog.records))
        if self.comparison is None:
            self.compare_status.setText(summary)
            return
        changes = self.comparison["changes"]
        self.compare_status.setText(summary + "  |  " + tr_text("Son karşılaştırma · {} fark").format(len(changes)))
        self.compare_table.setRowCount(len(changes))
        kinds = {"added": "Yeni kayıtta var", "missing": "Yeni kayıtta yok",
                 "ambiguous": "Eşleşme belirsiz", "property": "Değişti"}
        for row, change in enumerate(changes):
            locator = change["locator"]
            scope = " › ".join(filter(None, (capture.SUFFIX.get(locator.get("fixture")),
                                             locator.get("window"), locator.get("tab"), locator.get("panel"))))
            name = locator.get("accessible_name") or tr_text("(etiketsiz)")
            field = change.get("field", "")
            values = (scope, name, tr_text(FIELDS.get(field, field)) if field else "—",
                      tr_text(kinds[change["kind"]]))
            for column, text in enumerate(values):
                item = W.QTableWidgetItem(text)
                item.setToolTip(text)
                self.compare_table.setItem(row, column, item)
        if changes:
            self.compare_table.setCurrentCell(0, 0)

    def show_comparison_detail(self, row, *args):
        if self.comparison is None or not 0 <= row < len(self.comparison["changes"]):
            for view in self.compare_values.values():
                view.clear()
            return
        change = self.comparison["changes"][row]
        for field, view in self.compare_values.items():
            view.setPlainText(json.dumps(change[field], ensure_ascii=False, indent=2))

    def copy_comparison(self):
        W.QApplication.clipboard().setText(json.dumps(self.comparison, ensure_ascii=False, indent=2))
        self.notify(tr_text("Karşılaştırma raporu panoya kopyalandı."))

    def build_help(self):
        frame, layout = panel()
        self.help_text = W.QTextBrowser(objectName="help")
        self.help_text.setAccessibleName(tr_text("Object Studio kullanım rehberi"))
        self.help_text.document().setDocumentMargin(18)
        reader = W.QHBoxLayout()
        reader.setSpacing(0)
        reader.addStretch(1)
        reader.addWidget(self.help_text, 8)
        reader.addStretch(1)
        layout.addLayout(reader, 1)
        return frame

    def apply_theme(self):
        theme = DARK
        palette = G.QPalette()
        for role, color in ((G.QPalette.Window, "surface"), (G.QPalette.WindowText, "text"),
                            (G.QPalette.Base, "input"), (G.QPalette.AlternateBase, "hover"),
                            (G.QPalette.Text, "text"), (G.QPalette.Button, "surface"),
                            (G.QPalette.ButtonText, "text"), (G.QPalette.Highlight, "selection"),
                            (G.QPalette.HighlightedText, "text"), (G.QPalette.ToolTipBase, "surface"),
                            (G.QPalette.ToolTipText, "text")):
            palette.setColor(role, G.QColor(theme[color]))
        W.QApplication.instance().setPalette(palette)
        font = self.typography.font(self.font_family, self.font_style, self.font_size)
        font_px = self.font_size + 1
        font.setPixelSize(font_px)
        W.QApplication.instance().setFont(font)
        chevron = ASSETS / "chrome" / "chevron-dark.svg"
        self.setStyleSheet(stylesheet(dict(theme, font_size=font_px,
                                           title_size=font_px + 6, tree_height=font_px + 11,
                                           heading_size=font_px + 1, component_size=font_px + 9,
                                           tab_size=max(10, font_px - 1),
                                           chevron=chevron.as_posix(),
                                           control_height=max(17, font_px + 3),
                                           button_height=max(17, font_px + 2))))
        for action, tool in self.action_tools.items():
            icon = {"check_value": "check", "increment": "value", "decrement": "value",
                    "open_tab": "navigate"}.get(action, action)
            tool.setIcon(tinted_icon(ASSETS / "chrome" / (icon + ".svg"), theme["text"])
                         if action in ("expand", "collapse") else material_icon(icon, theme["text"]))
        self.action_header.arrange()
        self.copy_alias_button.setIcon(tinted_icon(ASSETS / "chrome" / "copy.svg", theme["text"]))
        self.apply_alias_button.setIcon(tinted_icon(ASSETS / "chrome" / "confirm.svg", theme["accent"]))
        self.discard_alias_button.setIcon(tinted_icon(ASSETS / "chrome" / "close.svg", theme["text"]))
        self.collapse_button.setIcon(tinted_icon(ASSETS / "chrome" / "collapse.svg", theme["text"]))
        self.expand_button.setIcon(tinted_icon(ASSETS / "chrome" / "expand.svg", theme["text"]))
        self.settings_button.setIcon(material_icon("settings", theme["text"]))
        self.open_button.setIcon(tinted_icon(ASSETS / "chrome" / "folder.svg", theme["text"]))
        live_width = max(self.live_button.fontMetrics().horizontalAdvance(tr_text(name))
                         for name in ("Canlı Tarama", "Taramayı Durdur", "Seçimi İptal Et"))
        self.live_button.setMinimumWidth(live_width + 16)
        self.progress.color = G.QColor(theme["accent"])
        self.progress.setAccessibleName(tr_text("İşlem sürüyor"))
        self.progress.setToolTip(tr_text("İşlem sürüyor"))
        self.progress.update()
        self.update_caption_icons(theme)
        self.resize_action_editor()
        self.table.verticalHeader().setDefaultSectionSize(font_px + 12)
        self.cells.verticalHeader().setDefaultSectionSize(font_px + 12)
        self.navigation.resizeColumnToContents(1)
        self.help_text.document().setDefaultStyleSheet(
            "p {{ color:{text}; line-height:136%; }} h2 {{ color:{text}; font-size:21px; }}"
            "h3 {{ color:{accent}; font-size:15px; margin-top:14px; }}".format(**theme))
        self.help_text.setHtml(help_html())
        self.arrange_capture_toolbar()

    def file_picker(self, title, directory, mode, file_filter=""):
        dialog = StudioDialog(self, title)
        dialog.resize(760, 480)
        dialog.setSizeGripEnabled(True)
        picker = W.QFileDialog(dialog.body)
        picker.setOption(W.QFileDialog.DontUseNativeDialog)
        picker.setWindowFlags(C.Qt.Widget)
        picker.setSizeGripEnabled(False)
        picker.setObjectName("filePicker")
        picker.setAcceptMode(W.QFileDialog.AcceptOpen)
        picker.setFileMode(mode)
        picker.setViewMode(W.QFileDialog.List)
        picker.setLabelText(W.QFileDialog.LookIn, tr_text("Konum"))
        picker.setLabelText(W.QFileDialog.FileName, tr_text("Klasör") if mode == W.QFileDialog.Directory else tr_text("Dosya"))
        picker.setLabelText(W.QFileDialog.FileType, tr_text("Dosya türü"))
        picker.setLabelText(W.QFileDialog.Accept, tr_text("Seç") if mode == W.QFileDialog.Directory else tr_text("Aç"))
        picker.setLabelText(W.QFileDialog.Reject, tr_text("İptal"))
        if mode == W.QFileDialog.Directory:
            picker.setOption(W.QFileDialog.ShowDirsOnly)
        if file_filter:
            picker.setNameFilter(file_filter)
        if directory:
            picker.setDirectory(directory)
        picker.accepted.connect(dialog.accept)
        picker.rejected.connect(dialog.reject)
        dialog.content.addWidget(picker)
        return picker.selectedFiles()[0] if dialog.exec_() == W.QDialog.Accepted else ""

    def choose_folder(self, title, directory=""):
        return self.file_picker(title, directory, W.QFileDialog.Directory)

    def open_catalog_path(self):
        return self.file_picker(tr_text("Katalog Aç"), "", W.QFileDialog.ExistingFile,
                                tr_text("Object Studio kataloğu (*_objects_lib.py *_objects.py components.json)"))

    def confirm_dialog(self, title, message):
        dialog = StudioDialog(self, title)
        details = label(message, "")
        details.setWordWrap(True)
        dialog.content.addWidget(details)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Save | W.QDialogButtonBox.Cancel)
        buttons.button(W.QDialogButtonBox.Save).setText(tr_text("Kaydet"))
        buttons.button(W.QDialogButtonBox.Save).setObjectName("primary")
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr_text("İptal"))
        buttons.button(W.QDialogButtonBox.Cancel).setDefault(True)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        dialog.content.addWidget(buttons)
        return dialog.exec_() == W.QDialog.Accepted

    def prompt_text(self, title, field, value=""):
        dialog = StudioDialog(self, title)
        field_label = label(field, "muted")
        editor = W.QLineEdit(value)
        editor.setAccessibleName(field)
        field_label.setBuddy(editor)
        dialog.content.addWidget(field_label)
        dialog.content.addWidget(editor)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Ok | W.QDialogButtonBox.Cancel)
        buttons.button(W.QDialogButtonBox.Ok).setText(tr_text("Devam Et"))
        buttons.button(W.QDialogButtonBox.Ok).setObjectName("primary")
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr_text("İptal"))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        dialog.content.addWidget(buttons)
        editor.setFocus()
        editor.selectAll()
        accepted = dialog.exec_() == W.QDialog.Accepted
        return editor.text(), accepted

    def show_settings(self):
        dialog = StudioDialog(self, tr_text("Görünüm Ayarları"))
        form = W.QFormLayout()
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(9)
        form.setFieldGrowthPolicy(W.QFormLayout.AllNonFixedFieldsGrow)
        dialog.content.addLayout(form)
        language_choice = W.QComboBox(objectName="languageChoice")
        language_choice.setAccessibleName(tr_text("Dil"))
        language_choice.addItem("Türkçe", "tr")
        language_choice.addItem("English", "en")
        language_choice.setCurrentIndex(int(self.language == "en"))
        language_choice.setEnabled(not (self.job or self.live or self.pick_armed))
        form.addRow(tr_text("Dil"), language_choice)
        family = W.QComboBox(objectName="fontFamily")
        family.setAccessibleName(tr_text("Yazı tipi"))
        family.addItems(list(dict.fromkeys(name for name, _ in self.typography.faces)))
        family.setCurrentText(self.font_family)
        face = W.QComboBox(objectName="fontWeight")
        face.setAccessibleName(tr_text("Yazı ağırlığı"))
        size = W.QSpinBox()
        size.setAccessibleName(tr_text("Yazı boyutu"))
        size.setRange(9, 18)
        size.setValue(self.font_size)
        size.setSuffix(" pt")
        duration = W.QDoubleSpinBox()
        duration.setAccessibleName(tr_text("Nesneyi gösterme süresi"))
        duration.setRange(0.2, 10.0)
        duration.setDecimals(1)
        duration.setSingleStep(0.1)
        duration.setSuffix(tr_text(" sn"))
        duration.setValue(self.highlight_ms / 1000.0)
        preview = label(tr_text("Seçili yazı tipiyle önizleme · Işık"), "")
        preview.setContentsMargins(10, 6, 10, 6)
        preview_card = W.QFrame(objectName="dialogFooter")
        card = W.QHBoxLayout(preview_card)
        card.setContentsMargins(4, 4, 4, 4)
        card.addWidget(preview)

        def preview_font():
            font = self.typography.font(family.currentText(), face.currentText(), size.value())
            font.setPixelSize(size.value() + 1)
            preview.setFont(font)
            preview.setStyleSheet("font-size:{}px;".format(size.value() + 1))

        def update_faces():
            face.blockSignals(True)
            face.clear()
            name = family.currentText()
            face.addItems(self.typography.styles(name))
            if name == self.font_family:
                face.setCurrentText(self.font_style)
            face.blockSignals(False)
            preview_font()

        family.currentTextChanged.connect(update_faces)
        face.currentTextChanged.connect(preview_font)
        size.valueChanged.connect(preview_font)
        update_faces()
        form.addRow(tr_text("Yazı tipi"), family)
        form.addRow(tr_text("Ağırlık"), face)
        form.addRow(tr_text("Yazı boyutu"), size)
        form.addRow(tr_text("Göster süresi"), duration)
        dialog.content.addWidget(preview_card)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Save | W.QDialogButtonBox.Cancel)
        buttons.button(W.QDialogButtonBox.Save).setText(tr_text("Kaydet"))
        buttons.button(W.QDialogButtonBox.Save).setObjectName("primary")
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr_text("İptal"))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        dialog.content.addWidget(buttons)
        family.setFocus()
        if dialog.exec_() == W.QDialog.Accepted:
            self.highlight_ms = round(duration.value() * 1000)
            self.settings.setValue("highlight_ms", self.highlight_ms)
            self.set_typography(family.currentText(), size.value(), face.currentText())
            self.switch_language(language_choice.currentData())

    def apply_language(self):
        set_language(self.language)
        app = W.QApplication.instance()
        previous = getattr(app, "studio_translator", None)
        if previous is not None:
            app.removeTranslator(previous)
        app.studio_translator = C.QTranslator(app)
        if self.language == "tr" and app.studio_translator.load(
                "qtbase_tr", C.QLibraryInfo.location(C.QLibraryInfo.TranslationsPath)):
            app.installTranslator(app.studio_translator)
        if previous is not None:
            previous.deleteLater()

    def switch_language(self, chosen):
        if chosen not in ("tr", "en") or chosen == self.language or self.job or self.live or self.pick_armed:
            return
        self.cancel_value_check(announce=False)
        self.feedback_timer.stop()
        self.export_notice_timer.stop()
        active = key(self.active_record) if self.active_record else None
        selected = {key(record) for record in self.selected_records()}
        role = self.role.currentData()
        search, all_fixtures = self.search.text(), self.repository_button.isChecked()
        page, history_tab, inspector_tab = (self.pages.currentIndex(), self.history.currentIndex(),
                                            self.inspector.currentIndex())
        export_tab, template_row = self.export_page.currentIndex(), self.template_list.currentRow()
        flat, details_visible = self.flat_view, not self.details.isHidden()
        table_columns = self.table.horizontalHeader().saveState()
        log, warnings = self.log.toPlainText(), self.validation.toPlainText()
        output, diff = self.output.currentIndex(), self.diff.toPlainText()
        mode = self.mode.currentData()
        field_mode = self.field_mode.currentData()
        self.clear_alias_error()
        old_shell = self.takeCentralWidget()
        old_shell.hide()
        self.language = chosen
        self.settings.setValue("language", chosen)
        self.apply_language()
        self.build_workspace()
        old_shell.deleteLater()
        for widget, value in ((self.mode, mode), (self.field_mode, field_mode)):
            blocked = widget.blockSignals(True)
            widget.setCurrentIndex(widget.findData(value))
            widget.blockSignals(blocked)
        self.table.horizontalHeader().restoreState(table_columns)
        self.repository_button.setChecked(all_fixtures)
        self.search.setText(search)
        self.rebuild()
        self.role.setCurrentIndex(max(0, self.role.findData(role)))
        blocked = self.table.blockSignals(True)
        for row in range(self.table.rowCount()):
            identity = key(self.record_at(row))
            if identity in selected:
                self.table.selectionModel().select(self.table.model().index(row, 0),
                                                   C.QItemSelectionModel.Select | C.QItemSelectionModel.Rows)
            if identity == active:
                self.table.setCurrentCell(row, 0, C.QItemSelectionModel.NoUpdate)
        self.table.blockSignals(blocked)
        self.selection_changed()
        if flat:
            self.switch_component_view()
        if not details_visible:
            self.hide_details()
        self.log.setPlainText(log)
        self.validation.setPlainText(warnings)
        self.history.setCurrentIndex(history_tab)
        self.code.setPlainText(self.code_payload)
        self.index_export_objects()
        self.diff.setPlainText(diff)
        self.output.setCurrentIndex(output)
        if self.inspector.isTabVisible(inspector_tab):
            self.inspector.setCurrentIndex(inspector_tab)
        self.pages.setCurrentIndex(page)
        self.export_page.setCurrentIndex(export_tab)
        if self.pages.currentWidget() is self.export_page and self.export_page.currentWidget() is self.templates_page:
            self.template_list.setCurrentRow(template_row)
        self.apply_theme()
        self.controls()
        self.notify(tr_text("Dil değiştirildi."))


    def set_typography(self, family, size, face="Regular"):
        self.font_family, self.font_style = self.typography.resolve(family, face)
        self.font_size = max(9, min(18, int(size)))
        self.settings.setValue("font_family", self.font_family)
        self.settings.setValue("font_style", self.font_style)
        self.settings.setValue("font_points", self.font_size)
        self.apply_theme()

    def notify(self, message, log=False):
        self.statusBar().showMessage(message.splitlines()[0] if message else "")
        self.status_notice_timer.start()
        if log:
            self.log.appendPlainText(message)

    def report(self, message):
        message = error_text(message)
        self.notify(message, True)
        self.validation.setPlainText(message)
        self.history.setCurrentWidget(self.validation)
        if self.pages.currentWidget() is self.export_page and self.export_page.currentWidget() is self.catalog_page:
            self.export_note.setText(message)
            self.export_notice_timer.start()

    def review_changes(self):
        self.history.setCurrentWidget(self.validation)
        self.pages.setCurrentWidget(self.history_page)

    def focus_search(self):
        self.pages.setCurrentWidget(self.components_page)
        self.search.setFocus()
        self.search.selectAll()

    def show_help(self):
        self.pages.setCurrentWidget(self.help_page)

    def hide_details(self):
        self.details.hide()
        self.details_button.setText(tr_text("Ayrıntılar"))

    def toggle_details(self):
        if not self.details.isHidden():
            self.hide_details()
        elif self.active_record is not None:
            self.details.show()
            self.restore_split()
            self.details_button.setText(tr_text("Ayrıntıları Gizle"))

    def show_row_details(self, row, column):
        if column == ALIAS_COLUMN:
            self.focus_alias()
        elif self.details.isHidden():
            self.toggle_details()

    def controls(self):
        busy = self.job is not None or self.pick_armed
        session = self.session is not None
        editing = not self.live
        remote_read = session and getattr(self.session, "reader_socket", None) and self.session.kind != "qt"
        self.status_activity.setCurrentIndex(int(self.job is not None or self.value_check is not None))
        self.pick_button.setEnabled(editing and not busy)
        self.live_button.setEnabled(not busy or self.live or self.pick_armed)
        self.live_button.setText(tr_text("Taramayı Durdur") if self.live else
                                 tr_text("Seçimi İptal Et") if self.pick_armed else tr_text("Canlı Tarama"))
        prompt = tr_text("Pencereye tıklayın · Esc") if self.pick_armed else self.session.titles[0] if session else ""
        if prompt != self.target_name.text():
            self.target_name.setText(prompt)
            self.arrange_capture_toolbar()
        self.target_name.setToolTip("PID {}".format(self.session.pid) if session and not self.pick_armed else "")
        self.alias.setEnabled(editing and not busy and self.active_record is not None)
        self.suggest_name_button.setEnabled(self.alias.isEnabled())
        record = self.active_record
        self.suggest_name_button.setVisible(bool(record and (
            ((not record["label"].strip() or generic_label(record["label"])) and not record.get("display_label")) or
            not valid_alias(record["alias"]))))
        self.description.setEnabled(editing and self.active_record is not None)
        self.rename_scope_button.setEnabled(editing and not busy)
        self.details_button.setEnabled(self.active_record is not None or not self.details.isHidden())
        self.copy_alias_button.setEnabled(bool(self.active_record and self.active_record["alias"]))
        self.update_alias_controls()
        self.reveal_button.setEnabled(bool(editing and not busy and self.active_record and session and not remote_read
                                          and self.session.process.poll() is None
                                          and id(self.active_record) not in self.ambiguous_rows
                                          and self.active_record["source"] != capture.FX_SCENE_SOURCE
                                          and self.active_record["fixture"] == self.session.kind))
        self.action_panel.setEnabled(editing and not busy)
        self.update_option_button()
        for tool in self.action_tools.values():
            tool.setEnabled(editing and not busy)
        self.export_button.setEnabled(editing and not busy and bool(self.catalog.records))
        self.review_button.setEnabled(editing and not busy)
        self.report_button.setVisible(bool(self.scan_report.passes))
        self.report_button.setEnabled(editing and not busy)
        self.export_review.setEnabled(editing and not busy)
        self.preview_button.setEnabled(editing and bool(self.catalog.records))
        self.field_mode.setEnabled(editing and not busy)
        self.edit_fields_button.setVisible(self.field_mode.currentData() == "selected")
        can_edit_fields = editing and not busy and bool(self.export_records(self.mode.currentData()))
        self.edit_fields_button.setEnabled(can_edit_fields)
        self.edit_fields_button.setToolTip("" if can_edit_fields else
                                          tr_text("Alanları seçmek için kapsamda en az bir nesne olmalı."))
        self.open_button.setEnabled(editing and not busy)
        self.save_catalog_button.setVisible(self.opened_catalog is not None)
        self.save_catalog_button.setEnabled(editing and not busy and self.opened_catalog is not None)
        if self.opened_catalog:
            self.save_catalog_button.setToolTip(tr_text("Açılan dosyaya kaydet · Ctrl+S\n{}").format(self.opened_catalog[0]))
        self.copy_button.setEnabled(editing and bool(self.code_payload))
        self.destination_button.setEnabled(editing and self.export_files is not None)
        self.write_button.setEnabled(editing and self.preview is not None)
        self.update_export_status()
        self.reference_take.setEnabled(editing and not busy and bool(self.catalog.records))
        self.reference_open.setEnabled(editing and not busy)
        self.compare_button.setEnabled(editing and not busy and self.reference_catalog is not None)
        self.compare_copy.setEnabled(self.comparison is not None)
        self.update_counts()

    def update_counts(self):
        selected = len(self.selected_records())
        text = (tr_text("Canlı · {} nesne gözlemlendi").format(len(self.live_seen)) if self.live
                else tr_text("{} nesne").format(self.table.rowCount()))
        if selected:
            text += tr_text("  ·  {} seçili").format(selected)
        if self.session:
            known = {record["tab"].split(" › ", 1)[0] for record in self.catalog.records
                     if record["fixture"] == self.session.kind}
            unseen = [section for section in FIXTURE_TABS[self.session.kind] if section not in known]
            if unseen and self.table.rowCount():
                text += tr_text("  ·  {} sekme henüz taranmadı").format(len(unseen))
            self.table_summary.setToolTip(tr_text("Henüz taranmayan sekmeler · ") + ", ".join(unseen) if unseen else "")
        else:
            self.table_summary.setToolTip("")
        self.table_summary.setText(text)
        active = self.open_tabs.get(self.active_title)
        if active and self.session:
            window = self.active_title.split(" · ")[0]
            record = next((row for row in self.catalog.records if row["fixture"] == self.session.kind
                           and row["window"] == window and row["tab"] == active), None)
            if record:
                active = display_tab(record)
        self.tab_summary.setText(tr_text("Açık sekme · ") + active if active else "")
        self.source_label.setText(tr_text(SOURCES.get(self.source, self.source)))

    def check_target(self):
        if (self.session and not (self.job or self.pick_armed or self.live or self.value_check)
                and self.session.process.poll() is not None):
            self.set_target(None)
            self.notify(tr_text("Pencere kapandı. Yeni bir tarama başlatabilirsiniz."))

    def set_target(self, session):
        target_id = getattr(session, "id", None)
        if session is None:
            self.source = "Pencere seçilmedi"
        if session is self.session or (target_id is not None and target_id == getattr(self.session, "id", None)):
            self.controls()
            return
        self.cancel_value_check(announce=False)
        if self.session is not None:
            self.session.close()
        self.session = session
        if session is not None:
            self.scan_report = ScanReport()
            self.source = "Tarama bekleniyor"
        self.active_title = session.titles[0] if session else None
        self.open_tabs.clear()
        self.rebuild()

    def run_scan(self, title=None, live_scope=None):
        self.cancel_value_check(announce=False)
        self.job = ScanJob(self.session, title, live_scope=live_scope)
        self.job.signals.done.connect(self.scan_done)
        self.job.signals.failed.connect(self.scan_failed)
        if live_scope is None:
            self.notify(tr_text("Pencere taranıyor…"))
        self.controls()
        C.QThreadPool.globalInstance().start(self.job)

    def scan_done(self, job, snapshots):
        if job is not self.job:
            return
        self.job = None
        if job.cancelled.is_set():
            self.controls()
            return
        for title, (_, coverage, _, _) in snapshots:
            paths = sorted((path for path in coverage if path), key=lambda path: -path.count(" › "))
            if paths and (len(paths) == 1 or paths[0].startswith(paths[1] + " › ")):
                self.open_tabs[title] = paths[0]
            else:
                self.open_tabs.pop(title, None)
        if job.action and job.action[1] == "highlight" and not job.fixture_highlight:
            self.show_highlight(job.action[0], *snapshots[0])
            self.controls()
            return
        self.source = snapshots[-1][1][3]
        if self.pick_point is not None:
            point, self.pick_point = self.pick_point, None
            try:
                title, snapshot = snapshots[0]
                record = capture.pick(snapshot[0], point)
                # Preserve ambiguity from the full observation even for a one-element pick.
                matches = [row for row, _, _ in snapshot[0] if key(row) == key(record)]
                if len(matches) != 1:
                    raise ValueError(tr_text("Seçici birden fazla nesneyle eşleşiyor. Ayırt etmek için pencereyi tarayın."))
                known = any(key(row) == key(record) and not row.get("ambiguous") for row in self.catalog.records)
                self.catalog, _ = self.catalog.merge([record], record["fixture"], record["window"])
                self.clear_export()
                self.search.clear()
                self.role.setCurrentIndex(0)
                self.rebuild()
                self.select_key(key(record))
                if self.active_record and self.details.isHidden():
                    self.toggle_details()
                self.notify("{} · {}".format(tr_text("Nesne seçildi") if known else tr_text("Nesne eklendi"),
                                             self.component_name(record)), True)
            except ValueError as error:
                self.report(str(error))
        else:
            catalog = self.catalog
            changes = []
            if not job.action:
                if not self.live:
                    self.scan_report = ScanReport()
                self.scan_report.observe(snapshots, job.scan_seconds)
            for title, (rows, coverage, bounds, source) in snapshots:
                records = [row for row, _, _ in rows]
                catalog, delta = catalog.merge(records, self.session.kind, title.split(" · ")[0], coverage)
                changes.extend(delta)
            if not job.title:
                open_windows = {title.split(" · ")[0] for title, _ in snapshots}
                tracked = {title.split(" · ")[0] for title in (job.live_scope or self.session.titles)}
                for record in catalog.records:
                    if (record["fixture"] == self.session.kind and record["window"] in tracked - open_windows
                            and record["availability"] != "unavailable"):
                        record["availability"] = "unavailable"
                        changes.append(("Unavailable", record["label"]))
            if self.live:
                self.live_seen.update(key(row) for _, snapshot in snapshots for row, _, _ in snapshot[0]
                                      if row["properties"].get("visible", {}).get("value") is True)
                if changes:
                    self.catalog = catalog
                    self.live_log.extend(changes)
                    self.rebuild()
                    self.notify(tr_text("Canlı tarama · {} kayıt güncellendi.").format(len(changes)))
                else:
                    self.notify(tr_text("Canlı tarama sürüyor. Pencerede gezinmeye devam edin."))
            else:
                self.catalog = catalog
                self.rebuild()
                if job.action:
                    action = job.action[1]
                    if action != "navigate" and (not self.active_record or key(self.active_record) != key(job.action[0])):
                        self.select_key(key(job.action[0]))
                    if action == "highlight":
                        self.active_title = snapshots[0][0]
                        feedback = tr_text("Gösteriliyor · ") + self.component_name(job.action[0])
                    elif action == "read":
                        actual = next((item for item in catalog.records if key(item) == key(job.action[0])), None)
                        feedback = self.read_feedback(actual)
                        if job.check_prompt and actual:
                            C.QTimer.singleShot(0, lambda: self.prompt_value_check(actual))
                    elif action in ("navigate", "open_tab"):
                        path = job.action[0]["tab"] if action == "open_tab" else job.action[2]
                        feedback = tr_text("Sekme açıldı · ") + path
                    else:
                        actual = self.active_record
                        verification = actual["properties"].get("apply_confirmation") if actual else None
                        if verification and action in ("text", "clear"):
                            state = tr_text(APPLY_STATES.get(verification.get("value"), "Bilinmiyor"))
                            feedback = tr_text("Düzenlenen değer güncellendi · Apply: ") + state
                        else:
                            feedback = tr_text("İşlem uygulandı. Son değer ve açık pencereler güncellendi.")
                    self.show_action_feedback(feedback)
                    self.notify(feedback, True)
                else:
                    self.notify(tr_text("Tarama tamamlandı · {} nesne bulundu.").format(sum(len(s[0]) for _, s in snapshots)), True)
        self.controls()

    def scan_failed(self, job, message):
        if job is self.job:
            self.job = None
            self.pick_point = None
            if not job.cancelled.is_set():
                if self.live:
                    self.scan_report.interrupted = True
                    self.stop_live()
                details = error_text(message)
                if job.action:
                    if job.applied:
                        heading = tr_text("İşlem uygulandı, yeniden okuma tamamlanamadı.")
                    elif job.action[1] == "read":
                        heading = tr_text("Nesne okunamadı.")
                    else:
                        heading = tr_text("İşlem tamamlanamadı.")
                    self.show_action_feedback(heading + " " + details, warning=True)
                else:
                    heading = tr_text("Pencere doğrulanamadı." if isinstance(job, TargetJob) else "Tarama tamamlanamadı.")
                    self.source = "Tarama yapılamadı" if "BLOCKED" in message else "Tarama uyarısı"
                    self.show_action_feedback(heading + " " + details, warning=True)
                self.report(heading + " " + details)
            self.controls()

    def arm_pick(self, live=False):
        if self.job or self.live or self.pick_armed:
            return
        self.cancel_value_check(announce=False)
        try:
            self.pick_live = live
            self.pick_armed = True
            self.pages.setCurrentWidget(self.components_page)
            self.controls()
            self.notify(tr_text("Pencereye tıklayın. İptal etmek için Esc’ye basın.") if live else
                        tr_text("Penceredeki nesneye tıklayın. İptal etmek için Esc’ye basın."))
            if sys.platform.startswith("linux"):
                # Receive even a very brief click, without invoking the control underneath.
                if W.QApplication.platformName() != "xcb":
                    raise RuntimeError(tr_text("Pencere seçimi için X11 oturumu gerekiyor."))
                self.grabMouse(C.Qt.CrossCursor)
                if W.QWidget.mouseGrabber() is not self:
                    raise RuntimeError(tr_text("Fare seçimi başlatılamadı. Açık menüleri kapatıp tekrar deneyin."))
            else:
                self.pick_pressed = capture.adapter().point()[1]
                self.pick_has_fixture = False
                self.pick_timer.start()
        except Exception as error:
            self.cancel()
            self.report(str(error))

    def pick_tick(self):
        # Windows can change foreground windows during selection.
        try:
            platform = capture.adapter()
            point, pressed = platform.point()
            if platform.escape_pressed():
                self.cancel()
            elif pressed and not self.pick_pressed:
                self.finish_pick(point)
            elif self.session and self.session.process.poll() is None:
                if capture.pick_scope(self.session)[0]:
                    self.pick_has_fixture = True
                elif self.pick_has_fixture and self.isActiveWindow():
                    self.cancel()
            self.pick_pressed = pressed
        except Exception as error:
            self.cancel()
            self.report(str(error))

    def disarm_pick(self):
        self.pick_timer.stop()
        if W.QWidget.mouseGrabber() is self:
            self.releaseMouse()
        self.pick_armed = False

    def finish_pick(self, point):
        self.disarm_pick()
        self.job = TargetJob(point, self.session, self.pick_live)
        self.job.signals.done.connect(self.target_done)
        self.job.signals.failed.connect(self.scan_failed)
        self.controls()
        C.QThreadPool.globalInstance().start(self.job)

    def target_done(self, job, match):
        if job is not self.job:
            return
        self.job = None
        if job.cancelled.is_set():
            self.controls()
            return
        try:
            if not match:
                self.set_target(None)
                self.report(tr_text("Bu pencere desteklenmiyor. Erişim sunan bir laboratuvar penceresi seçin."))
                return
            session, title = match
            self.set_target(session)
            self.active_title = title
            if job.live:
                self.search.clear()
                self.role.setCurrentIndex(0)
                self.begin_live()
            else:
                self.pick_point = job.point
                self.run_scan(title)
        except Exception as error:
            self.report(str(error))
        finally:
            self.controls()

    def toggle_live(self):
        if self.pick_armed or self.live:
            self.cancel()
        else:
            self.arm_pick(live=True)

    def begin_live(self):
        self.cancel_value_check(announce=False)
        self.pages.setCurrentWidget(self.components_page)
        self.live = True
        self.clear_export()
        self.live_log = []
        self.live_seen.clear()
        self.scan_report = ScanReport()
        self.notify(tr_text("Canlı tarama başladı. Sekmeleri ve açılan pencereleri gezinebilirsiniz."), True)
        self.live_timer.start()
        self.live_tick()

    def live_tick(self):
        if self.live and self.job is None:
            self.run_scan(live_scope=self.session.titles)

    def stop_live(self):
        self.live = False
        self.live_timer.stop()
        if self.job:
            self.job.cancelled.set()
        if self.live_log:
            self.validation.setPlainText("\n".join("{} · {}".format(tr_text(CHANGES.get(action, action)), value)
                                                   for action, value in dict.fromkeys(self.live_log)))
            self.history.setCurrentWidget(self.validation)
        self.notify(tr_text("Canlı tarama durduruldu · {} nesne gözlemlendi.").format(len(self.live_seen)), True)
        self.live_log = []
        self.controls()

    def cancel(self):
        if self.value_check is not None:
            self.cancel_value_check()
        elif self.live:
            self.stop_live()
        elif self.job or self.pick_armed:
            if self.job and self.job.action:
                return
            if self.job:
                self.job.cancelled.set()
            self.pick_point = None
            self.disarm_pick()
            self.notify(tr_text("Tarama iptal edildi."), True)
            self.controls()

    def rebuild(self):
        self.findings = review_records(self.catalog.records)
        self.ambiguous_rows = {id(row) for row, code in self.findings if code == "ambiguous"}
        self.review_button.setVisible(bool(self.catalog.records))
        self.review_button.setText(tr_text("{} uyarı").format(len(self.findings)) if self.findings
                                   else tr_text("Kataloğu Kontrol Et"))
        selected = {key(record) for record in self.selected_records()}
        current = key(self.active_record) if self.active_record else None
        query = search_text(self.search.text().strip())
        kind = self.session.kind if self.session else None
        all_fixtures = self.repository_button.isChecked() or kind is None
        scope = [record for record in self.catalog.records if all_fixtures or record["fixture"] == kind]
        role = self.role.currentData() or ""
        role_signals = self.role.blockSignals(True)
        self.role.clear()
        self.role.addItem(tr_text("Tüm türler"), "")
        for name in sorted({display_role(record) for record in scope}, key=technical_type):
            self.role.addItem(technical_type(name), name)
        self.role.setCurrentIndex(max(0, self.role.findData(role)))
        role = self.role.currentData()
        self.role.blockSignals(role_signals)

        self.items = [record for record in scope if (not role or display_role(record) == role)
                      and (not query or query in search_text(" ".join(self.row_text(record, all_fixtures)
                          + (record["label"], record["window"], record["tab"], record["role"],
                             tr_text(ROLES.get(display_role(record), "")),
                             property_text(record["properties"].get("value", {"status": "unknown"}))))))]
        self.items.sort(key=object_order)
        self.table.blockSignals(True)
        self.table.setUpdatesEnabled(False)
        self.table.setSortingEnabled(False)
        self.table.clearContents()
        self.table.setRowCount(len(self.items))
        for index, record in enumerate(self.items):
            for column, value in enumerate(self.row_text(record, all_fixtures)):
                text = value.rsplit(" › ", 1)[-1] if column == 3 else value
                item = W.QTableWidgetItem(text)
                item.setData(C.Qt.UserRole, index)
                item.setToolTip(summary_alias(value) if column == ALIAS_COLUMN else value)
                item.setFlags(item.flags() & ~C.Qt.ItemIsEditable)
                self.table.setItem(index, column, item)
        self.table.setSortingEnabled(True)
        model = self.table.selectionModel()
        for row in range(self.table.rowCount()):
            record = self.record_at(row)
            identity = key(record)
            if identity in selected and id(record) not in self.ambiguous_rows:
                index = self.table.model().index(row, 0)
                model.select(index, C.QItemSelectionModel.Select | C.QItemSelectionModel.Rows)
                if identity == current:
                    model.setCurrentIndex(index, C.QItemSelectionModel.NoUpdate)
        self.table.setUpdatesEnabled(True)
        self.table.blockSignals(False)
        self.rebuild_navigation(query or role)
        if self.items:
            self.list_view.setCurrentWidget(self.table if self.flat_view else self.navigation)
        else:
            self.list_view.setCurrentWidget(self.empty)
            if query or role:
                title, message = tr_text("Eşleşen nesne yok"), tr_text("Aramayı temizleyin veya tür filtresini değiştirin.")
            elif self.session:
                title, message = tr_text("Bu hedef henüz taranmadı"), tr_text("Canlı Tarama’yı başlatın veya tıklayarak bir nesne ekleyin.")
            elif self.catalog.records:
                title, message = tr_text("Bu hedef için kayıt yok"), tr_text("Tüm hedefleri göster seçeneğiyle katalogdaki diğer nesnelere bakın.")
            else:
                title, message = tr_text("Nesne listesi boş"), tr_text("Canlı Tarama veya Tıklayarak Seç ile başlayın, ardından pencereye tıklayın.")
            self.empty_title.setText(title)
            self.empty_message.setText(message)
        for control in (self.collapse_button, self.expand_button):
            control.setEnabled(bool(self.items) and not self.flat_view)
        self.selection_changed()

    def remember_tree_branch(self, item, expanded):
        path = item.data(0, C.Qt.UserRole + 1)
        if path:
            self.tree_overrides[tuple(path)] = expanded

    def expand_tree(self, expanded):
        self.expand_all_default = expanded
        self.tree_overrides.clear()
        blocked = self.navigation.blockSignals(True)
        (self.navigation.expandAll if expanded else self.navigation.collapseAll)()
        self.navigation.blockSignals(blocked)

    def rebuild_navigation(self, filtered):
        blocked = self.navigation.blockSignals(True)
        self.navigation.clear()
        self.nav_items = {}
        groups = {(): self.navigation.invisibleRootItem()}
        for index, record in enumerate(self.items):
            title = record["window"] + " · " + capture.SUFFIX[record["fixture"]]
            scopes = [(title, "window")]
            scopes.extend((tab, "tab") for tab in record["tab"].split(" › ") if tab)
            if record["panel"]:
                scopes.append((record["panel"], "group"))
            parent = groups[()]
            path = ()
            active = self.open_tabs.get(title, "")
            for name, kind in scopes:
                path += (name,)
                if path not in groups:
                    prefix = " › ".join(path[1:])
                    if kind == "tab":
                        visible_name = scope_title(record, prefix)
                    elif kind == "window":
                        visible_name = scope_title(record) + " · " + capture.SUFFIX[record["fixture"]]
                    else:
                        visible_name = name
                    node = W.QTreeWidgetItem(parent, [visible_name, kind])
                    node.setFlags(node.flags() & ~C.Qt.ItemIsSelectable)
                    node.setData(0, C.Qt.UserRole + 1, path)
                    if kind != "group":
                        node.setData(0, C.Qt.UserRole + 2, (record["fixture"], record["window"], prefix))
                    node.setToolTip(0, name + (tr_text(" · Sağ tıklayarak katalog adını düzenle") if kind != "group" else ""))
                    font = node.font(0)
                    font.setBold(kind == "window" or (kind == "tab" and prefix == active))
                    node.setFont(0, font)
                    groups[path] = node
                parent = groups[path]
            if (record["role"] == "window" or (record["role"] == "tabitem" and record["tab"])
                    or (record["role"] == "group" and record["panel"])):
                parent.setFlags(parent.flags() | C.Qt.ItemIsSelectable)
                parent.setData(0, C.Qt.UserRole, index)
                parent.setToolTip(0, "{}\n{}".format(self.component_name(record), record["alias"]))
                self.nav_items[index] = parent
                continue
            name = self.component_name(record)
            node = W.QTreeWidgetItem(parent, [name, role_text(record)])
            node.setData(0, C.Qt.UserRole, index)
            node.setToolTip(0, "{}\n{}".format(name, record["alias"]))
            self.nav_items[index] = node
        for path, node in groups.items():
            if path:
                active = self.open_tabs.get(path[0], "").split(" › ")
                current_branch = len(path) > 1 and list(path[1:]) == active[:len(path) - 1]
                default = (bool(filtered or len(path) == 1 or current_branch)
                           if self.expand_all_default is None else self.expand_all_default)
                node.setExpanded(self.tree_overrides.get(path, default))
        self.navigation.blockSignals(blocked)

    def scope_menu(self, position):
        item = self.navigation.itemAt(position)
        scope = item.data(0, C.Qt.UserRole + 2) if item else None
        if not scope:
            return
        menu = W.QMenu(self)
        rename = menu.addAction(tr_text("Yeniden Adlandır…"))
        rename.setEnabled(not (self.job or self.live or self.pick_armed))
        navigate = None
        if scope[2] and self.session and self.session.action_path and scope[0] == self.session.kind:
            navigate = menu.addAction(material_icon("navigate", DARK["text"]), tr_text("Sekmeyi Aç"))
            navigate.setEnabled(rename.isEnabled())
        decision = menu.exec_(self.navigation.viewport().mapToGlobal(position))
        if decision == rename:
            self.rename_scope(tuple(scope))
        elif navigate is not None and decision == navigate:
            self.start_action({"window": scope[1]}, "navigate", scope[2])

    def rename_scope(self, scope):
        if self.job or self.live or self.pick_armed:
            return
        self.cancel_value_check(announce=False)
        fixture, window, prefix = scope
        record = next((item for item in self.catalog.records
                       if item["fixture"] == fixture and item["window"] == window), None)
        if not record:
            return
        name, ok = self.prompt_text(tr_text("Yeniden Adlandır"), tr_text("Katalogda görünecek ad"), scope_title(record, prefix))
        if not ok:
            return
        try:
            self.catalog.rename_scope(fixture, window, prefix, name)
        except ValueError as error:
            self.report(str(error))
            return
        self.clear_export()
        self.rebuild()
        self.notify(tr_text("Katalog adı ve otomatik Python adları güncellendi."), True)

    def rename_selected_scope(self):
        record = self.active_record
        if record and record["role"] in ("window", "tabitem"):
            self.rename_scope((record["fixture"], record["window"], record["tab"]))

    def navigation_selected(self):
        indices = {item.data(0, C.Qt.UserRole) for item in self.navigation.selectedItems()}
        current = self.navigation.currentItem()
        current_index = current.data(0, C.Qt.UserRole) if current else None
        blocked = self.table.blockSignals(True)
        self.table.clearSelection()
        model = self.table.selectionModel()
        for row in range(self.table.rowCount()):
            cell = self.table.item(row, 0)
            if cell.data(C.Qt.UserRole) in indices:
                index = self.table.model().index(row, 0)
                model.select(index, C.QItemSelectionModel.Select | C.QItemSelectionModel.Rows)
                if cell.data(C.Qt.UserRole) == current_index:
                    model.setCurrentIndex(index, C.QItemSelectionModel.NoUpdate)
        self.table.blockSignals(blocked)
        self.selection_changed()

    def sync_navigation_selection(self):
        blocked = self.navigation.blockSignals(True)
        self.navigation.clearSelection()
        for index in self.table.selectionModel().selectedRows():
            item = self.table.item(index.row(), 0)
            node = self.nav_items.get(item.data(C.Qt.UserRole)) if item else None
            if node is not None:
                node.setSelected(True)
                if index.row() == self.table.currentRow():
                    parent = node.parent()
                    while parent is not None and parent.isExpanded():
                        parent = parent.parent()
                    if parent is None:
                        self.navigation.setCurrentItem(node, 0, C.QItemSelectionModel.NoUpdate)
        self.navigation.blockSignals(blocked)

    def switch_component_view(self):
        self.flat_view = not self.flat_view
        self.view_button.setText(tr_text("Ağaç Görünümü") if self.flat_view else tr_text("Tablo Görünümü"))
        self.order_button.setVisible(self.flat_view)
        self.details.show()
        self.details_button.setText(tr_text("Ayrıntıları Gizle"))
        self.restore_split()
        if self.items:
            self.list_view.setCurrentWidget(self.table if self.flat_view else self.navigation)
        for control in (self.collapse_button, self.expand_button):
            control.setEnabled(bool(self.items) and not self.flat_view)

    def split_key(self):
        return "layout/table_share" if self.flat_view else "layout/tree_share"

    def restore_split(self):
        share = self.settings.value(self.split_key(), 60 if self.flat_view else 29, type=int)
        share = max(1, min(99, share))
        self.columns.setSizes([share * 10, (100 - share) * 10])

    def save_split(self):
        left, right = self.columns.sizes()
        if left and right:
            self.settings.setValue(self.split_key(), round(100 * left / (left + right)))

    @staticmethod
    def component_name(record):
        if record["role"] == "window":
            if "window" not in record.get("scope_names", {}):
                return record["label"]
            return scope_title(record) + " · " + capture.SUFFIX[record["fixture"]]
        if record["role"] == "tabitem" and record["tab"]:
            return scope_title(record, record["tab"])
        return naming_label(record) or record["label"] or record["alias"] or tr_text("(etiketsiz)")

    def row_text(self, record, all_fixtures):
        state = "ambiguous" if id(record) in self.ambiguous_rows else record["availability"]
        if state == "observed" and record["properties"].get("enabled", {}).get("value") is False:
            state = "disabled"
        window = scope_title(record)
        if all_fixtures:
            window += " · " + capture.SUFFIX[record["fixture"]]
        return (Studio.component_name(record), role_text(record), window,
                display_tab(record) or "—", record["panel"] or "—",
                record["alias"], tr_text(STATES.get(state, state)))

    def record_at(self, row):
        item = self.table.item(row, 0)
        return self.items[item.data(C.Qt.UserRole)] if item is not None else None

    def selected_records(self):
        return [self.record_at(index.row()) for index in self.table.selectionModel().selectedRows()]

    def select_key(self, identity):
        matches = [row for row in range(self.table.rowCount()) if key(self.record_at(row)) == identity]
        if len(matches) == 1:
            self.select_row(matches[0])
        elif len(matches) > 1:
            self.report(tr_text("Birden fazla satır aynı seçiciyi kullanıyor."))
        else:
            self.notify(tr_text("Bu nesneyi görmek için arama ve tür filtrelerini temizleyin."))

    def show_scan_report(self):
        report = self.scan_report
        entries = report.entries()
        counts = report.counts()
        dialog = StudioDialog(self, tr_text("Tarama Raporu"))
        dialog.setSizeGripEnabled(True)
        screen = self.windowHandle().screen().availableGeometry()
        dialog.resize(min(990, screen.width() - 40), min(620, screen.height() - 40))
        targets = label("  ·  ".join(sorted(report.windows)), "heading")
        targets.setWordWrap(True)
        dialog.content.addWidget(targets)
        stats = tr_text("{} nesne   ·   {} tur   ·   Toplam okuma {:.2f} sn   ·   Ortalama {:.0f} ms").format(
            len(entries), report.passes, report.seconds, report.seconds * 1000 / max(1, report.passes))
        if report.interrupted:
            stats = tr_text("Tarama kesildi") + "   ·   " + stats
        dialog.content.addWidget(label(stats, "muted"))
        providers = label("  ·  ".join(tr_text(SOURCES.get(s, s)) for s in sorted(report.sources)), "muted")
        providers.setWordWrap(True)
        dialog.content.addWidget(providers)
        body = W.QHBoxLayout()
        filters = W.QListWidget()
        filters.setAccessibleName(tr_text("Rapor filtresi"))
        filters.setStyleSheet("QListWidget::item { padding: 6px 8px; }")
        categories = [("", "Tüm nesneler"), ("unique", "Tekil seçici"), ("ambiguous", "Belirsiz seçici"),
                      ("missing", "Eksik veya genel etiket"), ("readonly", "Salt okunur"), ("hidden", "Gizli"),
                      ("partial", "Eksik liste veya tablo"), ("unsupported", "Temel veri desteklenmiyor")]
        categories.extend((level, "Güven · " + CONFIDENCE[level]) for level in ("high", "medium", "low", "unknown"))
        for code, title in categories:
            count = counts[code] if code else len(entries)
            item = W.QListWidgetItem("{}   ·   {}".format(tr_text(title), count), filters)
            item.setData(C.Qt.UserRole, code)
            item.setToolTip(item.text())
            if code and not count:
                item.setFlags(item.flags() & ~C.Qt.ItemIsEnabled)
        filters.setFixedWidth(min(300, filters.sizeHintForColumn(0) + 24))
        body.addWidget(filters)
        table = W.QTableWidget(len(entries), 4)
        table.setAccessibleName(tr_text("Tarama Raporu"))
        table.setHorizontalHeaderLabels([tr_text(s) for s in ("Nesne", "Tür", "Tanıma güveni", "Konum")])
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(max(31, table.fontMetrics().height() + 12))
        table.setSelectionMode(W.QAbstractItemView.SingleSelection)
        table.setSelectionBehavior(W.QAbstractItemView.SelectRows)
        table.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        header = table.horizontalHeader()
        header.setDefaultAlignment(C.Qt.AlignLeft | C.Qt.AlignVCenter)
        header.setSectionResizeMode(W.QHeaderView.Stretch)
        for column in (1, 2):
            header.setSectionResizeMode(column, W.QHeaderView.ResizeToContents)
        for row, entry in enumerate(entries):
            grade = entry.assessment.level
            values = (entry.name or tr_text("(etiketsiz)"), technical_type(entry.role),
                      tr_text(CONFIDENCE[grade]), entry.path)
            for column, value in enumerate(values):
                item = W.QTableWidgetItem(value)
                item.setToolTip(evidence_text(entry.assessment) if column == 2 else value)
                if column == 2:
                    color = {"high": "accent", "low": "warning", "ambiguous": "error"}.get(grade, "muted")
                    item.setForeground(G.QColor(DARK[color]))
                table.setItem(row, column, item)
        body.addWidget(table, 1)
        dialog.content.addLayout(body, 1)
        reason = label("", "muted")
        reason.setWordWrap(True)
        reason.setTextInteractionFlags(C.Qt.TextSelectableByMouse)
        dialog.content.addWidget(reason)
        footer = W.QHBoxLayout()
        note = label(tr_text("Her seçicinin son gözlemi gösterilir. Filtreler örtüşebilir."), "muted")
        note.setWordWrap(True)
        footer.addWidget(note, 1)
        footer.addWidget(button(tr_text("Kapat"), dialog.reject))
        go = button(tr_text("Nesneye Git"), dialog.accept, primary=True)
        footer.addWidget(go)
        dialog.content.addLayout(footer)

        def update_reason():
            entry = entries[table.currentRow()] if table.currentRow() >= 0 else None
            reason.setText(evidence_text(entry.assessment) if entry else tr_text("Eşleşen nesne yok"))
            go.setEnabled(bool(entry and "unique" in entry.flags))

        def filter_report():
            code = filters.currentItem().data(C.Qt.UserRole)
            first = None
            for row, entry in enumerate(entries):
                show = not code or code in entry.flags
                table.setRowHidden(row, not show)
                if show and first is None:
                    first = row
            if first is not None:
                table.setCurrentCell(first, 0)
                table.scrollToItem(table.item(first, 0))
            update_reason()

        filters.currentRowChanged.connect(filter_report)
        table.currentCellChanged.connect(update_reason)
        table.cellDoubleClicked.connect(lambda: go.click())
        filters.setCurrentRow(0)
        table.setFocus()
        if dialog.exec_() and go.isEnabled():
            entry = entries[table.currentRow()]
            self.search.clear()
            self.role.setCurrentIndex(0)
            self.select_key(entry.identity)
            if self.active_record and key(self.active_record) == entry.identity:
                if self.details.isHidden():
                    self.toggle_details()
                self.inspector.setCurrentWidget(self.properties)
        dialog.deleteLater()

    def show_review(self, findings):
        if not findings:
            self.notify(tr_text("Katalogda ad, seçici veya veri kapsamı uyarısı bulunamadı."))
            return
        dialog = StudioDialog(self, tr_text("Katalog kontrolü"))
        dialog.setSizeGripEnabled(True)
        screen = self.windowHandle().screen().availableGeometry()
        dialog.resize(min(880, screen.width() - 40), min(480, screen.height() - 40))
        header = W.QHBoxLayout()
        categories = W.QComboBox()
        categories.setAccessibleName(tr_text("Uyarı türü"))
        categories.addItem(tr_text("Tüm uyarılar"), "")
        for code in sorted({reason for _, reason in findings}):
            categories.addItem(tr_text(REVIEW[code][0]), code)
        header.addWidget(categories)
        header.addStretch()
        count = label("", "muted")
        header.addWidget(count)
        dialog.content.addLayout(header)
        table = W.QTableWidget(len(findings), 4)
        table.setAccessibleName(tr_text("Katalog kontrolü"))
        table.setHorizontalHeaderLabels([tr_text(name) for name in ("Uyarı", "Nesne", "Konum", "Python adı")])
        table.verticalHeader().hide()
        table.verticalHeader().setDefaultSectionSize(32)
        table.setSelectionMode(W.QAbstractItemView.SingleSelection)
        table.setSelectionBehavior(W.QAbstractItemView.SelectRows)
        table.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setShowGrid(False)
        table.horizontalHeader().setSectionResizeMode(W.QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(0, W.QHeaderView.ResizeToContents)
        table.horizontalHeader().setDefaultAlignment(C.Qt.AlignLeft | C.Qt.AlignVCenter)
        for index, (record, code) in enumerate(findings):
            path = " › ".join(filter(None, (self.row_text(record, True)[2], display_tab(record), record["panel"])))
            values = (tr_text(REVIEW[code][0]), self.component_name(record), path, record["alias"] or "—")
            for column, value in enumerate(values):
                cell = W.QTableWidgetItem(value)
                cell.setToolTip(value)
                table.setItem(index, column, cell)
        dialog.content.addWidget(table, 1)
        selected_name = W.QLineEdit()
        selected_name.setReadOnly(True)
        selected_name.setAccessibleName(tr_text("Python adı"))
        dialog.content.addWidget(selected_name)
        hint = label("", "muted")
        hint.setWordWrap(True)
        dialog.content.addWidget(hint)
        actions = W.QHBoxLayout()
        actions.addStretch()
        actions.addWidget(button(tr_text("Kapat"), dialog.reject))
        go = button(tr_text("Nesneye Git"), dialog.accept, primary=True)
        go.setDefault(True)
        actions.addWidget(go)
        dialog.content.addLayout(actions)

        def update_hint():
            if table.currentRow() >= 0:
                current, code = findings[table.currentRow()]
                selected_name.setText(current["alias"])
                selected_name.setCursorPosition(0)
                selected_name.setPlaceholderText(tr_text("Python adı"))
                hint.setText(tr_text(REVIEW[code][1]))

        def filter_rows():
            visible = []
            for index, (_, code) in enumerate(findings):
                hidden = categories.currentData() not in ("", code)
                table.setRowHidden(index, hidden)
                if not hidden:
                    visible.append(index)
            count.setText(tr_text("{} uyarı").format(len(visible)))
            table.setCurrentCell(visible[0], 0)
            update_hint()

        categories.currentIndexChanged.connect(filter_rows)
        table.currentCellChanged.connect(update_hint)
        table.cellDoubleClicked.connect(dialog.accept)
        filter_rows()
        table.setFocus()
        accepted = dialog.exec_()
        dialog.deleteLater()
        if not accepted:
            return
        record, code = findings[table.currentRow()]
        if not any(other is record for other in self.catalog.records):
            self.notify(tr_text("Katalog değişti. Önizlemeyi yenileyin."))
            return
        self.pages.setCurrentWidget(self.components_page)
        if self.session and record["fixture"] != self.session.kind:
            self.repository_button.setChecked(True)
        self.search.clear()
        self.role.setCurrentIndex(0)
        self.select_row(next(row for row in range(self.table.rowCount()) if self.record_at(row) is record))
        if self.details.isHidden():
            self.toggle_details()
        if code in ("missing_alias", "invalid_alias", "duplicate_alias"):
            self.focus_alias()
        elif code == "missing_label":
            self.suggest_name_button.setFocus()
        elif code == "ambiguous":
            self.inspector.setCurrentWidget(self.locator)
        else:
            self.inspector.setCurrentWidget(self.properties)
        self.notify(tr_text(REVIEW[code][1]))

    def select_row(self, row):
        self.table.setCurrentCell(row, 0, C.QItemSelectionModel.ClearAndSelect | C.QItemSelectionModel.Rows)
        cell = self.table.item(row, 0)
        if self.flat_view:
            self.table.scrollToItem(cell)
        else:
            node = self.nav_items.get(cell.data(C.Qt.UserRole))
            if node is not None:
                parent = node.parent()
                while parent is not None:
                    parent.setExpanded(True)
                    parent = parent.parent()
                self.navigation.scrollToItem(node)

    def selection_changed(self, *args):
        selection = self.selected_records()
        record = self.record_at(self.table.currentRow())
        if not any(record is item for item in selection):
            record = selection[0] if selection else None
        previous = self.active_record
        previous_identity = self.alias_draft_key()
        self.active_record = record
        is_tree = bool(record and record["role"] == "tree")
        changed = self.alias_draft_key() != previous_identity
        if changed:
            self.clear_alias_error()
        self.sync_navigation_selection()
        self.properties.clear()
        self.options.clear()
        if changed:
            self.option_search.clear()
        self.alias.setText(self.alias_drafts.get(self.alias_draft_key(), record["alias"]) if record else "")
        self.description.setText(record["description"] if record else "")
        selector = {}
        if record:
            selector["locator"] = record["locator"]
            selector["observation_address"] = record.get("observation", {}).get("address", {})
            selector["identity_candidates"] = record.get("identity_candidates", [])
        self.locator.setPlainText(json.dumps(selector, indent=2, ensure_ascii=False) if selector else "")
        self.detail_title.setText(self.component_name(record) if record else tr_text("Bir nesne seçin"))
        self.rename_scope_button.setVisible(bool(record and record["role"] in ("window", "tabitem")))
        self.breadcrumb.setText(" › ".join(filter(None, (scope_title(record), display_tab(record), record["panel"])))
                                if record else "")
        self.breadcrumb.setVisible(bool(self.breadcrumb.text()))
        if record:
            rating = assess(record, id(record) in self.ambiguous_rows)
            confidence = tr_text(CONFIDENCE[rating.level])
            self.detail_status.setText("  ·  ".join((role_text(record), self.row_text(record, False)[-1],
                                                      tr_text("Tanıma güveni") + " · " + confidence)))
            self.detail_status.setToolTip(evidence_text(rating))
            self.confidence_reason.setText(evidence_text(rating))
        else:
            self.detail_status.clear()
            self.confidence_reason.clear()
        self.confidence_reason.setVisible(bool(record))
        self.detail_status.setVisible(record is not None)
        self.summary_text.setText(self.read_feedback(record, summary=True) if record else
                                  tr_text("Taranan nesnelerin verileri burada görünür."))
        if record:
            props = record["properties"]
            fields = [(tr_text("Kaynak etiketi"), record["label"].strip() or "—"), (tr_text("Kaynak"), tr_text(SOURCES.get(record["source"], record["source"]))),
                      (tr_text("Tanıma güveni"), confidence),
                      (tr_text("Dayanak"), evidence_text(rating)),
                      (tr_text("Durum"), self.row_text(record, False)[-1]),
                      (tr_text("Seçici eşleşmesi"), tr_text("Belirsiz") if id(record) in self.ambiguous_rows else tr_text("Gözlemlenen kapsamda tekil"))]
            if record.get("display_label"):
                fields.append((tr_text("Katalog etiketi"), record["display_label"]))
            if "caption" in props:
                fields.append((tr_text("İlişkili etiket"), property_text(props["caption"])))
            if props.get("selection", {}).get("status") == "supported":
                values = props["selection"]["value"]
                selected_text = ", ".join(values) if isinstance(values, list) else str(values)
                fields.append((tr_text("Seçili seçenek"), selected_text or tr_text("Seçim yok")))
            if props.get("options", {}).get("status") == "supported":
                complete = props.get("options_coverage", {}).get("value") == "complete"
                option_source = props["options"].get("source")
                if option_source:
                    fields.append((tr_text("Seçenek kaynağı"), tr_text(SOURCES.get(option_source, option_source))))
                fields.append((tr_text("Seçenekler"), "{} · {}".format(len(props["options"]["value"]),
                                                               tr_text("Tam liste") if complete else tr_text("Kapsam doğrulanamadı"))))
            for name, value in fields:
                item = W.QTreeWidgetItem(self.properties, [tr_text(name), value])
                item.setToolTip(1, value)
            unavailable = []
            for field, name in FIELDS.items():
                if field in props and not (field == "options_coverage" and props[field].get("value") == "complete"):
                    value = property_text(props[field])
                    if props[field].get("status") != "supported":
                        unavailable.append((tr_text(name), value, props[field].get("source", "")))
                        continue
                    if field == "caption_method":
                        value = {"provider_relation": tr_text("Sağlayıcı ilişkisi"), "same_name_and_layout": tr_text("Ad ve yerleşim"),
                                 "adjacent_same_container": tr_text("Aynı kapsayıcıda bitişik etiket")}.get(value, value)
                    elif field == "apply_confirmation":
                        value = tr_text(APPLY_STATES.get(value, value))
                    elif field == "validation_state":
                        value = tr_text(VALIDATION_STATES.get(value, value))
                    elif field == "control_variant":
                        value = tr_text(ROLES.get(value, value))
                    source = props[field].get("source", "")
                    item = W.QTreeWidgetItem(self.properties, [tr_text(name), value])
                    if field in ("pid", "window_pid", "window_id"):
                        item.setToolTip(0, export_field_text(("properties", field))[1])
                    item.setToolTip(1, "{} · {}".format(value, tr_text(SOURCES.get(source, source))) if source else value)
                    samples = props[field].get("value") if field == "rendered_colors" else None
                    if isinstance(samples, dict) and props[field]["status"] == "supported":
                        item.setText(1, tr_text(SOURCES.get(source, source)))
                        for sample, hex_color in sorted(samples.items()):
                            if isinstance(hex_color, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", hex_color):
                                color_item = W.QTreeWidgetItem(item, [sample, "{} · {}".format(color_family(hex_color), hex_color)])
                                swatch = G.QPixmap(12, 12)
                                swatch.fill(G.QColor(hex_color))
                                color_item.setIcon(1, G.QIcon(swatch))
                        item.setExpanded(True)
                    family = props.get(field + "_family", {}) if field in COLORS else {}
                    if family.get("status") == "supported" and re.fullmatch(r"#[0-9a-fA-F]{6}", value):
                        swatch = G.QPixmap(12, 12)
                        swatch.fill(G.QColor(value))
                        item.setIcon(1, G.QIcon(swatch))
                        display = "{} · {}".format(family["value"], value)
                        if source:
                            display += " · " + tr_text(SOURCES.get(source, source))
                        item.setText(1, display)
                        item.setToolTip(1, display)
            if unavailable:
                group = W.QTreeWidgetItem(self.properties, [tr_text("Okunamayan alanlar"), str(len(unavailable))])
                for name, value, source in unavailable:
                    row = W.QTreeWidgetItem(group, [name, value])
                    row.setToolTip(1, tr_text(SOURCES.get(source, source)) or value)
            observation = record.get("observation", {})
            native = observation.get("provider_properties", {})
            if native:
                group = W.QTreeWidgetItem(self.properties, [tr_text("Sağlayıcı alanları"), str(len(native))])
                for field, prop in sorted(native.items()):
                    value = property_text(prop)
                    item = W.QTreeWidgetItem(group, [field, value])
                    item.setToolTip(1, value)
            visible = props.get("visible_options", {}).get("value", [])
            selected_values = props.get("selection", {}).get("value", [])
            source = props.get("options", {}).get("source", "")
            coverage = props.get("options_coverage", {}).get("value")
            aliases = option_names(record)
            self.option_source.setText(" · ".join(filter(None, (
                tr_text("Tam liste") if coverage == "complete" else tr_text("Kapsam doğrulanamadı"),
                tr_text(SOURCES.get(source, source))))))
            selected_item = None
            for title in (() if is_tree else props.get("options", {}).get("value", [])):
                item = W.QListWidgetItem(title)
                if title in selected_values:
                    font = item.font()
                    font.setBold(True)
                    item.setFont(font)
                    status = tr_text("Uygulamada seçili.")
                    selected_item = item
                else:
                    status = (tr_text("Son taramada görünüyordu.") if title in visible
                              else tr_text("Önceki taramada veya görünür alanın dışında gözlemlendi."))
                alias = aliases.get(title)
                item.setData(C.Qt.UserRole, alias)
                item.setToolTip("\n".join(filter(None, (title, alias, status))))
                self.options.addItem(item)
            if selected_item is not None:
                self.options.scrollToItem(selected_item)
        self.filter_options(self.option_search.text())
        self.populate_cells(record["properties"] if record and not is_tree else {})
        self.inspector.setTabVisible(self.inspector.indexOf(self.options_page), bool(self.options.count()))
        self.populate_target_tree(record if is_tree else None)
        has_tree = self.target_tree.topLevelItemCount() > 0
        self.inspector.setTabVisible(self.inspector.indexOf(self.target_tree), has_tree)
        if changed:
            if self.value_check is None:
                self.clear_action_feedback()
            if record and record["role"] == "window":
                self.inspector.setCurrentWidget(self.properties)
            elif has_tree:
                self.inspector.setCurrentWidget(self.target_tree)
            elif self.cells.rowCount():
                self.inspector.setCurrentWidget(self.data_page)
            elif self.options.count():
                self.inspector.setCurrentWidget(self.options_page)
            else:
                self.inspector.setCurrentWidget(self.summary_page)
        if record is not previous:
            self.configure_actions(record)
        self.action_header.arrange()
        self.controls()

    def populate_target_tree(self, record):
        tree = self.target_tree
        current = tree.currentItem()
        current_path = current.data(0, C.Qt.UserRole) if current else None
        tree.clear()
        if record is None:
            return
        props = record["properties"]
        selected = props.get("selection", {}).get("value", [])
        choices = props.get("options", {}).get("value", [])
        counts = Counter(choices)
        items = {"": tree.invisibleRootItem()}
        for path in choices:
            prefix = ""
            for part in path.split(" › "):
                branch = prefix + " › " + part if prefix else part
                if branch not in items:
                    item = W.QTreeWidgetItem(items[prefix], [part])
                    item.setToolTip(0, branch)
                    if branch in selected:
                        font = item.font(0)
                        font.setBold(True)
                        item.setFont(0, font)
                    if counts[branch] == 1:
                        item.setData(0, C.Qt.UserRole, branch)
                    items[branch] = item
                prefix = branch
        tree.expandAll()
        preferred = current_path if current_path in items else next(iter(selected), None)
        if preferred in items:
            tree.setCurrentItem(items[preferred])

    def copy_options(self):
        items = (self.options.item(index) for index in range(self.options.count()))
        values = [item.text() for item in items if not item.isHidden()]
        if values:
            W.QApplication.clipboard().setText("\n".join(values))
            self.notify(tr_text("{} seçenek panoya kopyalandı.").format(len(values)))

    def filter_options(self, text):
        query = search_text(text.strip())
        total = self.options.count()
        matches = 0
        for row in range(total):
            item = self.options.item(row)
            match = not query or query in search_text(item.text() + " " + (item.data(C.Qt.UserRole) or ""))
            item.setHidden(not match)
            matches += match
        self.copy_options_button.setEnabled(matches > 0)
        self.option_count.setText(tr_text("{} / {} seçenek").format(matches, total) if query else tr_text("{} seçenek").format(total))
        self.update_option_button()

    def record_actions(self, record):
        if id(record) in self.ambiguous_rows:
            return ()
        actions = capture.available_actions(self.session, record, with_tab_navigation=True)
        actions = tuple(action for action in actions if action != "verify")
        if "read" in actions and capture.check_fields(record):
            actions += ("check_value",)
        return actions

    def resize_action_editor(self):
        lines = min(4, self.action_text.blockCount())
        height = lines * self.action_text.fontMetrics().lineSpacing() + 2 * round(self.action_text.document().documentMargin()) + 4
        self.action_text.setFixedHeight(max(self.action_button.sizeHint().height(), height))

    def configure_actions(self, record):
        actions = self.record_actions(record)
        for action, tool in self.action_tools.items():
            tool.setVisible(action in actions)
        self.edit_action = next((action for action in ("text", "select", "value") if action in actions
                                and not (record["role"] == "tree" and action == "select")), "")
        action = self.edit_action
        self.action_panel.setVisible(bool(action))
        self.action_text.setVisible(action in ("text", "value"))
        self.action_choice.setVisible(action == "select")
        self.action_choice.clear()
        if action in ("text", "value"):
            self.action_hint.setText(tr_text("Metni değiştir") if action == "text" else tr_text("Yeni değer"))
            self.action_text.setPlainText(str(record["properties"]["value"].get("value", "")))
            self.action_button.setText(tr_text("Metni Uygula") if action == "text" else tr_text("Değeri Uygula"))
        elif action == "select":
            self.action_hint.setText(tr_text("Seçenek seç"))
            values = record["properties"]["options"]["value"]
            counts = Counter(values)
            self.action_choice.addItems([value for value in values if counts[value] == 1])
            selected = record["properties"].get("selection", {}).get("value", [])
            if selected:
                self.action_choice.setCurrentText(selected[0] if isinstance(selected, list) else str(selected))
            self.action_button.setText(tr_text("Seçimi Uygula"))
    def choose_action(self, action):
        if action == "check_value" and self.active_record:
            if self.active_record["role"] in ("list", "combobox", "table", "tree"):
                self.start_action(self.active_record, "read", "", check_prompt=True)
            else:
                self.prompt_value_check(self.active_record)
        elif action in ("select", "expand", "collapse") and self.active_record and self.active_record["role"] == "tree":
            self.apply_tree_action(action)
        elif action in ("text", "value"):
            self.cancel_value_check(announce=False)
            self.action_panel.show()
            self.action_text.setFocus()
            self.action_text.selectAll()
        elif action == "select":
            self.cancel_value_check(announce=False)
            self.action_panel.show()
            self.action_choice.setFocus()
            self.action_choice.showPopup()
        elif self.active_record and action in self.record_actions(self.active_record):
            self.start_action(self.active_record, action, "")

    def update_option_button(self):
        can_select = "select" in self.record_actions(self.active_record)
        self.apply_option_button.setVisible(can_select)
        item = self.options.currentItem()
        enabled = bool(can_select and item and item.isSelected() and not item.isHidden()
                       and not (self.job or self.live or self.pick_armed))
        if enabled:
            enabled = self.active_record["properties"]["options"]["value"].count(item.text()) == 1
        self.apply_option_button.setEnabled(enabled)

    def apply_list_option(self):
        if self.apply_option_button.isEnabled():
            self.start_action(self.active_record, "select", self.options.currentItem().text())

    def apply_tree_action(self, action):
        record = self.active_record
        if not record or record["role"] != "tree" or action not in self.record_actions(record):
            return
        self.inspector.setCurrentWidget(self.target_tree)
        item = self.target_tree.currentItem()
        path = item.data(0, C.Qt.UserRole) if item else None
        if not path:
            self.target_tree.setFocus()
            self.show_action_feedback(tr_text("Ağaçta tekil bir düğüm seçin."), warning=True)
        elif action != "select" and not item.childCount():
            self.show_action_feedback(tr_text("Çocukları olan bir dal seçin."), warning=True)
        else:
            self.start_action(record, action, path)

    def run_component_action(self):
        record = self.active_record
        actions = self.record_actions(record)
        action = self.edit_action
        if action not in actions:
            return
        value = ""
        if action in ("text", "value"):
            value = self.action_text.toPlainText()
        elif action == "select":
            if self.action_choice.currentIndex() < 0:
                self.notify(tr_text("Tekil bir seçenek seçin."))
                return
            value = self.action_choice.currentText()
        self.start_action(record, action, value)

    def start_action(self, record, action, value, *, check_prompt=False):
        if not self.session or self.job or self.live or self.pick_armed:
            return
        self.cancel_value_check(announce=False)
        if action != "read":
            self.clear_export()
        title = record["window"] + " · " + capture.SUFFIX[self.session.kind] if action == "read" else None
        self.job = ScanJob(self.session, title, (record, action, value), check_prompt=check_prompt)
        self.job.signals.done.connect(self.scan_done)
        self.job.signals.failed.connect(self.scan_failed)
        self.show_action_feedback(tr_text("Değer okunuyor…" if action == "read" else "İşlem uygulanıyor…"))
        self.controls()
        C.QThreadPool.globalInstance().start(self.job)

    def prompt_value_check(self, record):
        fields = capture.check_fields(record)
        if not fields:
            self.show_action_feedback(tr_text("Kontrol edilebilen alan bulunamadı."), warning=True)
            return
        dialog = StudioDialog(self, tr_text("Kontrol"))
        form = W.QFormLayout()
        field = W.QComboBox()
        names = {"value": "Değer", "selected": "İşaret veya seçim durumu", "selection": "Seçili seçenek",
                 "applied_value": "Doğrulanan son değer", "table_row": "Tabloda satır eşleşmesi"}
        role = record["role"]
        if role in ("tabitem", "toggle"):
            names["selected"] = "Sekme durumu" if role == "tabitem" else "Açık/kapalı durumu"
        for key in fields:
            field.addItem(tr_text(names.get(key) or FIELDS[key]), key)
        expected = ActionEditor()
        expected.setFixedHeight(54)
        expected.setAccessibleName(tr_text("Beklenen değer"))
        expected.setToolTip(tr_text("Enter uygular. Shift+Enter yeni satır ekler."))
        seconds = W.QSpinBox()
        seconds.setRange(1, 120)
        seconds.setValue(2)
        seconds.setSuffix(tr_text(" sn"))
        props = record["properties"]
        editors = W.QStackedWidget()
        editors.addWidget(expected)
        special = {}

        for name in fields:
            current = props.get(name, {}).get("value")
            if isinstance(current, bool):
                state = W.QComboBox()
                for option, value in zip(check_states(record, name), (True, False)):
                    state.addItem(tr_text(option), value)
                state.setCurrentIndex(0 if current else 1)
                special[name] = state, state.currentData
            elif name == "validation_state":
                state = W.QComboBox()
                for value, title in VALIDATION_STATES.items():
                    state.addItem(tr_text(title), value)
                state.setCurrentIndex(max(0, state.findData(current)))
                special[name] = state, state.currentData

        if "value" in fields:
            current = props["value"]["value"]
            current_date = C.QDate.fromString(current, C.Qt.ISODate) if role == "date" and isinstance(current, str) else C.QDate()
            if current_date.isValid():
                date = W.QDateEdit(calendarPopup=True)
                date.setDisplayFormat("yyyy-MM-dd")
                date.setDate(current_date)
                special["value"] = date, lambda: date.date().toString(C.Qt.ISODate)
            elif role == "spinbox" and type(current) is int:
                number = W.QSpinBox()
                low = props.get("minimum", {}).get("value", -2147483648)
                high = props.get("maximum", {}).get("value", 2147483647)
                number.setRange(int(low), int(high))
                number.setValue(current)
                special["value"] = number, number.value
            elif role in ("spinbox", "slider") and type(current) in (int, float):
                decimal = W.QLineEdit(str(current))
                decimal.setMaxLength(64)
                decimal.setInputMethodHints(C.Qt.ImhFormattedNumbersOnly)
                decimal.setToolTip(tr_text("Sayı girin. Ondalık ayırıcı olarak nokta veya virgül kullanın."))
                special["value"] = decimal, lambda: capture.prepare_expected(record, "value", decimal.text())

        options = props.get("options", {}).get("value") or []
        selected = props.get("selection", {}).get("value") or []
        if "selection" in fields and options and len(selected) <= 1:
            choice = ObjectTypeFilter()
            choice.addItem(tr_text("Seçim yok"), None)
            for option in dict.fromkeys(options):
                choice.addItem(option, option)
            if selected:
                choice.setCurrentIndex(max(0, choice.findData(selected[0])))
            choice.setAccessibleName(tr_text("Beklenen seçenek"))
            special["selection"] = choice, lambda: [choice.currentData()] if choice.currentIndex() > 0 else []

        if "table_row" in fields:
            table_fields = {}
            column_area = W.QScrollArea(widgetResizable=True)
            column_form = W.QWidget()
            column_rows = W.QFormLayout(column_form)
            column_rows.addRow(label(tr_text("Bir satırda eşleşmesi gereken sütunları işaretleyin."), "muted"))
            for header in capture.table_columns(props):
                include = W.QCheckBox(header)
                cell = W.QLineEdit(placeholderText=tr_text("Beklenen değer"))
                cell.setAccessibleName(header)
                cell.setEnabled(False)
                include.toggled.connect(cell.setEnabled)
                column_rows.addRow(include, cell)
                table_fields[header] = (include, cell)
            column_area.setWidget(column_form)
            column_area.setFixedHeight(min(225, 48 + len(table_fields) * 31))

            def table_value():
                values = {header: cell.text() for header, (include, cell) in table_fields.items() if include.isChecked()}
                if not values:
                    raise ValueError("En az bir sütun seçin.")
                return values

            special["table_row"] = column_area, table_value

        for editor, _ in special.values():
            if not editor.accessibleName():
                editor.setAccessibleName(tr_text("Beklenen değer"))
            editors.addWidget(editor)

        def show_editor():
            page = special[field.currentData()][0] if field.currentData() in special else expected
            editors.setCurrentWidget(page)
            editors.setFixedHeight(min(page.maximumHeight(), max(page.minimumHeight(), page.sizeHint().height())))

        field.currentIndexChanged.connect(show_editor)
        preferred = {
            "toggle": "selected", "checkbox": "selected", "radio": "selected", "tabitem": "selected",
            "button": "enabled", "table": "table_row", "combobox": "selection", "list": "selection",
            "tree": "selection",
        }.get(role, "value")
        if preferred in fields:
            field.setCurrentIndex(field.findData(preferred))
        show_editor()
        form.addRow(tr_text("Kontrol edilecek alan"), field)
        form.addRow(tr_text("Beklenen değer"), editors)
        form.addRow(tr_text("Bekleme süresi"), seconds)
        dialog.content.addLayout(form)
        error = label("", "notice")
        error.hide()
        dialog.content.addWidget(error)
        field.currentIndexChanged.connect(error.hide)
        if "table_row" in fields:
            for include, _ in table_fields.values():
                include.toggled.connect(error.hide)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Ok | W.QDialogButtonBox.Cancel)
        buttons.button(W.QDialogButtonBox.Ok).setText(tr_text("Kontrol"))
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr_text("İptal"))
        dialog.content.addWidget(buttons)

        def accept(preview=False):
            name = field.currentData()
            try:
                if name in special:
                    value = special[name][1]()
                else:
                    value = capture.prepare_expected(record, name, expected.toPlainText())
                error.hide()
                if preview:
                    self.preview_check(dialog, record, name, value, seconds.value())
                    return
            except ValueError as problem:
                error.setText(tr_text(str(problem)))
                error.show()
                C.QTimer.singleShot(5000, error.hide)
                return
            self.start_value_check(record, name, value, seconds.value())
            dialog.accept()

        if record["fixture"] in ("qt", "javafx", "swing") and id(record) not in self.ambiguous_rows:
            code = buttons.addButton(tr_text("Test kodu"), W.QDialogButtonBox.ActionRole)
            code.setAutoDefault(False)
            code.setToolTip(tr_text("Bu kontrolü çalıştırmadan Python ve SikuliX kodunu göster."))
            code.clicked.connect(lambda: accept(preview=True))
        buttons.accepted.connect(accept)
        expected.submitted.connect(accept)
        buttons.rejected.connect(dialog.reject)
        active_editor = editors.currentWidget()
        active_editor.setFocus()
        if isinstance(active_editor, W.QLineEdit):
            active_editor.selectAll()
        dialog.exec_()

    def preview_check(self, parent, record, field, expected, seconds):
        snippet = check_script(record, field, expected, seconds)
        dialog = StudioDialog(parent, tr_text("Test kodu") + " · Python / SikuliX")
        dialog.resize(min(self.width(), 760), min(self.height(), 520))
        mode = W.QComboBox()
        mode.setAccessibleName(tr_text("Kod biçimi"))
        mode.addItem(tr_text("Mevcut oturum · Seçici dahil"), "session")
        if valid_alias(record["alias"]) and sum(r["alias"] == record["alias"] for r in self.catalog.records) == 1:
            mode.addItem(tr_text("Mevcut oturum · Katalog değişkeni"), "catalog")
        if record["locator"]["window"] == "Settings Window":
            mode.addItem(tr_text("Tam betik · Yeni laboratuvar oturumu"), "standalone")
        hint = label("", "muted")
        hint.setWordWrap(True)
        source = editor()
        source.setStyleSheet("QPlainTextEdit { font-family: monospace; padding: 6px; }")
        source.setAccessibleName(tr_text("Test kodu"))
        dialog.content.addWidget(mode)
        dialog.content.addWidget(hint)
        dialog.content.addWidget(source, 1)
        actions = W.QHBoxLayout()
        actions.addStretch()
        actions.addWidget(button(tr_text("Kapat"), dialog.reject))

        def copy_code():
            W.QApplication.clipboard().setText(source.toPlainText())
            copy.setText(tr_text("Kopyalandı"))

        copy = button(tr_text("Kodu kopyala"), copy_code, primary=True)
        actions.addWidget(copy)
        dialog.content.addLayout(actions)

        def refresh():
            selected = mode.currentData()
            hints = {
                "standalone": "Yeni bir pencere açılır. Önceki değişiklikler taşınmaz. "
                              "OBJECT_STUDIO_CHECKOUT paket klasörünü göstermelidir.",
                "session": "Kodu açık bir Fixture oturumunda, with bloğunun içine yapıştırın. "
                           "Oturum değişkeninin adı session olmalıdır.",
                "catalog": "Temel alanlarla dışa aktardığınız kataloğu objects adıyla içe aktarın. "
                           "Bu kodu session bloğuna ekleyin.",
            }
            hint.setText(tr_text(hints[selected]))
            source.setPlainText(snippet if selected == "session" else check_script(record, field, expected, seconds, selected))
            copy.setText(tr_text("Kodu kopyala"))

        mode.currentIndexChanged.connect(refresh)
        refresh()
        copy.setFocus()
        dialog.exec_()

    def start_value_check(self, record, field, expected, seconds):
        if not self.session or self.job or self.live or self.pick_armed or field not in capture.check_fields(record):
            return
        self.cancel_value_check(announce=False)
        worker = self.value_check = ValueCheck(self.session, record, field, expected, seconds)
        worker.signals.done.connect(self.value_check_done)
        worker.signals.failed.connect(self.value_check_failed)
        self.show_action_feedback(tr_text("{} · Beklenen değer bekleniyor…").format(self.component_name(record)),
                                  waiting=True)
        self.controls()
        C.QThreadPool.globalInstance().start(worker)

    def cancel_value_check(self, *, announce=True):
        worker = self.value_check
        if worker is not None:
            self.value_check = None
            worker.cancelled.set()
            self.clear_action_feedback()
            self.controls()
            if announce:
                self.notify(tr_text("Kontrol iptal edildi."), True)

    def value_check_done(self, worker, result):
        if worker is not self.value_check:
            return
        self.value_check = None
        matched, observation = result
        name = self.component_name(worker.record)
        actual = check_value_text(worker.record, worker.field, observation)
        if matched:
            message = tr_text("{} · Eşleşen değer · {}").format(name, actual)
        else:
            expected = check_value_text(worker.record, worker.field, {"status": "supported", "value": worker.expected})
            message = tr_text("{} · Süre doldu · Beklenen: {} · Son okunan: {}").format(name, expected, actual)
        self.show_action_feedback(message, warning=not matched)
        if matched:
            self.notify(message, True)
        else:
            self.report(message)
        self.controls()

    def value_check_failed(self, worker, error):
        if worker is not self.value_check:
            return
        self.value_check = None
        message = "{} · {}".format(self.component_name(worker.record), error_text(error))
        self.show_action_feedback(message, warning=True)
        self.report(message)
        self.controls()

    def clear_action_feedback(self):
        self.feedback_timer.stop()
        self.action_feedback_row.hide()

    def show_action_feedback(self, message, warning=False, waiting=False):
        feedback = self.action_feedback
        if feedback.property("warning") != warning:
            feedback.setProperty("warning", warning)
            feedback.style().unpolish(feedback)
            feedback.style().polish(feedback)
        feedback.setText(message)
        self.cancel_check_button.setVisible(waiting)
        self.action_feedback_row.show()
        if waiting:
            self.feedback_timer.stop()
        else:
            self.feedback_timer.start()

    @staticmethod
    def read_feedback(record, summary=False):
        if not record:
            return tr_text("Okunabilir değer bulunamadı.")
        props = record["properties"]
        role = record["role"]
        if role == "window":
            keys = ("window_x", "window_y", "window_width", "window_height")
            bounds = [props.get(field, {}).get("value") for field in keys]
            if all(value is not None for value in bounds):
                return tr_text("Pencere · ({}, {}) · {} × {}").format(*bounds)
            return props.get("window_title", {}).get("value", record["label"])
        if role == "group" and props.get("region", {}).get("status") == "supported":
            return tr_text("Grup bölgesi · ({}, {}) · {} × {}").format(*props["region"]["value"])
        if role == "tabitem":
            selected = capture.check_observation(record, "selected", None)
            if selected.get("status") == "supported":
                state = check_value_text(record, "selected", selected)
                return state if summary else tr_text("Okundu · ") + state
        if role == "button" and props.get("enabled", {}).get("status") == "supported":
            state = check_value_text(record, "enabled", props["enabled"])
            return state if summary else tr_text("Okundu · ") + state
        colors = props.get("rendered_colors", {})
        if role == "canvas" and colors.get("status") == "supported":
            message = tr_text("Çizimden okunan renkler · ") + "  ·  ".join(
                "{} {} ({})".format(name, color_family(code), code) for name, code in colors["value"].items())
            return message if summary else tr_text("Okundu · ") + message
        selected = props.get("selected", {})
        if role in ("checkbox", "radio", "toggle") and selected.get("status") == "supported":
            if role == "checkbox":
                state = tr_text("İşaretli") if selected["value"] else tr_text("İşaretli değil")
            elif role == "radio":
                state = tr_text("Seçili") if selected["value"] else tr_text("Seçili değil")
            else:
                state = tr_text("Açık") if selected["value"] else tr_text("Kapalı")
                text = props.get("display_text", {}).get("value")
                if text:
                    state += " · " + text
            return (tr_text("Durum · ") if summary else tr_text("Okundu · ")) + state
        if role in ("list", "combobox", "tree"):
            results = []
            options = props.get("options", {})
            if options.get("status") == "supported":
                complete = props.get("options_coverage", {}).get("value") == "complete"
                results.append(tr_text("{} seçenek{}").format(len(options["value"]), "" if complete else tr_text(" gözlemlendi")))
            selection = props.get("selection", {})
            if selection.get("status") == "supported":
                values = selection["value"]
                results.append(tr_text("Seçili seçenek · ") + ", ".join(values) if values else tr_text("Seçim yok"))
            if props.get("unit_for", {}).get("status") == "supported":
                results.append(tr_text("Birim şu değere ait") + " · " + property_text(props["unit_for"]))
            if results:
                return ("" if summary else tr_text("Okundu · ")) + " · ".join(results)
        cells = props.get("cells", {})
        if role == "table" and cells.get("status") == "supported":
            rows = property_text(props.get("rows", {"status": "unknown"}))
            columns = property_text(props.get("columns", {"status": "unknown"}))
            return ("" if summary else tr_text("Okundu · ")) + tr_text("{} satır × {} sütun · {} hücre").format(
                rows, columns, len(cells["value"]))
        for field in ("value", "selected", "selection"):
            data = props.get(field, {})
            if data.get("status") == "supported":
                value = property_text(data)
                unit = props.get("measurement_unit", {})
                if field == "value" and unit.get("status") == "supported":
                    value += " " + property_text(unit)
                return (tr_text("Değer · ") if summary else tr_text("Okunan değer · ")) + value
        return tr_text("Okunabilir değer bulunamadı.")

    def reveal_window(self):
        record = self.active_record
        if not record or not self.reveal_button.isEnabled():
            return
        self.cancel_value_check(announce=False)
        self.highlight.hide()
        title = record["window"] + " · " + capture.SUFFIX[self.session.kind]
        self.job = ScanJob(self.session, title, (record, "highlight", str(self.highlight_ms)))
        self.job.signals.done.connect(self.scan_done)
        self.job.signals.failed.connect(self.scan_failed)
        self.notify(tr_text("Nesnenin ekran konumu doğrulanıyor…"))
        self.controls()
        C.QThreadPool.globalInstance().start(self.job)

    def show_highlight(self, target, title, snapshot):
        rows, _, window_rect, _ = snapshot
        matches = [(row, rect) for row, rect, _ in rows if key(row) == key(target)]
        if len(matches) != 1 or matches[0][0]["properties"].get("visible", {}).get("value") is not True:
            self.notify(tr_text("Nesne açık sekmede tekil ve görünür olarak doğrulanamadı."))
            return
        rect = matches[0][1]
        if not rect or not window_rect:
            self.notify(tr_text("Nesnenin ekrandaki sınırları okunamadı."))
            return
        left, top = max(rect[0], window_rect[0]), max(rect[1], window_rect[1])
        right = min(rect[0] + rect[2], window_rect[0] + window_rect[2])
        bottom = min(rect[1] + rect[3], window_rect[1] + window_rect[3])
        bounds = tuple(round(value) for value in (left, top, right - left, bottom - top))
        if min(bounds[2:]) <= 0:
            self.notify(tr_text("Nesne pencerenin görünür alanında bulunamadı."))
            return
        platform = capture.adapter()
        try:
            if (not getattr(self.session, "preloader", False) and not platform.show_window(self.session, title)
                    and platform.pick_scope(self.session)[0] != title):
                self.notify(tr_text("Pencere öne getirilemedi."))
                return
            self.highlight.timer.setInterval(self.highlight_ms)
            self.highlight.show_bounds(bounds, platform)
            self.active_title = title
            self.notify(tr_text("Gösteriliyor · ") + self.component_name(target))
        except (RuntimeError, OSError) as error:
            self.highlight.hide()
            self.report(str(error))

    def copy_alias(self):
        if self.active_record and self.active_record["alias"]:
            W.QApplication.clipboard().setText(self.active_record["alias"])
            self.notify(tr_text("Python adı panoya kopyalandı."))

    def focus_alias(self):
        if self.active_record and self.alias.isEnabled():
            if self.details.isHidden():
                self.toggle_details()
            self.alias.setFocus()
            self.alias.selectAll()

    def eventFilter(self, watched, event):
        if self.pick_armed and sys.platform.startswith("linux"):
            if event.type() == C.QEvent.MouseButtonPress:
                over_cancel = self.live_button.rect().contains(self.live_button.mapFromGlobal(event.globalPos()))
                if event.button() == C.Qt.LeftButton and not over_cancel:
                    try:
                        self.finish_pick(capture.adapter().point()[0])
                    except Exception as error:
                        self.cancel()
                        self.report(str(error))
                else:
                    self.cancel()
                return True
            if event.type() == C.QEvent.ApplicationDeactivate:
                self.cancel()
        if (watched is getattr(self, "alias", None)
                and event.type() in (C.QEvent.KeyPress, C.QEvent.ShortcutOverride)
                and event.key() == C.Qt.Key_Escape and self.alias_draft_key() in self.alias_drafts):
            event.accept()
            if event.type() == C.QEvent.KeyPress:
                self.discard_alias()
            return True
        if (event.type() == C.QEvent.MouseButtonPress and isinstance(watched, W.QWidget)
                and watched.window() is self and self.is_blank_surface(watched)):
            focus = W.QApplication.focusWidget()
            if isinstance(focus, W.QLineEdit):
                focus.deselect()
            elif isinstance(focus, (W.QPlainTextEdit, W.QTextEdit)):
                cursor = focus.textCursor()
                cursor.clearSelection()
                focus.setTextCursor(cursor)
            self.header_title.setFocus(C.Qt.MouseFocusReason)
        return super().eventFilter(watched, event)

    @staticmethod
    def is_blank_surface(widget):
        if isinstance(widget, W.QLabel):
            return widget.textInteractionFlags() == C.Qt.NoTextInteraction
        return (type(widget) in (Studio, CaptionBar, W.QWidget, W.QFrame)
                and not isinstance(widget.parentWidget(), W.QAbstractScrollArea))

    def reset_order(self):
        self.table.sortItems(-1, C.Qt.AscendingOrder)
        self.rebuild()

    def populate_cells(self, props):
        rows = props.get("rows", {}).get("value")
        columns = props.get("columns", {}).get("value")
        headers = props.get("headers", {}).get("value", [])
        measured = {(cell["row"], cell["column"]): cell["label"]
                    for cell in props.get("cells", {}).get("value", [])
                    if type(cell.get("row")) is int and type(cell.get("column")) is int}
        # Allocate only the observed coordinate range. Unsupported or very large
        # providers must not make the Inspector allocate their reported matrix.
        row_ids = list(range(rows)) if type(rows) is int and 0 <= rows <= 500 else sorted({r for r, _ in measured})
        column_ids = (list(range(columns)) if type(columns) is int and 0 <= columns <= 100
                      else sorted({c for _, c in measured}))
        self.cells.setSortingEnabled(False)
        self.cells.clear()
        self.cells.setColumnCount(len(column_ids) + 1)
        self.cells.setRowCount(len(row_ids))
        self.cells.setHorizontalHeaderLabels([tr_text("Satır")] + [headers[c] if c < len(headers) else tr_text("Sütun {}").format(c + 1)
                                                          for c in column_ids])
        for displayed, source in enumerate(row_ids):
            self.cells.setItem(displayed, 0, DataItem(str(source + 1)))
            for view_col, source_col in enumerate(column_ids, 1):
                if (source, source_col) in measured:
                    item = DataItem(measured[(source, source_col)])
                    item.setData(C.Qt.UserRole, (source, source_col))
                    item.setToolTip(item.text())
                    self.cells.setItem(displayed, view_col, item)
        header = self.cells.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(W.QHeaderView.Interactive)
        self.cells.resizeColumnsToContents()
        if len(column_ids) > 1:
            wide_column = max(range(1, self.cells.columnCount()), key=self.cells.columnWidth)
            if len(column_ids) <= 5:
                for column in range(1, self.cells.columnCount()):
                    self.cells.setColumnWidth(column, max(96, self.cells.columnWidth(column)))
            header.setSectionResizeMode(wide_column, W.QHeaderView.Stretch)
        self.cells.sortItems(0, C.Qt.AscendingOrder)
        self.cells.setSortingEnabled(True)
        expected = rows * columns if type(rows) is int and type(columns) is int else None
        self.data_summary.setText(tr_text("{} / {} hücre · {}").format(
            len(measured), expected if expected is not None else "?",
            tr_text("Tam") if expected is not None and len(measured) == expected else tr_text("Kısmi veya doğrulanamadı")))
        self.data_row.setMaximum(max(1, rows or max(row_ids, default=-1) + 1))
        self.data_column.setMaximum(max(1, columns or max(column_ids, default=-1) + 1))
        self.inspector.setTabVisible(self.inspector.indexOf(self.data_page), expected is not None or bool(measured))

    def locate_cell(self):
        coordinate = (self.data_row.value() - 1, self.data_column.value() - 1)
        for row in range(self.cells.rowCount()):
            for column in range(1, self.cells.columnCount()):
                item = self.cells.item(row, column)
                if item is not None and item.data(C.Qt.UserRole) == coordinate:
                    self.cells.setCurrentItem(item)
                    self.cells.scrollToItem(item)
                    return
        self.notify(tr_text("Bu hücre okunamadı."))

    def copy_cell(self):
        item = self.cells.currentItem()
        if item is None or item.data(C.Qt.UserRole) is None:
            self.notify(tr_text("Kopyalamak için okunmuş bir veri hücresi seçin."))
            return
        W.QApplication.clipboard().setText(item.text())
        self.notify(tr_text("Hücre değeri panoya kopyalandı."))

    def copy_table(self, kind):
        headers = [self.cells.horizontalHeaderItem(i).text() for i in range(self.cells.columnCount())]
        rows = [[self.cells.item(r, c).text() if self.cells.item(r, c) is not None else None
                 for c in range(len(headers))] for r in range(self.cells.rowCount())]
        if not rows:
            return
        if kind == "csv":
            stream = io.StringIO()
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(headers)
            writer.writerows(rows)
            payload = stream.getvalue()
        else:
            payload = json.dumps({"headers": headers, "rows": rows}, ensure_ascii=False, indent=2)
        W.QApplication.clipboard().setText(payload)
        self.notify(tr_text("{} panoya kopyalandı.").format(kind.upper()))

    def alias_draft_key(self):
        if self.active_record is None:
            return None
        return id(self.active_record) if id(self.active_record) in self.ambiguous_rows else key(self.active_record)

    def edit_alias_draft(self, text):
        record = self.active_record
        if record is not None:
            self.clear_alias_error()
            identity = self.alias_draft_key()
            if text == record["alias"]:
                self.alias_drafts.pop(identity, None)
            else:
                self.alias_drafts[identity] = text
            self.update_alias_controls()

    def update_alias_controls(self):
        dirty = self.alias_draft_key() in self.alias_drafts
        for control in (self.apply_alias_button, self.discard_alias_button):
            control.setEnabled(dirty and self.alias.isEnabled())
        state = "error" if self.alias_error_timer.isActive() else "dirty" if dirty else "clean"
        if self.alias.property("editState") != state:
            self.alias.setProperty("editState", state)
            self.alias.style().unpolish(self.alias)
            self.alias.style().polish(self.alias)
            self.alias.update()

    def show_alias_error(self, message):
        self.alias_error_timer.start()
        self.update_alias_controls()
        tip = self.alias_error_tip
        origin = self.alias.mapTo(self.details, C.QPoint(0, self.alias.height() + 3))
        width = min(tip.fontMetrics().horizontalAdvance(message) + 28, self.details.width() - origin.x() - 10)
        tip.setText(message)
        tip.setGeometry(origin.x(), origin.y(), width, tip.heightForWidth(width))
        tip.show()
        tip.raise_()

    def clear_alias_error(self):
        if not self.alias_error_tip.isHidden():
            self.alias_error_timer.stop()
            self.alias_error_tip.hide()
            self.update_alias_controls()

    def apply_alias(self):
        if not self.apply_alias_button.isEnabled():
            return
        record = self.active_record
        value = self.alias.text().strip()
        if not valid_alias(value):
            self.show_alias_error(tr_text("Küçük harf veya alt çizgiyle başlayın. Küçük harf, rakam ve alt çizgi kullanın."))
            return
        if any(row is not record and row["alias"] == value for row in self.catalog.records):
            self.show_alias_error(tr_text("Bu Python adı zaten kullanılıyor."))
            return
        self.clear_alias_error()
        self.alias_drafts.pop(self.alias_draft_key(), None)
        record["alias"] = value
        self.clear_export()
        self.rebuild()
        self.notify(tr_text("Python adı güncellendi."))

    def suggest_names(self):
        record = self.active_record
        if not record or not self.suggest_name_button.isVisible() or not self.suggest_name_button.isEnabled():
            return
        label, alias = suggest_missing_names(record, self.catalog.records, role_text(record))
        if (not record["label"].strip() or generic_label(record["label"])) and not record.get("display_label"):
            record["display_label"] = label
        if not valid_alias(record["alias"]):
            self.alias_drafts.pop(self.alias_draft_key(), None)
            record["alias"] = alias
        self.clear_export()
        self.rebuild()
        # Rebuilding deliberately clears ambiguous selections. Return to this exact catalog row.
        if self.active_record is not record:
            if not any(item is record for item in self.items):
                self.search.clear()
            row = next((row for row in range(self.table.rowCount()) if self.record_at(row) is record), None)
            if row is not None:
                self.select_row(row)
        self.notify(tr_text("Katalog adı güncellendi."))

    def discard_alias(self):
        if self.active_record is not None:
            self.clear_alias_error()
            self.alias_drafts.pop(self.alias_draft_key(), None)
            self.alias.setText(self.active_record["alias"])
            self.update_alias_controls()
            self.notify(tr_text("Python adı değişikliğinden vazgeçildi."))

    def edit_record(self):
        if self.active_record is not None:
            self.active_record["description"] = self.description.text()
            self.clear_export()

    def open_catalog(self):
        self.cancel_value_check(announce=False)
        path = self.open_catalog_path()
        if path:
            try:
                target = Path(path).resolve()
                original = target.read_bytes()
                self.catalog = Catalog.from_document(catalog_document(target, original))
                self.scan_report = ScanReport()
                self.template_choices.clear()
                self.template_focus = None
                self.opened_catalog = target, original
                self.alias_drafts.clear()
                if self.session is None:
                    self.source = "Kayıtlı katalog"
                self.clear_export()
                self.pages.setCurrentWidget(self.components_page)
                self.search.clear()
                self.role.setCurrentIndex(0)
                self.repository_button.setChecked(True)
                self.rebuild()
                self.notify(tr_text("Katalog açıldı · {} nesne").format(len(self.catalog.records)), True)
            except (ValueError, OSError) as error:
                self.report(str(error))

    def save_catalog(self):
        self.cancel_value_check(announce=False)
        if not self.opened_catalog or not self.save_catalog_button.isEnabled():
            return
        path, original = self.opened_catalog
        try:
            if path.read_bytes() != original:
                raise ValueError(tr_text("Katalog dosyası açıldıktan sonra değişti. Dosyayı yeniden açın."))
            if self.catalog.records == Catalog.from_document(catalog_document(path, original)).records:
                self.notify(tr_text("Katalogda kaydedilecek değişiklik yok."))
                return
            preview = preview_catalog_save(path, original, self.catalog.records)
            if not self.confirm_dialog(tr_text("Açılan kataloğu kaydet"),
                                       tr_text("Değişiklikler bu dosyaya yazılacak. Önceki sürüm aynı klasörde yedeklenecek.\n\n{}").format(path)):
                return
            backups = preview.write()
            self.opened_catalog = path, preview.files[path][1]
            if backups:
                self.notify(tr_text("Katalog kaydedildi · Yedek: {}").format(backups[0].name), True)
            else:
                self.notify(tr_text("Katalogda kaydedilecek değişiklik yok."))
        except (ValueError, OSError) as error:
            self.report(error_text(str(error)))

    def prepare_selected(self):
        self.prepare_export(mode_override="selected" if self.selected_records() else "catalog")

    def clear_export(self):
        self.export_findings = []
        self.preview = None
        self.export_files = None
        self.export_counts = None
        self.saved_objects_path = None
        self.code_payload = ""
        self.code.clear()
        self.diff.clear()
        self.controls()

    def update_export_status(self):
        self.export_review.setVisible(bool(self.export_findings))
        self.export_review.setText(tr_text("{} uyarı").format(len(self.export_findings)))
        self.open_export_button.setVisible(self.saved_objects_path is not None)
        self.export_summary.setVisible(self.export_counts is not None)
        self.export_jump.setVisible(self.export_counts is not None)
        location = self.saved_objects_path
        if location is None and self.preview is not None:
            location = self.preview.root / next(iter(self.export_files))
        location_text = str(location) if location else ""
        self.export_location.setVisible(bool(location_text))
        if self.export_location.text() != location_text:
            self.export_location.setText(location_text)
            self.export_location.setCursorPosition(0)
        self.export_location.setToolTip(location_text)
        if self.export_counts is not None:
            count, profile, fields = self.export_counts
            relative = next(iter(self.export_files))
            kinds = {"core": tr_text("Temel alanlar · {} alan").format(fields),
                     "all": tr_text("Tam katalog"),
                     "selected": tr_text("Seçili alan çıktısı · {} alan").format(fields)}
            kind = kinds[profile]
            self.export_summary.setText(tr_text("{} nesne · {} · {}").format(count, kind, relative.name))
        if self.saved_objects_path is not None:
            message = tr_text("Dosya kaydedildi.")
        elif self.preview is not None:
            message = tr_text("Değişiklikleri inceleyip Kaydet’e basın.")
        elif self.export_files:
            message = tr_text("Önizleme hazır. Dosyayı yazmak için kayıt klasörünü seçin.")
        elif self.field_mode.currentData() == "selected":
            message = tr_text("Alan seçimi bir veri modülü üretir. Yeniden açılabilecek katalog için Temel alanlar veya Tüm alanlar kullanın.")
        elif self.field_mode.currentData() == "core":
            message = tr_text("Temel alanlar seçici, kimlik, güncel durum ve gözlenen renkleri içerir. Tam liste seçenekleri için Tüm alanlar veya Alanları seç’i kullanın.")
        else:
            message = tr_text("Kapsamı seçin ve Önizle’ye basın.")
        self.export_note.setText(message)
        self.export_note.setToolTip(message)

    def index_export_objects(self):
        self.export_jump.clear()
        assignment = re.compile(r"([a-z_][a-z_0-9]*) = (?:\{\}?|" + LARGE_LITERAL + r"\(\()")
        for line_number, line in enumerate(self.code_payload.splitlines()):
            match = assignment.fullmatch(line)
            if match:
                self.export_jump.addItem(match[1], line_number)
        self.export_jump.setCurrentIndex(-1)
        self.export_jump.setToolTip(tr_text("Önizlemede nesneye git"))

    def go_to_export_object(self, index):
        line_number = self.export_jump.itemData(index)
        if line_number is not None:
            self.output.setCurrentWidget(self.code)
            self.code.setTextCursor(G.QTextCursor(self.code.document().findBlockByLineNumber(line_number)))
            self.code.centerCursor()
            self.export_jump.lineEdit().setCursorPosition(0)
            self.export_jump.setToolTip(self.export_jump.itemText(index))

    def choose_export_fields(self, records, inventory=None):
        if not records:
            return False
        inventory = field_inventory(records) if inventory is None else inventory
        dialog = StudioDialog(self, tr_text("Dışa aktarılacak alanlar"))
        screen = self.windowHandle().screen() if self.windowHandle() else W.QApplication.primaryScreen()
        available = screen.availableGeometry()
        dialog.resize(min(750, available.width() - 40), min(545, available.height() - 44))
        selected = self.export_field_selection
        if selected is None:
            selected = {path for path in inventory if any(path[:len(field)] == field for field in CORE_FIELDS)}
        picker = FieldPicker(inventory, selected, len(records))
        dialog.content.addWidget(picker, 1)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Ok | W.QDialogButtonBox.Cancel)
        apply = buttons.button(W.QDialogButtonBox.Ok)
        apply.setText(tr_text("Uygula"))
        apply.setObjectName("primary")
        apply.setEnabled(bool(picker.selection()))
        buttons.button(W.QDialogButtonBox.Cancel).setText(tr_text("İptal"))
        picker.selection_changed.connect(apply.setEnabled)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        dialog.content.addWidget(buttons)
        picker.query.setFocus()
        if dialog.exec_() != W.QDialog.Accepted:
            return False
        self.export_field_selection = picker.selection()
        self.clear_export()
        return True

    def prepare_export(self, checked=False, mode_override=None):
        if self.job or self.pick_armed or self.live:
            return
        self.cancel_value_check(announce=False)
        if mode_override:
            self.mode.setCurrentIndex(self.mode.findData(mode_override))
        records = self.export_records(self.mode.currentData())
        if not records:
            self.notify(tr_text("Bu kapsamda dışa aktarılacak nesne bulunamadı."))
            return
        fields = None
        profile = self.field_mode.currentData()
        if profile == "selected":
            available = field_inventory(records).keys()
            if not (set(self.export_field_selection or ()) & available):
                if not self.choose_export_fields(records):
                    return
            fields = self.export_field_selection & available
        value, accepted = self.prompt_text(tr_text("Nesne dosyası"), tr_text("Proje adı"), self.settings.value("objects_project", "playground"))
        if not accepted:
            return
        try:
            name = project_name(value)
            files = objects_file(name, records, fields, core=profile == "core")
        except (ValueError, OSError) as error:
            self.report(str(error))
            return
        self.export_page.setCurrentWidget(self.catalog_page)
        self.pages.setCurrentWidget(self.export_page)
        self.clear_export()
        self.settings.setValue("objects_project", name)
        contents = next(iter(files.values()))
        self.code_payload = contents.decode("utf-8")
        self.code.setPlainText(self.code_payload)
        self.index_export_objects()
        self.export_files = files
        field_count = len(CORE_FIELDS) if profile == "core" else len(fields or ())
        self.export_counts = len(records), profile, field_count
        included = {id(record) for record in records}
        self.export_findings = [(record, reason) for record, reason in self.findings if id(record) in included]
        self.output.setCurrentWidget(self.code)
        self.notify(tr_text("Nesne dosyası önizlemeye hazır."))
        self.controls()

    def choose_export_destination(self):
        if self.export_files is None:
            return
        destination = self.choose_folder(tr_text("Kayıt klasörünü seçin"), self.settings.value("export_path", str(Path.home())))
        if destination:
            self.settings.setValue("export_path", destination)
            try:
                root = Path(destination).resolve()
                self.preview = Preview(root, self.export_files)
                self.saved_objects_path = None
                changes = self.preview.diff().splitlines(keepends=True)
                self.diff.setPlainText("".join(tr_text("Değişiklik yok · ") + line[len("Unchanged · "):]
                                               if line.startswith("Unchanged · ") else line for line in changes))
                self.output.setCurrentWidget(self.diff)
                self.notify(tr_text("Değişiklikleri inceleyip Kaydet’e basın."))
            except (ValueError, UnicodeError, OSError) as error:
                self.preview = None
                self.report(str(error))
        self.controls()

    def export_records(self, mode):
        if mode == "catalog":
            return self.catalog.records
        if mode == "window":
            if self.active_record:
                fixture, window = self.active_record["fixture"], self.active_record["window"]
            elif self.session and self.active_title:
                fixture, window = self.session.kind, self.active_title.split(" · ")[0]
            else:
                return []
            return [record for record in self.catalog.records if record["fixture"] == fixture and record["window"] == window]
        return self.selected_records()

    def copy_code(self):
        W.QApplication.clipboard().setText(self.code_payload)
        self.notify(tr_text("Nesne verileri panoya kopyalandı."))

    def open_export_folder(self):
        if self.saved_objects_path is not None:
            folder = self.saved_objects_path.parent
            if not folder.is_dir() or not G.QDesktopServices.openUrl(C.QUrl.fromLocalFile(str(folder))):
                self.report(tr_text("Kayıt klasörü açılamadı."))

    def write_export(self):
        if self.preview is None:
            return
        if not self.confirm_dialog(tr_text("Dosyaları kaydet"),
                                   tr_text("İncelediğiniz dosyalar bu klasöre kaydedilsin mi?\n\n{}").format(self.preview.root)):
            return
        try:
            backups = self.preview.write()
            self.saved_objects_path = self.preview.root / next(iter(self.export_files))
            self.output.setCurrentWidget(self.code)
            message = tr_text("Dosyalar kaydedildi.") if not backups else tr_text("Dosyalar kaydedildi · {} yedek oluşturuldu.").format(len(backups))
            self.notify(message, True)
        except (ValueError, OSError) as error:
            self.report(str(error))
        self.preview = None
        self.controls()

    def closeEvent(self, event):
        if self.template_edits and not self.confirm_dialog(
                tr_text("Fonksiyon Taslakları"), tr_text("Kaydedilmemiş taslak düzenlemeleri bırakılıp uygulama kapatılsın mı?")):
            event.ignore()
            return
        self.cancel_value_check(announce=False)
        W.QApplication.instance().removeEventFilter(self)
        self.highlight.hide()
        self.disarm_pick()
        self.live_timer.stop()
        self.target_timer.stop()
        if self.job:
            self.job.cancelled.set()
        if self.session:
            self.session.close()
        self.settings.setValue("table_columns", self.table.horizontalHeader().saveState())
        super().closeEvent(event)
