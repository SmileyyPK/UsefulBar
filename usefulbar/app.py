"""Główne okno UsefulBar (PySide6 / Qt) – wspólne dla Windows i macOS."""
from __future__ import annotations

import itertools
import json
import sys
from typing import Any, Callable, List, Optional

from PySide6.QtCore import (QObject, QRect, QRunnable, QSize, Qt, QThreadPool,
                            QTimer, Signal)
from PySide6.QtGui import (QAction, QColor, QCursor, QFont, QGuiApplication, QIcon,
                           QKeyEvent, QPainter, QPainterPath, QPixmap)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (QApplication, QFrame, QGraphicsDropShadowEffect, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QMenu,
                               QMessageBox, QStyle, QStyledItemDelegate,
                               QStyleOptionViewItem, QSystemTrayIcon, QVBoxLayout, QWidget)

from . import __version__, platform_utils
from .config import Config
from .context import AppContext
from .hotkey import create_hotkey
from .plugin_base import Result
from .plugin_manager import PluginManager

SERVER_NAME = "UsefulBar-single-instance"
HISTORY_SIZE = 50

THEMES = {
    "dark": dict(bg="#1e1f24", border="#34363d", text="#f2f2f5", sub="#9a9ca5",
                 sel="#3b5bdb", sel_sub="#dbe4ff", input_bg="#1e1f24"),
    "light": dict(bg="#fbfbfd", border="#d7d8de", text="#1c1d21", sub="#6b6e78",
                  sel="#4c6ef5", sel_sub="#e7ecff", input_bg="#fbfbfd"),
}
ROLE_RESULT = Qt.UserRole + 1


# --------------------------------------------------------------------------- kontekst Qt
class QtContext(AppContext):
    """Implementacja akcji kontekstu z użyciem Qt (schowek, powiadomienia, timery)."""

    def __init__(self, config: Config, app: "UsefulBarApp") -> None:
        super().__init__(config)
        self.app = app
        self._ignore_clip: Optional[str] = None

    def copy(self, text: str) -> None:
        QGuiApplication.clipboard().setText(text)
        self.notify("Skopiowano", text if len(text) < 60 else text[:57] + "…")

    def notify(self, title: str, message: str, alert: bool = False) -> None:
        self.app.notify(title, message, alert)

    def schedule(self, seconds: float, callback: Callable[[], None]) -> Any:
        timer = QTimer(self.app)
        timer.setSingleShot(True)
        timer.timeout.connect(callback)
        timer.timeout.connect(timer.deleteLater)
        timer.start(int(seconds * 1000))
        return timer

    def cancel(self, handle: Any) -> None:
        try:
            handle.stop()
            handle.deleteLater()
        except Exception:
            pass

    def quit(self) -> None:
        QTimer.singleShot(0, self.app.quit)

    def show_text(self, text: str) -> None:
        self.app.window.set_query(text)


# --------------------------------------------------------------------------- praca w tle
class _Signals(QObject):
    done = Signal(int, object)


class SlowSearch(QRunnable):
    """Uruchamia wtyczki sieciowe w osobnym wątku, żeby okno się nie zacinało."""

    def __init__(self, manager: PluginManager, text: str, request_id: int, signals: _Signals):
        super().__init__()
        self.manager, self.text, self.request_id, self.signals = manager, text, request_id, signals

    def run(self) -> None:
        results = self.manager.search(self.text, slow=True)
        self.signals.done.emit(self.request_id, results)


