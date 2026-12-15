"""Główne okno UsefulBar (PySide6 / Qt) – wspólne dla Windows i macOS."""
from __future__ import annotations

import itertools
import json
import re
import sys
from typing import Any, Callable, List, Optional

from PySide6.QtCore import (QObject, QPointF, QRectF, QRunnable, QSize, Qt,
                            QThreadPool, QTimer, Signal)
from PySide6.QtGui import (QAction, QActionGroup, QColor, QCursor, QFont, QGuiApplication, QIcon,
                           QFontMetrics, QKeyEvent, QLinearGradient, QPainter, QPainterPath,
                           QPalette, QPen, QPixmap)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (QApplication, QFrame, QGraphicsDropShadowEffect,
                               QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QMenu, QMessageBox, QSizePolicy, QStyle,
                               QStyledItemDelegate, QStyleOptionViewItem, QSystemTrayIcon,
                               QVBoxLayout, QWidget)

from . import APP_NAME, REPO, __version__, autostart, i18n, platform_utils, selfupdate, updates
from .config import Config
from .context import AppContext
from .hotkey import create_hotkey
from .hub import HubArgs
from .hub import parse as parse_hub_args
from .i18n import plural, t
from .plugin_base import Result
from .plugin_manager import PluginManager
from .theme import COLORS, font, load_fonts

SERVER_NAME = "UsefulBar-single-instance"
HISTORY_SIZE = 50

# Wygląd: jeden, ciemny motyw (czarno-czerwony, jak strona smileyy). Klucz "theme"
# w config.json zostaje dla zgodności, ale każda wartość ("dark", "light"…) daje ten sam motyw.
ROW_HEIGHT = 56   # wysokość wiersza wyników
LIST_PAD = 6      # odstęp listy od góry i dołu
ERROR_ICONS = ("⚠️", "⚠")  # wiersze z błędem (Plugin.error) mają jasnoczerwony tytuł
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
        self.notify(t("notify.copied"), text if len(text) < 60 else text[:57] + "…")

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
def enter_hint(result: Result) -> str:
    """Podpowiedź na zaznaczonym wierszu: co zrobi Enter (tak samo jak w run_selected)."""
    if result.action is not None:
        return t("hint.run")
    if result.copy_text is not None:
        return t("hint.copy")
    if result.complete_to:
        return t("hint.insert")
    return ""


