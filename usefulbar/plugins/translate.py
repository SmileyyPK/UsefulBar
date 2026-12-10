"""Tłumacz w pasku: `tl hello` -> „cześć”.

Ta sama usługa co w aplikacji Tłumacz: darmowe API MyMemory (bez klucza,
limit ok. 5000 znaków dziennie). Język źródłowy wykrywany automatycznie:
tekst obcy tłumaczy na polski, a polski na angielski.

  tl hello                 -> cześć
  tl dzień dobry           -> good morning
  tl de: good morning      -> Guten Morgen (wybrany język docelowy)
"""
from __future__ import annotations

import re
from typing import Callable, List, Optional, Tuple
from urllib.parse import quote_plus

from ..plugin_base import Plugin, Query, Result

API_URL = "https://api.mymemory.translated.net/get"
MAX_CHARS = 500  # tyle przyjmuje MyMemory w jednym zapytaniu

LANGUAGES = {
    "pl": "polski", "en": "angielski", "de": "niemiecki", "es": "hiszpański",
    "fr": "francuski", "it": "włoski", "uk": "ukraiński", "cs": "czeski",
    "pt": "portugalski", "nl": "niderlandzki", "sv": "szwedzki", "ru": "rosyjski",
    "ja": "japoński", "zh": "chiński", "ko": "koreański", "tr": "turecki",
}

_TARGET = re.compile(r"^(?P<lang>[a-z]{2})\s*:\s*(?P<text>.+)$", re.IGNORECASE | re.DOTALL)


class TranslationError(Exception):
    """Nie udało się przetłumaczyć (brak sieci, limit, błąd serwisu)."""


class SameLanguage(TranslationError):
    """Tekst już jest w języku docelowym."""


def split_target(args: str) -> Tuple[Optional[str], str]:
    """"de: good morning" -> ("de", "good morning")."""
    m = _TARGET.match(args.strip())
    if m and m.group("lang").lower() in LANGUAGES:
        return m.group("lang").lower(), m.group("text").strip()
    return None, args.strip()


def tidy(text: str) -> str:
    """MyMemory lubi dodawać spację przed ! ? . , – poprawiamy to."""
    for mark in "!?.,:;":
        text = text.replace(f" {mark}", mark)
    return text.strip()


def request(get_json: Callable, text: str, source: str, target: str) -> dict:
    try:
        data = get_json(API_URL, {"q": text, "langpair": f"{source}|{target}"},
                        cache_seconds=24 * 3600, timeout=8.0)
    except ValueError as exc:
        raise TranslationError("Serwis tłumaczeń zwrócił dziwną odpowiedź") from exc
    except Exception as exc:
        raise TranslationError("Brak połączenia z serwisem tłumaczeń – sprawdź internet") from exc
    if data.get("quotaFinished"):
        raise TranslationError("Wyczerpano dzienny limit darmowych tłumaczeń – spróbuj jutro")
    details = str(data.get("responseDetails") or "")
    if "DISTINCT LANGUAGES" in details.upper():
        raise SameLanguage(details)
    if int(data.get("responseStatus", 0)) != 200:
        raise TranslationError(details or "Serwis tłumaczeń odmówił")
    return data["responseData"]


def translate(get_json: Callable, text: str, target: str = "pl",
              fallback: str = "en", forced: bool = False) -> Tuple[str, str, str]:
    """Zwraca (tłumaczenie, język źródłowy, język docelowy).

    Gdy tekst już jest w języku `target` (i cel nie został wybrany ręcznie),
    tłumaczy na `fallback` – jeden skrót działa w obie strony.
    """
    text = " ".join(text.split())[:MAX_CHARS]
    try:
        data = request(get_json, text, "autodetect", target)
        source = (data.get("detectedLanguage") or "").split("-")[0].lower() or "?"
    except SameLanguage:
        source = target
    if source == target and not forced:
        target = fallback
        data = request(get_json, text, source, target)
    elif source == target:
        return text, source, target
    return tidy(data.get("translatedText", "")), source, target


class TranslatePlugin(Plugin):
    name = "Tłumacz"
    description = "tłumaczenie tekstu (MyMemory), obcy → PL, PL → EN"
    keywords = ["tl", "tł"]
    examples = ["tl hello", "tl dzień dobry", "tl de: good morning"]
    icon = "🌍"
    slow = True

    def handle(self, query: Query) -> List[Result]:
        target, text = split_target(query.args)
        if not text:
            return self.usage()
        try:
            out, source, dest = translate(
                self.ctx.get_json, text, target or "pl", "en", forced=target is not None)
        except TranslationError as exc:
            return self.error(str(exc))
        if not out:
            return self.error("Serwis tłumaczeń nie zwrócił wyniku")
        src_name = LANGUAGES.get(source, source)
        dst_name = LANGUAGES.get(dest, dest)
        return [
            Result(title=out, subtitle=f"{src_name} → {dst_name} · Enter kopiuje tłumaczenie",
                   icon=self.icon, copy_text=out, score=10),
            Result(title="Otwórz w Tłumaczu Google", subtitle="Więcej wariantów i wymowa",
                   icon="🔗", score=-1,
                   action=lambda: self.ctx.open_url(
                       f"https://translate.google.com/?sl=auto&tl={dest}&text={quote_plus(text)}")),
        ]
