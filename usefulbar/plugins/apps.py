"""Uruchamianie aplikacji: `app spotify` albo po prostu `spotify`.

macOS:   szuka w /Applications i /System/Applications,
Windows: szuka skrótów w menu Start.
"""
from __future__ import annotations

import threading
from typing import Dict, List

from .. import platform_utils
from ..plugin_base import Plugin, Query, Result


def fuzzy_score(needle: str, name: str) -> float:
    """Proste dopasowanie: początek nazwy > początek słowa > zawiera > litery po kolei."""
    needle, low = needle.lower(), name.lower()
    if low == needle:
        return 100
    if low.startswith(needle):
        return 80 - len(low) * 0.1
    if any(w.startswith(needle) for w in low.split()):
        return 60 - len(low) * 0.1
    if needle in low:
        return 40
    it = iter(low)
    if all(ch in it for ch in needle):  # np. "vsc" -> "Visual Studio Code"
        return 20
    return 0


class AppsPlugin(Plugin):
    name = "Aplikacje"
    description = "uruchamia zainstalowane programy"
    keywords = ["app", "otworz", "otwórz", "uruchom"]
    examples = ["app notes", "app spotify", "chrome"]
    icon = "🚀"
    fallback = True

    def __init__(self, ctx) -> None:
        super().__init__(ctx)
        self.apps: Dict[str, str] = {}

    def on_start(self) -> None:
        # Skanowanie folderów może chwilę trwać – robimy to w tle.
        threading.Thread(target=self.refresh, daemon=True).start()

    def refresh(self) -> None:
        try:
            self.apps = platform_utils.find_applications()
        except Exception:
            self.apps = {}

    def _search(self, needle: str, base_score: float, limit: int) -> List[Result]:
        if len(needle) < 2:
            return []
        scored = sorted(((fuzzy_score(needle, name), name, path)
                         for name, path in self.apps.items()), reverse=True)
        return [Result(title=name, subtitle=f"Uruchom aplikację · {path}", icon=self.icon,
                       action=lambda p=path: self.ctx.open_path(p),
                       score=base_score + s / 100)
                for s, name, path in scored[:limit] if s > 0]

    def handle(self, query: Query) -> List[Result]:
        if not query.args:
            return [Result(title=f"Znam {len(self.apps)} aplikacji – wpisz nazwę",
                           icon=self.icon, hide_after=False)]
        return self._search(query.args, 10, 6) or self.error("Nie znaleziono takiej aplikacji")

    def handle_fallback(self, query: Query) -> List[Result]:
        return self._search(query.raw, 5, 3)