class ResultDelegate(QStyledItemDelegate):
    """Wiersz wyniku: emoji w ciemnym kwadracie, tytuł i przygaszony podpis.
    Zaznaczony wiersz ma czerwony gradient i biały tekst – jak demo na stronie."""

    def __init__(self, theme: dict, parent=None) -> None:
        super().__init__(parent)
        self.theme = theme
        self.icon_font = font(18)
        self.title_font = font(15, QFont.Weight.Medium)
        self.sub_font = font(12)
        self.hint_font = font(11, mono=True)

    def sizeHint(self, option, index) -> QSize:
        return QSize(option.rect.width(), ROW_HEIGHT)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        result: Result = index.data(ROLE_RESULT)
        if result is None:
            return
        t = self.theme
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(option.rect).adjusted(6, 0, -6, 0)
        selected = bool(option.state & QStyle.State_Selected)
        hovered = bool(option.state & QStyle.State_MouseOver)
        is_error = result.icon in ERROR_ICONS

        if selected or hovered:
            path = QPainterPath()
            path.addRoundedRect(rect, 11, 11)
            if selected:
                grad = QLinearGradient(rect.topLeft(), rect.topRight())
                grad.setColorAt(0, QColor(t["red"]))
                grad.setColorAt(1, QColor(t["red2"]))
                painter.fillPath(path, grad)
            else:
                painter.fillPath(path, QColor(t["panel2"]))

        # emoji w zaokrąglonym kwadracie
        box = QRectF(rect.left() + 12, rect.center().y() - 17, 34, 34)
        path = QPainterPath()
        path.addRoundedRect(box, 9, 9)
        painter.fillPath(path, QColor(0, 0, 0, 46) if selected else QColor(t["icon_bg"]))
        painter.setFont(self.icon_font)
        painter.setPen(QColor(t["text"]))
        painter.drawText(box, Qt.AlignCenter, result.icon)

        # po prawej: na zaznaczonym „↵ kopiuj”, na pozostałych skrót Ctrl/Cmd+1..9
        right = rect.right() - 14
        if selected:
            hint = enter_hint(result)
        elif index.row() < 9:
            hint = ("⌘" if platform_utils.IS_MAC else "Ctrl+") + str(index.row() + 1)
        else:
            hint = ""
        if hint:
            painter.setFont(self.hint_font)
            hint_w = painter.fontMetrics().horizontalAdvance(hint)
            painter.setPen(QColor(255, 255, 255, 217) if selected else QColor(t["dim"]))
            painter.drawText(QRectF(right - hint_w, rect.top(), hint_w, rect.height()),
                             Qt.AlignRight | Qt.AlignVCenter, hint)
            right -= hint_w + 16

        text_left = box.right() + 12
        text_width = max(0.0, right - text_left)
        painter.setFont(self.title_font)
        fm_title = painter.fontMetrics()
        title = fm_title.elidedText(result.title, Qt.ElideRight, int(text_width))
        if selected:
            title_color = QColor("#ffffff")
        else:
            title_color = QColor(t["error"] if is_error else t["text"])
        if result.subtitle:
            fm_sub = QFontMetrics(self.sub_font)
            block = fm_title.height() + 1 + fm_sub.height()
            top = rect.center().y() - block / 2
            painter.setPen(title_color)
            painter.drawText(QRectF(text_left, top, text_width, fm_title.height()),
                             Qt.AlignLeft | Qt.AlignVCenter, title)
            painter.setFont(self.sub_font)
            painter.setPen(QColor(255, 255, 255, 199) if selected else QColor(t["dim"]))
            sub = painter.fontMetrics().elidedText(result.subtitle, Qt.ElideRight,
                                                   int(text_width))
            painter.drawText(QRectF(text_left, top + fm_title.height() + 1, text_width,
                                    fm_sub.height()), Qt.AlignLeft | Qt.AlignVCenter, sub)
        else:
            painter.setPen(title_color)
            painter.drawText(QRectF(text_left, rect.top(), text_width, rect.height()),
                             Qt.AlignLeft | Qt.AlignVCenter, title)
        painter.restore()


# --------------------------------------------------------------------------- okno
class SearchIcon(QWidget):
    """Czerwona lupa przed polem wpisywania (rysowana, więc ostra na każdym ekranie)."""

    def __init__(self, color: str, parent=None) -> None:
        super().__init__(parent)
        self.color = color
        self.setFixedSize(22, 22)

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = self.width() / 24  # rysunek w siatce 24×24, jak ikona na stronie
        pen = QPen(QColor(self.color), 2 * s)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(11 * s, 11 * s), 7 * s, 7 * s)
        p.drawLine(QPointF(20 * s, 20 * s), QPointF(16.4 * s, 16.4 * s))
        p.end()


