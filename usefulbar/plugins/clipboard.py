"""Historia schowka: `schowek`, `schowek szukaj adres`.

Historia jest trzymana WYŁĄCZNIE w pamięci (znika po zamknięciu aplikacji),
bo w schowku często bywają hasła lub dane osobowe. `schowek wyczyść` usuwa ją
od razu.
"""
from __future__ import annotations

from typing import List

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result


class ClipboardPlugin(Plugin):
    name = Text("clip.name")
    description = Text("clip.desc")
    keywords = ["schowek", "clip", "clipboard"]
    examples = Text("clip.examples")
    icon = "📋"

    def clear(self) -> None:
        self.ctx.clipboard_history.clear()
        self.ctx.notify(t("clip.title"), t("clip.cleared"))

    def handle(self, query: Query) -> List[Result]:
        args = query.args.strip().lower()
        if args in ("wyczysc", "wyczyść", "clear"):
            return [Result(title=t("clip.clear"), icon="🧹",
                           action=self.clear, score=10)]
        needle = args.split(maxsplit=1)[1] if args.startswith(("szukaj ", "search ")) else args
        history = self.ctx.clipboard_history
        items = [item for item in history if needle in item.lower()] if needle else list(history)
        if not items:
            return [Result(title=t("clip.empty"),
                           subtitle=t("clip.empty_sub"),
                           icon=self.icon, hide_after=False)]
        results = []
        for n, text in enumerate(items):
            one_line = " ".join(text.split())
            short = one_line[:80] + ("…" if len(one_line) > 80 else "")
            results.append(Result(title=short, subtitle=t("clip.item_sub", count=len(text)),
                                  icon=self.icon, copy_text=text, score=-n))
        return results