# --------------------------------------------------------------------------- wygląd listy
class ResultDelegate(QStyledItemDelegate):
    def __init__(self, theme: dict, parent=None) -> None:
        super().__init__(parent)
        self.theme = theme

    def sizeHint(self, option, index) -> QSize:
        return QSize(option.rect.width(), 52)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        result: Result = index.data(ROLE_RESULT)
        if result is None:
            return
        t = self.theme
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        rect = option.rect.adjusted(6, 2, -6, -2)
        selected = bool(option.state & QStyle.State_Selected)
        if selected:
            path = QPainterPath()
            path.addRoundedRect(rect, 8, 8)
            painter.fillPath(path, QColor(t["sel"]))

        icon_font = QFont(painter.font())
        icon_font.setPointSize(18)
        painter.setFont(icon_font)
        painter.setPen(QColor(t["text"]))
        painter.drawText(QRect(rect.left() + 10, rect.top(), 32, rect.height()),
                         Qt.AlignCenter, result.icon)

        text_left = rect.left() + 52
        text_width = rect.width() - 60 - (40 if index.row() < 9 else 0)
        title_font = QFont(painter.font())
        title_font.setPointSize(13)
        painter.setFont(title_font)
        painter.setPen(QColor("#ffffff" if selected else t["text"]))
        fm = painter.fontMetrics()
        title = fm.elidedText(result.title, Qt.ElideRight, text_width)
        if result.subtitle:
            painter.drawText(QRect(text_left, rect.top() + 6, text_width, 22),
                             Qt.AlignLeft | Qt.AlignVCenter, title)
            sub_font = QFont(painter.font())
            sub_font.setPointSize(10)
            painter.setFont(sub_font)
            painter.setPen(QColor(t["sel_sub"] if selected else t["sub"]))
            sub = painter.fontMetrics().elidedText(result.subtitle, Qt.ElideRight, text_width)
            painter.drawText(QRect(text_left, rect.top() + 27, text_width, 18),
                             Qt.AlignLeft | Qt.AlignVCenter, sub)
        else:
            painter.drawText(QRect(text_left, rect.top(), text_width, rect.height()),
                             Qt.AlignLeft | Qt.AlignVCenter, title)

        if index.row() < 9:  # podpowiedź skrótu Ctrl/Cmd+1..9
            hint_font = QFont(painter.font())
            hint_font.setPointSize(10)
            painter.setFont(hint_font)
            painter.setPen(QColor(t["sel_sub"] if selected else t["sub"]))
            mod = "⌘" if platform_utils.IS_MAC else "Ctrl+"
            painter.drawText(QRect(rect.right() - 50, rect.top(), 42, rect.height()),
                             Qt.AlignRight | Qt.AlignVCenter, f"{mod}{index.row() + 1}")
        painter.restore()


# --------------------------------------------------------------------------- okno
class SearchInput(QLineEdit):
    navigate = Signal(int)
    activate = Signal()
    complete = Signal()
    escape = Signal()
    quick_pick = Signal(int)
    history_prev = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        key, mods = event.key(), event.modifiers()
        if key in (Qt.Key_Down,):
            self.navigate.emit(1)
        elif key == Qt.Key_Up:
            if not self.text():
                self.history_prev.emit()
            else:
                self.navigate.emit(-1)
        elif key in (Qt.Key_PageDown,):
            self.navigate.emit(5)
        elif key in (Qt.Key_PageUp,):
            self.navigate.emit(-5)
        elif key in (Qt.Key_Return, Qt.Key_Enter):
            self.activate.emit()
        elif key == Qt.Key_Tab:
            self.complete.emit()
        elif key == Qt.Key_Escape:
            self.escape.emit()
        elif (mods & Qt.ControlModifier) and Qt.Key_1 <= key <= Qt.Key_9:
            # na macOS Qt mapuje Cmd na ControlModifier
            self.quick_pick.emit(key - Qt.Key_1)
        else:
            super().keyPressEvent(event)

    def focusNextPrevChild(self, _next: bool) -> bool:  # Tab nie przenosi fokusu
        return False