class FooterBar(QWidget):
    """Stopka paska: podpowiedzi klawiszy (mono, klawisze w ramkach) i znak „UsefulBar”.

    Tekst w nawiasach kwadratowych rysujemy jako klawisz, np. "[↵] uruchom".
    """

    HEIGHT = 38
    _KEY = re.compile(r"\[([^\]]+)\]")

    def __init__(self, theme: dict, parent=None) -> None:
        super().__init__(parent)
        self.theme = theme
        self._text = ""
        self.separator = True  # linia u góry (bez listy wystarczy linia pod polem wpisywania)
        self.text_font = font(11, mono=True)
        self.key_font = font(10, mono=True)
        self.brand = brand_pixmap(64)
        self.setFixedHeight(self.HEIGHT)

    def setText(self, text: str) -> None:
        self._text = text
        self.update()

    def text(self) -> str:
        return self._text

    def _parts(self):
        pos = 0
        for m in self._KEY.finditer(self._text):
            if m.start() > pos:
                yield False, self._text[pos:m.start()]
            yield True, m.group(1)
            pos = m.end()
        if pos < len(self._text):
            yield False, self._text[pos:]

    def paintEvent(self, _event) -> None:
        t = self.theme
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        # tło bg-2 z dolnymi rogami dopasowanymi do zaokrąglenia ramki + linia u góry
        bg = QPainterPath()
        bg.addRoundedRect(QRectF(0, -24, w, h + 24), 17, 17)
        p.setClipRect(0, 0, w, h)
        p.fillPath(bg, QColor(t["bg2"]))
        p.setClipping(False)
        if self.separator:
            p.fillRect(QRectF(0, 0, w, 1), QColor(t["line"]))
        cy = (h + 1) / 2

        # po prawej: znak aplikacji
        p.setFont(self.text_font)
        fm = p.fontMetrics()
        name = "UsefulBar"
        name_w = fm.horizontalAdvance(name)
        x_name = w - 16 - name_w
        p.setPen(QColor(t["dim"]))
        p.drawText(QRectF(x_name, 0, name_w, h), Qt.AlignVCenter | Qt.AlignLeft, name)
        icon = QRectF(x_name - 7 - 14, cy - 7, 14, 14)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.drawPixmap(icon, self.brand, QRectF(self.brand.rect()))
        limit = icon.left() - 20

        # po lewej: podpowiedzi
        x = 16.0
        for is_key, part in self._parts():
            if is_key:
                p.setFont(self.key_font)
                kw = p.fontMetrics().horizontalAdvance(part) + 10
                kw = max(kw, 17.0)
                if x + kw > limit:
                    break
                key = QRectF(x, cy - 9, kw, 18)
                path = QPainterPath()
                path.addRoundedRect(key, 5, 5)
                p.fillPath(path, QColor(t["line2"]))  # obrys (u dołu grubszy, jak <kbd>)
                inner = QPainterPath()
                inner.addRoundedRect(key.adjusted(1, 1, -1, -2), 4, 4)
                p.fillPath(inner, QColor(t["panel2"]))
                p.setPen(QColor(t["muted"]))
                p.drawText(key.adjusted(0, 0, 0, -1), Qt.AlignCenter, part)
                x += kw + 3
            else:
                p.setFont(self.text_font)
                fm = p.fontMetrics()
                pw = fm.horizontalAdvance(part)
                p.setPen(QColor(t["dim"]))
                if x + pw > limit:
                    part = fm.elidedText(part, Qt.ElideRight, int(limit - x))
                    p.drawText(QRectF(x, 0, limit - x, h), Qt.AlignVCenter | Qt.AlignLeft, part)
                    break
                p.drawText(QRectF(x, 0, pw + 1, h), Qt.AlignVCenter | Qt.AlignLeft, part)
                x += pw
        p.end()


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
        self.theme = COLORS  # tylko ciemny motyw – config "theme" nie zmienia wyglądu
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
            #frame {{ background: {t['panel']}; border: 1px solid {t['line2']};
                      border-radius: 18px; }}
            #header {{ background: transparent; border: none;
                       border-bottom: 1px solid {t['line']}; }}
            QLineEdit {{ background: transparent; color: {t['text']}; border: none; padding: 0;
                         selection-background-color: {t['red']};
                         selection-color: {t['on_red']}; }}
            QListWidget {{ background: transparent; border: none; outline: none;
                           padding: {LIST_PAD}px 0; }}
            QLabel#esc {{ color: {t['dim']}; background: {t['panel2']};
                          border: 1px solid {t['line2']}; border-bottom-width: 2px;
                          border-radius: 6px; padding: 0 6px 1px 6px; }}
        """)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(44)
        shadow.setOffset(0, 12)
        shadow.setColor(QColor(0, 0, 0, 150))
        self.frame.setGraphicsEffect(shadow)

        # u góry: czerwona lupa, duże pole wpisywania i klawisz „esc”
        self.input = SearchInput()
        self.input.setFont(font(21, QFont.Weight.Medium))
        self.input.setPlaceholderText(i18n.t("bar.placeholder"))  # t = kolory motywu
        pal = self.input.palette()
        pal.setColor(QPalette.PlaceholderText, QColor(t["dim"]))
        self.input.setPalette(pal)
        esc = QLabel("esc")
        esc.setObjectName("esc")
        esc.setFont(font(11, mono=True))
        header = QFrame()
        header.setObjectName("header")
        header.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        head = QHBoxLayout(header)
        head.setContentsMargins(18, 17, 16, 17)
        head.setSpacing(12)
        head.addWidget(SearchIcon(t["red"]))
        head.addWidget(self.input, 1)
        head.addWidget(esc, 0, Qt.AlignVCenter)

        self.list = QListWidget()
        self.list.setItemDelegate(ResultDelegate(self.theme, self.list))
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setFocusPolicy(Qt.NoFocus)
        self.list.setMouseTracking(True)  # podświetlenie wiersza pod kursorem
        self.list.viewport().setAttribute(Qt.WA_Hover)
        self.list.itemClicked.connect(lambda _: self.run_selected())
        self.status = FooterBar(self.theme)

        inner = QVBoxLayout(self.frame)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(0)
        inner.addWidget(header)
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

    def retranslate(self) -> None:
        """Po zmianie języka: nowy podpis pola i odświeżone wyniki."""
        self.input.setPlaceholderText(t("bar.placeholder"))
        self.run_fast_search()
        self.run_slow_search()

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
        self.set_results(results, t("bar.loading") if slow_pending else "")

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
            items.append(Result(title=cmd, subtitle=t("home.recent"),
                                icon="🕘", complete_to=cmd, hide_after=False))
        for cmd, desc in t("home.tips"):
            if len(items) >= self.app.config.get("max_results", 8):
                break
            items.append(Result(title=cmd, subtitle=t("home.tip", desc=desc), icon="💡",
                                complete_to=cmd + ("" if cmd == "?" else " "), hide_after=False))
        # [klawisz] = klawisz w ramce w stopce; komunikat o nieaktywnym skrócie to zwykły tekst
        hotkey = self.app.hotkey_label
        if getattr(self.app, "hotkey", True) is not None:
            hotkey = f"[{hotkey}]"
        self.set_results(items, t("home.footer", hotkey=hotkey))

    def set_results(self, results: List[Result], status: str) -> None:
        limit = int(self.app.config.get("max_results", 8))
        self.list.clear()
        for result in results[: limit * 2]:
            item = QListWidgetItem()
            item.setData(ROLE_RESULT, result)
            self.list.addItem(item)
        if self.list.count():
            self.list.setCurrentRow(0)
        self.status.setText(status or t("status.footer", results=results_label(len(results))))
        self.adjust_height()

    def adjust_height(self) -> None:
        limit = int(self.app.config.get("max_results", 8))
        rows = min(self.list.count(), limit)
        self.list.setFixedHeight(rows * ROW_HEIGHT + (2 * LIST_PAD if rows else 0))
        self.status.separator = bool(rows)
        self.status.update()
        # Rozmiar ramki przeliczamy od razu – inaczej okno rośnie, ale nie maleje przy
        # mniejszej liczbie wyników (zostaje puste miejsce).
        self.frame.updateGeometry()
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
            self.app.notify(t("error.title"), str(exc), alert=False)
        self.app.add_history(query)
        if result.hide_after:
            self.input.clear()


def _query(text: str):
    from .plugin_base import Query
    return Query.parse(text)


# --------------------------------------------------------------------------- aplikacja
def pretty_hotkey(hotkey: str) -> str:
    """"alt+space" -> "⌥Space" (macOS) albo "Alt+Space" (Windows); po polsku "Spacja"."""
    mac = {"alt": "⌥", "option": "⌥", "cmd": "⌘", "command": "⌘", "ctrl": "⌃", "shift": "⇧"}
    names = {"space": t("key.space"), "spacja": t("key.space")}
    parts = []
    for p in hotkey.lower().split("+"):
        if platform_utils.IS_MAC and p in mac:
            parts.append(mac[p])
        else:
            parts.append(names.get(p, p.capitalize() if len(p) > 1 else p.upper()))
    return ("" if platform_utils.IS_MAC else "+").join(parts)


def brand_pixmap(size: int = 128) -> QPixmap:
    """Znak UsefulBar: zaokrąglony kwadrat w czerwonym gradiencie z białym „U”."""
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setRenderHint(QPainter.TextAntialiasing)
    m = size / 16
    rect = QRectF(m, m, size - 2 * m, size - 2 * m)
    grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
    grad.setColorAt(0, QColor(COLORS["red"]))
    grad.setColorAt(1, QColor(COLORS["red2"]))
    path = QPainterPath()
    path.addRoundedRect(rect, size * 0.22, size * 0.22)
    p.fillPath(path, grad)
    p.setPen(QColor("#ffffff"))
    p.setFont(font(max(1, round(size * 0.5)), QFont.Weight.Bold))
    p.drawText(rect, Qt.AlignCenter, "U")
    p.end()
    return pix


def make_tray_icon() -> QIcon:
    icon = QIcon()
    for size in (32, 64, 128):  # kilka rozmiarów – ostra ikona w zasobniku i na Retinie
        icon.addPixmap(brand_pixmap(size))
    return icon


def menu_style() -> str:
    """Menu zasobnika (Windows rysuje je Qt; na macOS menu jest systemowe)."""
    t = COLORS
    return f"""
        QMenu {{ background: {t['panel']}; color: {t['text']}; border: 1px solid {t['line2']};
                 border-radius: 12px; padding: 6px; }}
        QMenu::item {{ padding: 7px 22px 7px 12px; border-radius: 8px; background: transparent; }}
        QMenu::item:selected {{ color: #ffffff; background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 {t['red']}, stop:1 {t['red2']}); }}
        QMenu::item:disabled {{ color: {t['dim']}; }}
        QMenu::separator {{ height: 1px; background: {t['line']}; margin: 5px 8px; }}
    """


def message_box_style() -> str:
    """Okienko alertu (np. koniec minutnika): czarne tło, czerwony przycisk z czarnym tekstem."""
    t = COLORS
    return f"""
        QMessageBox {{ background: {t['bg']}; }}
        QLabel {{ color: {t['text']}; background: transparent; }}
        QLabel#qt_msgbox_label {{ font-size: 20px; font-weight: 700; min-width: 280px; }}
        QLabel#qt_msgbox_informativelabel {{ color: {t['muted']}; font-size: 14px;
                                             min-width: 280px; }}
        QPushButton {{ background: {t['red']}; color: {t['on_red']}; border: none;
                       border-radius: 10px; padding: 8px 22px; min-width: 64px;
                       font-size: 14px; font-weight: 700; }}
        QPushButton:hover {{ background: {t['red_hover']}; }}
        QPushButton:pressed {{ background: {t['red2']}; }}
    """


def results_label(n: int) -> str:
    """„1 result”, „3 results”; po polsku „1 wynik”, „3 wyniki”, „14 wyników”."""
    return plural("results", n)


UPDATE_EVERY_MS = 24 * 60 * 60 * 1000  # UsefulBar działa w tle całymi dniami — sprawdzamy raz na dobę


class UsefulBarApp(QObject):
    hotkey_pressed = Signal()
    update_checked = Signal(object, object, bool)  # (Release | None, błąd | None, ręcznie?) z wątku w tle
    self_update = Signal(str, str)  # "status" / "failed" / "quit", tekst (z wątku aktualizacji)

    def __init__(self, qapp: QApplication, config: Config) -> None:
        super().__init__()
        self.qapp = qapp
        self.config = config
        self.context = QtContext(config, self)
        self.context.history = self._load_history()
        self.manager = PluginManager(self.context)
        self.context.manager = self.manager
        self.manager.load_all()
        self._alerts: List[QMessageBox] = []  # otwarte okienka „Czas minął!” (bez referencji Qt by je usunął)
        self.update_release: Optional[updates.Release] = None
        self._update_announced = ""
        self._update_busy = ""
        selfupdate.language = i18n.get_language
        self.self_update.connect(self._on_self_update)

        self.hotkey = None
        self.hotkey_label = ""
        self.hotkey_pressed.connect(self._on_hotkey)  # bezpieczne między wątkami
        self.hotkey, errors = create_hotkey(self.config.get("hotkey", "alt+space"),
                                            self.hotkey_pressed.emit)
        self._update_hotkey_label()
        if self.hotkey is None:
            print(t("console.hotkey_failed") + "\n  " + "\n  ".join(errors), file=sys.stderr)

        self.window = SearchWindow(self)
        self.tray = QSystemTrayIcon(make_tray_icon(), self)
        self.tray.setToolTip("UsefulBar")
        self._menu: Optional[QMenu] = None
        self._build_tray_menu()
        self.tray.show()
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.messageClicked.connect(self._on_message_clicked)
        self.update_checked.connect(self._on_update_checked)  # sygnał przenosi wynik do wątku Qt
        self.update_timer = QTimer(self, interval=UPDATE_EVERY_MS)
        self.update_timer.timeout.connect(self.check_updates)
        if updates.auto_check_allowed():
            QTimer.singleShot(5000, self.check_updates)
            self.update_timer.start()

        self._last_clip = QGuiApplication.clipboard().text()
        self.clip_timer = QTimer(self, interval=800)
        self.clip_timer.timeout.connect(self._poll_clipboard)
        self.clip_timer.start()

        self.manager.start()
        for err in self.manager.load_errors:
            print(t("console.plugin_error"), err, file=sys.stderr)

    def _on_hotkey(self) -> None:
        self.window.toggle()

    def _update_hotkey_label(self) -> None:
        if self.hotkey is None:
            self.hotkey_label = t("hotkey.inactive")
        else:
            self.hotkey_label = pretty_hotkey(self.config.get("hotkey", "alt+space"))

    def open_settings(self) -> None:
        """Ustawienia UsefulBara to plik config.json: otwieramy go w domyślnym edytorze (menu i SmileyyHub)."""
        self.context.open_path(str(self.config.path))

    # --- język ---------------------------------------------------------------
    def set_language(self, code: str) -> None:
        """Zmienia język od razu: zapis w config.json, nowe menu, odświeżony pasek."""
        code = i18n.set_language(code)
        if self.config.get("language") != code:
            self.config.set("language", code)
        self._update_hotkey_label()
        self._build_tray_menu()
        self.window.retranslate()

    # --- tray ----------------------------------------------------------------
    def _build_tray_menu(self) -> None:
        menu = QMenu()
        menu.setFont(font(13))
        menu.setStyleSheet(menu_style())
        # zaokrąglone rogi menu (Windows); na macOS menu zasobnika jest natywne
        menu.setWindowFlags(menu.windowFlags() | Qt.FramelessWindowHint
                            | Qt.NoDropShadowWindowHint)
        menu.setAttribute(Qt.WA_TranslucentBackground)
        actions = [
            ("show", self.window.show_bar),
            ("help", lambda: (self.window.show_bar(), self.window.set_query("?"))),
            ("settings", self.open_settings),
            ("plugins", lambda: self.context.open_path(str(self.config.data_dir / "plugins"))),
            ("login", self._toggle_login),
            ("language", None),
            (None, None),
            ("update", self._on_update_action),
            ("quit", self.quit),
        ]
        for name, slot in actions:
            if name is None:
                menu.addSeparator()
                continue
            if name == "language":
                menu.addMenu(self._language_menu(menu))
                continue
            act = QAction(t(f"tray.{name}") if name != "update" else "", menu)
            act.triggered.connect(slot)
            menu.addAction(act)
            if name == "update":
                self.update_action = act
            if name == "login":
                act.setCheckable(True)
                act.setChecked(autostart.is_enabled())
                act.setEnabled(autostart.available())  # Windows: tylko wersja .exe
                self.login_action = act
        self._refresh_update_action()
        old, self._menu = self._menu, menu  # referencja, żeby menu nie zniknęło
        self.tray.setContextMenu(menu)
        if old is not None:
            old.deleteLater()

    def _language_menu(self, parent: QMenu) -> QMenu:
        """Podmenu „Language / Język”: English albo Polski (zaznaczony bieżący)."""
        sub = QMenu(t("tray.language"), parent)
        sub.setFont(font(13))
        sub.setStyleSheet(menu_style())
        sub.setWindowFlags(sub.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        sub.setAttribute(Qt.WA_TranslucentBackground)
        group = QActionGroup(sub)
        group.setExclusive(True)
        for code, label in i18n.LANGUAGE_NAMES.items():
            act = QAction(label, sub)
            act.setCheckable(True)
            act.setChecked(code == i18n.get_language())
            # zmiana po powrocie do pętli zdarzeń: menu jest wtedy już zamknięte i można je podmienić
            act.triggered.connect(lambda _=False, c=code: QTimer.singleShot(0, lambda: self.set_language(c)))
            group.addAction(act)
            sub.addAction(act)
        self.language_actions = group
        return sub

    def _toggle_login(self) -> None:
        try:
            autostart.set_enabled(self.login_action.isChecked())
        except OSError as exc:
            self.notify("UsefulBar", t("login.error", error=exc.strerror or exc))
        self.login_action.setChecked(autostart.is_enabled())

    def _on_tray_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.Trigger and not platform_utils.IS_MAC:
            self.window.toggle()

    # --- aktualizacje --------------------------------------------------------
    def check_updates(self, manual: bool = False) -> None:
        updates.check_in_background(REPO, APP_NAME, __version__,
                                    lambda found, error: self.update_checked.emit(found, error, manual))

    def _on_update_checked(self, found: Optional[updates.Release], error: Optional[str], manual: bool) -> None:
        if found:
            self.update_release = found
            self._refresh_update_action()
            if manual or found.version != self._update_announced:
                self._update_announced = found.version
                self.notify(t("update.available_title", version=found.version),
                            t("update.available_text"))
        elif manual:
            self._refresh_update_action()
            self.notify("UsefulBar", error or t("update.latest", version=__version__))

    def _refresh_update_action(self) -> None:
        if self._update_busy:
            self.update_action.setText(self._update_busy)
        elif self.update_release:
            self.update_action.setText(selfupdate.t("install_version", version=self.update_release.version))
        else:
            self.update_action.setText(t("tray.update_check", version=__version__))

    def _on_update_action(self) -> None:
        if self.update_release:
            self._download_update()
        else:
            self.update_action.setText(t("tray.update_checking"))
            self.check_updates(manual=True)

    def _on_message_clicked(self) -> None:
        if self.update_release:
            self._download_update()

    def _download_update(self) -> None:
        """Pobiera nową wersję, podmienia aplikację i uruchamia ją ponownie (bez możliwości: przeglądarka)."""
        emit = self.self_update.emit
        selfupdate.update_or_open(self.update_release, self.context.open_url, lambda text: emit("status", text),
                                  lambda: emit("quit", ""), on_failed=lambda text: emit("failed", text))

    def _on_self_update(self, kind: str, text: str) -> None:
        if kind == "quit":
            self.quit()
            return
        self._update_busy = "" if kind == "failed" else text
        if kind == "failed":
            self.notify("UsefulBar", text)
        self._refresh_update_action()

    # --- powiadomienia -------------------------------------------------------
    def notify(self, title: str, message: str, alert: bool = False) -> None:
        if QSystemTrayIcon.supportsMessages():
            self.tray.showMessage(title, message, QSystemTrayIcon.Information, 5000)
        if alert:
            QApplication.beep()
            box = QMessageBox(QMessageBox.Information, title, title)
            box.setInformativeText(message)  # tytuł jako nagłówek – macOS nie pokazuje tytułu okna
            box.setFont(font(14))
            box.setStyleSheet(message_box_style())
            icon = brand_pixmap(96)
            icon.setDevicePixelRatio(2)
            box.setIconPixmap(icon)
            box.setWindowFlag(Qt.WindowStaysOnTopHint)
            box.setAttribute(Qt.WA_DeleteOnClose)
            self._alerts.append(box)
            box.finished.connect(lambda _=0, b=box: self._alerts.remove(b) if b in self._alerts else None)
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


def apply_hub_args(args: List[str], config: Config) -> HubArgs:
    """SmileyyHub uruchamia moduły z --language en|pl (zapisujemy jak wybór w menu) i --settings."""
    hub = parse_hub_args(args)
    if hub.language and config.get("language") != hub.language:
        config.set("language", hub.language)
    return hub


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

    config = Config()
    hub = apply_hub_args(argv[1:], config)  # SmileyyHub: --language zapisuje język, --settings niżej
    i18n.set_language(config.get("language"))  # angielski, chyba że wybrano polski
    if _already_running():
        print(t("console.already_running"))
        return 0

    # Czcionki strony (Space Grotesk + JetBrains Mono); gdy się nie wczytają – systemowe.
    if not load_fonts():
        print(t("console.fonts_failed"), file=sys.stderr)
    qapp.setFont(font(13))
    platform_utils.prepare_background_app()
    autostart.refresh()  # aplikację przeniesiono? poprawiamy ścieżkę w autostarcie
    app = UsefulBarApp(qapp, config)

    server = QLocalServer()
    QLocalServer.removeServer(SERVER_NAME)
    server.listen(SERVER_NAME)
    server.newConnection.connect(lambda: (server.nextPendingConnection(), app.window.show_bar()))

    print(t("console.running", version=__version__, hotkey=app.config.get("hotkey"),
            backend=app.hotkey.name if app.hotkey else t("console.no_backend")))
    if "--show" in argv or app.hotkey is None:
        QTimer.singleShot(300, app.window.show_bar)
    if hub.settings:
        QTimer.singleShot(400, app.open_settings)
    return qapp.exec()
