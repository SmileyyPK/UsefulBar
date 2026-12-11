"""Szybkie wyszukiwanie w sieci: `yt lofi`, `g python listy`, `wiki Kopernik`.

Własne wyszukiwarki można dopisać w config.json, np.:
  "search_engines": {"allegro": "https://allegro.pl/listing?string={q}"}
"""
from __future__ import annotations

from typing import Dict, List, Tuple
from urllib.parse import quote_plus

from ..i18n import Text, get_language, has, t
from ..plugin_base import Plugin, Query, Result

ENGINES: Dict[str, Tuple[str, str, str]] = {
    # słowo: (nazwa, adres, ikona); przetłumaczone nazwy: "web.engine.<słowo>" w i18n.py,
    # {lang} w adresie = język interfejsu (en/pl)
    "yt": ("YouTube", "https://www.youtube.com/results?search_query={q}", "▶️"),
    "g": ("Google", "https://www.google.com/search?q={q}", "🔎"),
    "ddg": ("DuckDuckGo", "https://duckduckgo.com/?q={q}", "🦆"),
    "wiki": ("Wikipedia", "https://{lang}.wikipedia.org/w/index.php?search={q}", "📚"),
    "mapa": ("Google Maps", "https://www.google.com/maps/search/{q}", "🗺️"),
    "maps": ("Google Maps", "https://www.google.com/maps/search/{q}", "🗺️"),
    "gh": ("GitHub", "https://github.com/search?q={q}", "🐙"),
    "so": ("Stack Overflow", "https://stackoverflow.com/search?q={q}", "💬"),
    "tlumacz": ("Tłumacz (→ PL)", "https://translate.google.com/?sl=auto&tl=pl&text={q}", "🌍"),
    "tlumacz-en": ("Tłumacz (→ EN)", "https://translate.google.com/?sl=auto&tl=en&text={q}", "🌍"),
    "sjp": ("Słownik języka polskiego", "https://sjp.pwn.pl/szukaj/{q}.html", "📖"),
    "pypi": ("PyPI", "https://pypi.org/search/?q={q}", "🐍"),
}


class WebSearchPlugin(Plugin):
    name = Text("web.name")
    description = Text("web.desc")
    examples = Text("web.examples")
    icon = "🔎"
    fallback = True

    def __init__(self, ctx) -> None:
        super().__init__(ctx)
        self.engines = dict(ENGINES)
        self.custom = set()
        for kw, url in (ctx.config.get("search_engines") or {}).items():
            self.engines[kw.lower()] = (kw, url, "🔗")
            self.custom.add(kw.lower())
        self.keywords = list(self.engines)

    def engine_name(self, kw: str) -> str:
        if kw not in self.custom and has(f"web.engine.{kw}"):
            return t(f"web.engine.{kw}")
        return self.engines[kw][0]

    def _result(self, kw: str, text: str, score: float) -> Result:
        _, url, icon = self.engines[kw]
        full = url.replace("{lang}", get_language()).replace("{q}", quote_plus(text))
        return Result(title=t("web.search", name=self.engine_name(kw), text=text),
                      subtitle=full, icon=icon,
                      action=lambda: self.ctx.open_url(full), score=score)

    def handle(self, query: Query) -> List[Result]:
        if not query.args:
            name = self.engine_name(query.keyword)
            return [Result(title=t("web.type", name=name),
                           icon=self.engines[query.keyword][2], hide_after=False)]
        return [self._result(query.keyword, query.args, 10)]

    def handle_fallback(self, query: Query) -> List[Result]:
        # Zawsze na końcu listy: "Szukaj w Google: …"
        return [self._result("g", query.raw, -10)]