class SearchWindow(QWidget):
    WIDTH = 680

    def __init__(self, app: "UsefulBarApp") -> None:
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.app = app
        self.theme = THEMES.get(app.config.get("theme"), THEMES["dark"])
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle("UsefulBar")
        self._request_ids = itertools.count(1)
        self._current_request = 0
        self._fast_results: List[Result] = []
        self._history_pos = -1

        t = self.theme
        self.frame = QFrame(self)
        self.frame.setObjectName("frame")
        self.frame.setStyleSheet(f"""
            #frame {{ background: {t['bg']}; border: 1px solid {t['border']}; border-radius: 14px; }}
            QLineEdit {{ background: {t['input_bg']}; color: {t['text']}; border: none;
                         font-size: 22px; padding: 14px 16px 10px 16px;
                         selection-background-color: {t['sel']}; }}
            QListWidget {{ background: transparent; border: none; outline: none; }}
            QLabel#status {{ color: {t['sub']}; font-size: 11px; padding: 4px 16px 8px 16px; }}
        """)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(40)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(0, 0, 0, 120))
        self.frame.setGraphicsEffect(shadow)

        self.input = SearchInput()
        self.input.setPlaceholderText("Wpisz polecenie…  (? = lista poleceń)")
        self.list = QListWidget()
        self.list.setItemDelegate(ResultDelegate(self.theme, self.list))
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setFocusPolicy(Qt.NoFocus)
        self.list.itemClicked.connect(lambda _: self.run_selected())
        self.status = QLabel()
        self.status.setObjectName("status")

        inner = QVBoxLayout(self.frame)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(0)
        inner.addWidget(self.input)
        inner.addWidget(self.list)
        inner.addWidget(self.status)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 34)  # miejsce na cień
        outer.addWidget(self.frame)

        self.fast_timer = QTimer(self, singleShot=True, interval=40)
        self.fast_timer.timeout.connect(self.run_fast_search)
        self.slow_timer = QTimer(self, singleShot=True, interval=350)
        self.slow_timer.timeout.connect(self.run_slow_search)
        self.signals = _Signals()
        self.signals.done.connect(self.on_slow_results)

        self.input.textChanged.connect(self.on_text_changed)
        self.input.navigate.connect(self.move_selection)
        self.input.activate.connect(self.run_selected)
        self.input.complete.connect(self.complete_selected)
        self.input.escape.connect(self.on_escape)
        self.input.quick_pick.connect(self.quick_pick)
        self.input.history_prev.connect(self.history_prev)
        self.show_home()

    # --- pokazywanie / chowanie -----------------------------------------
    def toggle(self) -> None:
        if self.isVisible() and self.isActiveWindow():
            self.hide()
        else:
            self.show_bar()

    def show_bar(self) -> None:
        screen = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        self.setFixedWidth(self.WIDTH + 48)
        self.adjust_height()
        self.move(geo.center().x() - self.width() // 2, geo.top() + int(geo.height() * 0.22))
        self.show()
        self.raise_()
        self.activateWindow()
        platform_utils.bring_to_front(int(self.winId()))
        self.input.setFocus()
        self.input.selectAll()
        self._history_pos = -1
        if not self.input.text():
            self.show_home()

    def changeEvent(self, event) -> None:
        # Kliknięcie poza oknem = schowaj (jak Spotlight).
        if event.type() == event.Type.ActivationChange and not self.isActiveWindow():
            QTimer.singleShot(120, self._hide_if_inactive)
        super().changeEvent(event)

    def _hide_if_inactive(self) -> None:
        if not self.isActiveWindow() and QApplication.activeModalWidget() is None:
            self.hide()

    def on_escape(self) -> None:
        if self.input.text():
            self.input.clear()
        else:
            self.hide()

    def set_query(self, text: str) -> None:
        self.input.setText(text)
        self.input.setFocus()
        self.input.end(False)

    # --- wyszukiwanie ------------------------------------------------------
    def on_text_changed(self, _text: str) -> None:
        self._history_pos = -1
        self.fast_timer.start()
        self.slow_timer.start()

    def run_fast_search(self) -> None:
        text = self.input.text()
        self._current_request = next(self._request_ids)
        if not text.strip():
            self.show_home()
            return
        manager = self.app.manager
        results = manager.search(text, slow=False) + manager.keyword_completions(text)
        self._fast_results = results
        slow_pending = any(p.slow for p in manager.keyword_plugins(_query(text)))
        self.set_results(results, "Ładowanie…" if slow_pending else "")

    def run_slow_search(self) -> None:
        text = self.input.text()
        if not text.strip():
            return
        manager = self.app.manager
        if not any(p.slow for p in manager.keyword_plugins(_query(text))):
            return
        QThreadPool.globalInstance().start(
            SlowSearch(manager, text, self._current_request, self.signals))

    def on_slow_results(self, request_id: int, results: List[Result]) -> None:
        if request_id != self._current_request:
            return  # użytkownik już pisze coś innego
        merged = sorted(self._fast_results + results, key=lambda r: -r.score)
        self.set_results(merged, "")

    def show_home(self) -> None:
        items: List[Result] = []
        for cmd in self.app.context.history[:5]:
            items.append(Result(title=cmd, subtitle="Ostatnio używane · Enter wstawia",
                                icon="🕘", complete_to=cmd, hide_after=False))
        tips = [("?", "Pomoc – wszystkie polecenia"), ("calc 15% z 240", "Kalkulator"),
                ("kurs eur", "Kurs euro (NBP)"), ("pogoda", "Pogoda"),
                ("timer 10m", "Minutnik"), ("yt lofi", "Szukaj na YouTube")]
        for cmd, desc in tips:
            if len(items) >= self.app.config.get("max_results", 8):
                break
            items.append(Result(title=cmd, subtitle=f"{desc} · Tab wstawia", icon="💡",
                                complete_to=cmd + ("" if cmd == "?" else " "), hide_after=False))
        self.set_results(items, f"{self.app.hotkey_label} · ↑↓ wybór · Enter uruchom · "
                                "Tab uzupełnij · Esc zamknij")

    def set_results(self, results: List[Result], status: str) -> None:
        limit = int(self.app.config.get("max_results", 8))
        self.list.clear()
        for result in results[: limit * 2]:
            item = QListWidgetItem()
            item.setData(ROLE_RESULT, result)
            self.list.addItem(item)
        if self.list.count():
            self.list.setCurrentRow(0)
        self.status.setText(status or f"{len(results)} wyników · Enter uruchom · Tab uzupełnij")
        self.adjust_height()

    def adjust_height(self) -> None:
        limit = int(self.app.config.get("max_results", 8))
        rows = min(self.list.count(), limit)
        self.list.setFixedHeight(rows * 52 + (8 if rows else 0))
        self.adjustSize()

    # --- akcje -------------------------------------------------------------
    def move_selection(self, delta: int) -> None:
        count = self.list.count()
        if count:
            row = max(0, min(count - 1, self.list.currentRow() + delta))
            self.list.setCurrentRow(row)

    def selected_result(self) -> Optional[Result]:
        item = self.list.currentItem()
        return item.data(ROLE_RESULT) if item else None

    def quick_pick(self, row: int) -> None:
        if row < self.list.count():
            self.list.setCurrentRow(row)
            self.run_selected()

    def complete_selected(self) -> None:
        result = self.selected_result()
        if result and result.complete_to:
            self.set_query(result.complete_to)

    def history_prev(self) -> None:
        history = self.app.context.history
        if history:
            self._history_pos = min(self._history_pos + 1, len(history) - 1)
            pos = self._history_pos
            self.set_query(history[pos])
            self._history_pos = pos  # set_query zeruje pozycję przez textChanged

    def run_selected(self) -> None:
        result = self.selected_result()
        if not result:
            return
        query = self.input.text().strip()
        if result.action is None and result.copy_text is None:
            if result.complete_to:
                self.set_query(result.complete_to)
            return
        if result.hide_after:
            self.hide()
        try:
            if result.action is not None:
                result.action()
            elif result.copy_text is not None:
                self.app.context.copy(result.copy_text)
        except Exception as exc:
            self.app.notify("Błąd", str(exc), alert=False)
        self.app.add_history(query)
        if result.hide_after:
            self.input.clear()


def _query(text: str):
    from .plugin_base import Query
    return Query.parse(text)


# --------------------------------------------------------------------------- aplikacja
def pretty_hotkey(hotkey: str) -> str:
    """"alt+space" -> "⌥ Spacja" (macOS) albo "Alt+Spacja" (Windows)."""
    mac = {"alt": "⌥", "option": "⌥", "cmd": "⌘", "command": "⌘", "ctrl": "⌃", "shift": "⇧"}
    names = {"space": "Spacja", "spacja": "Spacja"}
    parts = []
    for p in hotkey.lower().split("+"):
        if platform_utils.IS_MAC and p in mac:
            parts.append(mac[p])
        else:
            parts.append(names.get(p, p.capitalize() if len(p) > 1 else p.upper()))
    return ("" if platform_utils.IS_MAC else "+").join(parts)


def make_tray_icon() -> QIcon:
    pix = QPixmap(64, 64)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(4, 4, 56, 56, 14, 14)
    p.fillPath(path, QColor("#4c6ef5"))
    p.setPen(QColor("white"))
    font = QFont()
    font.setPointSize(30)
    font.setBold(True)
    p.setFont(font)
    p.drawText(pix.rect(), Qt.AlignCenter, "U")
    p.end()
    return QIcon(pix)


class UsefulBarApp(QObject):
    hotkey_pressed = Signal()

    def __init__(self, qapp: QApplication, config: Config) -> None:
        super().__init__()
        self.qapp = qapp
        self.config = config
        self.context = QtContext(config, self)
        self.context.history = self._load_history()
        self.manager = PluginManager(self.context)
        self.context.manager = self.manager
        self.manager.load_all()
        self.hotkey_label = pretty_hotkey(self.config.get("hotkey", "alt+space"))

        self.window = SearchWindow(self)
        self.tray = QSystemTrayIcon(make_tray_icon(), self)
        self.tray.setToolTip("UsefulBar")
        self._build_tray_menu()
        self.tray.show()
        self.tray.activated.connect(self._on_tray_activated)

        self.hotkey_pressed.connect(self.window.toggle)  # bezpieczne między wątkami
        self.hotkey, errors = create_hotkey(self.config.get("hotkey", "alt+space"),
                                            self.hotkey_pressed.emit)
        if self.hotkey is None:
            self.hotkey_label = "Skrót nieaktywny – kliknij ikonę w zasobniku"
            print("Nie udało się zarejestrować skrótu:\n  " + "\n  ".join(errors), file=sys.stderr)

        self._last_clip = QGuiApplication.clipboard().text()
        self.clip_timer = QTimer(self, interval=800)
        self.clip_timer.timeout.connect(self._poll_clipboard)
        self.clip_timer.start()

        self.manager.start()
        for err in self.manager.load_errors:
            print("Błąd wtyczki:", err, file=sys.stderr)

    # --- tray ----------------------------------------------------------------
    def _build_tray_menu(self) -> None:
        menu = QMenu()
        actions = [
            ("Pokaż pasek", self.window.show_bar),
            ("Pomoc (lista poleceń)", lambda: (self.window.show_bar(), self.window.set_query("?"))),
            ("Ustawienia…", lambda: self.context.open_path(str(self.config.path))),
            ("Folder wtyczek…", lambda: self.context.open_path(str(self.config.data_dir / "plugins"))),
            (None, None),
            ("Zamknij UsefulBar", self.quit),
        ]
        for label, slot in actions:
            if label is None:
                menu.addSeparator()
                continue
            act = QAction(label, menu)
            act.triggered.connect(slot)
            menu.addAction(act)
        self._menu = menu  # referencja, żeby menu nie zniknęło
        self.tray.setContextMenu(menu)

    def _on_tray_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.Trigger and not platform_utils.IS_MAC:
            self.window.toggle()

    # --- powiadomienia -------------------------------------------------------
    def notify(self, title: str, message: str, alert: bool = False) -> None:
        if QSystemTrayIcon.supportsMessages():
            self.tray.showMessage(title, message, QSystemTrayIcon.Information, 5000)
        if alert:
            QApplication.beep()
            box = QMessageBox(QMessageBox.Information, title, message)
            box.setWindowFlag(Qt.WindowStaysOnTopHint)
            box.setAttribute(Qt.WA_DeleteOnClose)
            box.show()
            box.raise_()
            box.activateWindow()
            platform_utils.bring_to_front(int(box.winId()))

    # --- schowek -------------------------------------------------------------
    def _poll_clipboard(self) -> None:
        text = QGuiApplication.clipboard().text()
        if not text or text == self._last_clip:
            return
        self._last_clip = text
        hist = self.context.clipboard_history
        if text in hist:
            hist.remove(text)
        hist.insert(0, text)
        del hist[int(self.config.get("clipboard_history_size", 25)):]

    # --- historia poleceń ----------------------------------------------------
    @property
    def _history_path(self):
        return self.config.data_dir / "history.json"

    def _load_history(self) -> List[str]:
        try:
            return json.loads(self._history_path.read_text(encoding="utf-8"))[:HISTORY_SIZE]
        except Exception:
            return []

    def add_history(self, query: str) -> None:
        if not query or query.split()[0].lower() in ("haslo", "hasło", "password", "pass"):
            return
        hist = self.context.history
        if query in hist:
            hist.remove(query)
        hist.insert(0, query)
        del hist[HISTORY_SIZE:]
        try:
            self._history_path.write_text(json.dumps(hist, ensure_ascii=False, indent=1),
                                          encoding="utf-8")
        except OSError:
            pass

    def quit(self) -> None:
        if self.hotkey:
            self.hotkey.unregister()
        self.tray.hide()
        self.qapp.quit()


# --------------------------------------------------------------------------- start
def _already_running() -> bool:
    """Jeśli UsefulBar już działa – poproś go o pokazanie paska i zakończ."""
    sock = QLocalSocket()
    sock.connectToServer(SERVER_NAME)
    if sock.waitForConnected(300):
        sock.write(b"show")
        sock.waitForBytesWritten(300)
        sock.disconnectFromServer()
        return True
    return False


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv if argv is None else argv)
    if "--selftest" in argv:
        from .selftest import selftest
        return selftest()
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    qapp = QApplication(argv)
    qapp.setApplicationName("UsefulBar")
    qapp.setApplicationVersion(__version__)
    qapp.setQuitOnLastWindowClosed(False)

    if _already_running():
        print("UsefulBar już działa – pokazuję pasek.")
        return 0

    platform_utils.prepare_background_app()
    app = UsefulBarApp(qapp, Config())

    server = QLocalServer()
    QLocalServer.removeServer(SERVER_NAME)
    server.listen(SERVER_NAME)
    server.newConnection.connect(lambda: (server.nextPendingConnection(), app.window.show_bar()))

    print(f"UsefulBar {__version__} działa. Skrót: {app.config.get('hotkey')} "
          f"(backend: {app.hotkey.name if app.hotkey else 'brak'})")
    if "--show" in argv or app.hotkey is None:
        QTimer.singleShot(300, app.window.show_bar)
    return qapp.exec()
