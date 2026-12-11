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

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result

API_URL = "https://api.mymemory.translated.net/get"
MAX_CHARS = 500  # tyle przyjmuje MyMemory w jednym zapytaniu

# Obsługiwane kody języków docelowych; nazwy są w i18n.py (klucze "lang.<kod>").
LANGUAGES = ("pl", "en", "de", "es", "fr", "it", "uk", "cs", "pt", "nl", "sv", "ru",
             "ja", "zh", "ko", "tr")


def language_name(code: str) -> str:
    return t(f"lang.{code}") if code in LANGUAGES else code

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
        raise TranslationError(t("tl.err.odd")) from exc
    except Exception as exc:
        raise TranslationError(t("tl.err.offline")) from exc
    if data.get("quotaFinished"):
        raise TranslationError(t("tl.err.quota"))
    details = str(data.get("responseDetails") or "")
    if "DISTINCT LANGUAGES" in details.upper():
        raise SameLanguage(details)
    if int(data.get("responseStatus", 0)) != 200:
        raise TranslationError(details or t("tl.err.refused"))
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
    name = Text("tl.name")
    description = Text("tl.desc")
    keywords = ["tl", "tł"]
    examples = Text("tl.examples")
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
            return self.error(t("tl.err.empty"))
        src_name = language_name(source)
        dst_name = language_name(dest)
        return [
            Result(title=out, subtitle=t("tl.sub", src=src_name, dst=dst_name),
                   icon=self.icon, copy_text=out, score=10),
            Result(title=t("tl.google"), subtitle=t("tl.google_sub"),
                   icon="🔗", score=-1,
                   action=lambda: self.ctx.open_url(
                       f"https://translate.google.com/?sl=auto&tl={dest}&text={quote_plus(text)}")),
        ]
