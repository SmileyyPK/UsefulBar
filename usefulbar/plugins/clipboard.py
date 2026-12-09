"""Historia schowka: `schowek`, `schowek szukaj adres`.

Historia jest trzymana WYŁĄCZNIE w pamięci (znika po zamknięciu aplikacji),
bo w schowku często bywają hasła lub dane osobowe. `schowek wyczyść` usuwa ją
od razu.
"""
from __future__ import annotations

from typing import List

from ..plugin_base import Plugin, Query, Result


class ClipboardPlugin(Plugin):
    name = "Historia schowka"
    description = "ostatnio skopiowane teksty (tylko w pamięci)"
    keywords = ["schowek", "clip", "clipboard"]
    examples = ["schowek", "schowek szukaj link", "schowek wyczyść"]
    icon = "📋"

    def clear(self) -> None:
        self.ctx.clipboard_history.clear()
        self.ctx.notify("Schowek", "Historia schowka wyczyszczona")

    def handle(self, query: Query) -> List[Result]:
        args = query.args.strip().lower()
        if args in ("wyczysc", "wyczyść", "clear"):
            return [Result(title="Wyczyść historię schowka", icon="🧹",
                           action=self.clear, score=10)]
        needle = args.split(maxsplit=1)[1] if args.startswith("szukaj ") else args
        history = self.ctx.clipboard_history
        items = [t for t in history if needle in t.lower()] if needle else list(history)
        if not items:
            return [Result(title="Historia schowka jest pusta",
                           subtitle="Skopiuj coś (Ctrl/Cmd+C), a pojawi się tutaj",
                           icon=self.icon, hide_after=False)]
        results = []
        for n, text in enumerate(items):
            one_line = " ".join(text.split())
            short = one_line[:80] + ("…" if len(one_line) > 80 else "")
            results.append(Result(title=short, subtitle=f"{len(text)} znaków · Enter kopiuje ponownie",
                                  icon=self.icon, copy_text=text, score=-n))
        return results
