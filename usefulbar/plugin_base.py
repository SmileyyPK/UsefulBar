"""Podstawa systemu wtyczek UsefulBar.

Każda wtyczka to klasa dziedzicząca po `Plugin`. Wtyczka deklaruje słowa
kluczowe (np. "calc", "kurs") i zwraca listę wyników (`Result`) dla
wpisanego zapytania. Wynik może mieć akcję wykonywaną po wciśnięciu Enter.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Callable, List, Optional

from .i18n import Text, t

if TYPE_CHECKING:  # pragma: no cover
    from .context import AppContext


@dataclass
class Result:
    """Pojedynczy wiersz na liście wyników."""

    title: str
    subtitle: str = ""
    icon: str = "•"  # emoji wyświetlane po lewej stronie
    # Akcja po Enter. Gdy None, a `copy_text` jest ustawione – kopiujemy do schowka.
    action: Optional[Callable[[], None]] = None
    copy_text: Optional[str] = None
    # Czy po wykonaniu akcji schować okno paska.
    hide_after: bool = True
    # Tekst, którym zastąpić pole wpisywania (Tab = autouzupełnianie).
    complete_to: Optional[str] = None
    score: float = 0.0  # wyższy = wyżej na liście


@dataclass
class Query:
    """Rozbite zapytanie użytkownika."""

    raw: str
    keyword: str = ""
    args: str = ""

    @classmethod
    def parse(cls, text: str) -> "Query":
        text = text.strip()
        if not text:
            return cls(raw="")
        parts = text.split(maxsplit=1)
        keyword = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        return cls(raw=text, keyword=keyword, args=args)


class Plugin:
    """Klasa bazowa wtyczki.

    Atrybuty do nadpisania:
      name        – nazwa widoczna w pomocy,
      description – krótki opis,
      keywords    – słowa kluczowe uruchamiające wtyczkę,
      examples    – przykładowe polecenia (pokazywane w pomocy),
      slow        – True, gdy wtyczka korzysta z internetu (uruchamiana w tle),
      fallback    – True, gdy wtyczka ma też reagować na zapytania bez słowa kluczowego.

    Wbudowane wtyczki biorą nazwę, opis i przykłady z `i18n.py` (`Text("klucz")`),
    więc zmieniają język od razu. Własne wtyczki mogą podać zwykłe napisy.
    """

    name: str = Text("plugin.default_name")
    description: str = ""
    keywords: List[str] = []
    examples: List[str] = []
    icon: str = "•"
    slow: bool = False
    fallback: bool = False

    def __init__(self, ctx: "AppContext") -> None:
        self.ctx = ctx

    # --- do nadpisania -------------------------------------------------
    def handle(self, query: Query) -> List[Result]:
        """Zwraca wyniki dla zapytania ze słowem kluczowym tej wtyczki."""
        return []

    def handle_fallback(self, query: Query) -> List[Result]:
        """Zwraca wyniki dla dowolnego zapytania (gdy `fallback = True`)."""
        return []

    def on_start(self) -> None:
        """Wywoływane raz, po uruchomieniu aplikacji (wątek GUI)."""

    # --- pomocnicze ----------------------------------------------------
    def matches_keyword(self, keyword: str) -> bool:
        return keyword in [k.lower() for k in self.keywords]

    def error(self, message: str) -> List[Result]:
        return [Result(title=message, subtitle=self.name, icon="⚠️")]

    def usage(self) -> List[Result]:
        return [
            Result(title=ex, subtitle=t("plugin.example", name=self.name), icon=self.icon,
                   complete_to=ex + " ", hide_after=False)
            for ex in self.examples
        ]


@dataclass
class PluginInfo:
    plugin: Plugin
    source: str = "wbudowana"
    errors: List[str] = field(default_factory=list)
