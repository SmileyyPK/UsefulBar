"""Przelicznik jednostek: `5 km na mile`, `20 c na f`, `2 gb na mb`.

Działa też bez słowa kluczowego – wystarczy wpisać "5 km na mile".
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

from ..plugin_base import Plugin, Query, Result
from .calc import format_number

# jednostka -> (kategoria, ile jednostek bazowych)
UNITS: Dict[str, Tuple[str, float]] = {
    # długość (metr)
    "mm": ("długość", 0.001), "cm": ("długość", 0.01), "dm": ("długość", 0.1),
    "m": ("długość", 1), "km": ("długość", 1000), "in": ("długość", 0.0254),
    "cal": ("długość", 0.0254), "cale": ("długość", 0.0254), "ft": ("długość", 0.3048),
    "stopa": ("długość", 0.3048), "stopy": ("długość", 0.3048), "yd": ("długość", 0.9144),
    "mi": ("długość", 1609.344), "mila": ("długość", 1609.344), "mile": ("długość", 1609.344),
    "mil": ("długość", 1609.344), "nmi": ("długość", 1852),
    # masa (kilogram)
    "mg": ("masa", 1e-6), "g": ("masa", 0.001), "dag": ("masa", 0.01), "kg": ("masa", 1),
    "t": ("masa", 1000), "lb": ("masa", 0.45359237), "lbs": ("masa", 0.45359237),
    "funt": ("masa", 0.45359237), "funty": ("masa", 0.45359237), "oz": ("masa", 0.028349523),
    # objętość (litr)
    "ml": ("objętość", 0.001), "l": ("objętość", 1), "litr": ("objętość", 1),
    "litry": ("objętość", 1), "gal": ("objętość", 3.785411784), "galon": ("objętość", 3.785411784),
    "m3": ("objętość", 1000), "szklanka": ("objętość", 0.25), "szklanki": ("objętość", 0.25),
    "łyżka": ("objętość", 0.015), "łyżki": ("objętość", 0.015),
    # dane (bajt)
    "b": ("dane", 1), "kb": ("dane", 1e3), "mb": ("dane", 1e6), "gb": ("dane", 1e9),
    "tb": ("dane", 1e12), "kib": ("dane", 1024), "mib": ("dane", 1024 ** 2),
    "gib": ("dane", 1024 ** 3), "bit": ("dane", 1 / 8), "bity": ("dane", 1 / 8),
    # czas (sekunda)
    "s": ("czas", 1), "min": ("czas", 60), "h": ("czas", 3600), "doba": ("czas", 86400),
    "dni": ("czas", 86400), "dzień": ("czas", 86400), "tydzień": ("czas", 604800),
    "tygodnie": ("czas", 604800), "rok": ("czas", 31557600), "lata": ("czas", 31557600),
    # prędkość (m/s)
    "m/s": ("prędkość", 1), "km/h": ("prędkość", 1 / 3.6), "mph": ("prędkość", 0.44704),
    "węzły": ("prędkość", 0.514444), "kn": ("prędkość", 0.514444),
    # powierzchnia (m²)
    "m2": ("powierzchnia", 1), "km2": ("powierzchnia", 1e6), "ha": ("powierzchnia", 1e4),
    "ar": ("powierzchnia", 100), "a": ("powierzchnia", 100), "cm2": ("powierzchnia", 1e-4),
    "akr": ("powierzchnia", 4046.8564224),
}
TEMPS = {"c": "°C", "°c": "°C", "f": "°F", "°f": "°F", "k": "K"}

_PATTERN = re.compile(
    r"^\s*(-?[\d.,]+)\s*([a-ząćęłńóśźż°/0-9]+)\s+(?:na|w|do|to|in|->|=)\s+([a-ząćęłńóśźż°/0-9]+)\s*$",
    re.IGNORECASE)


def to_celsius(value: float, unit: str) -> float:
    return {"°C": value, "°F": (value - 32) * 5 / 9, "K": value - 273.15}[unit]


def from_celsius(value: float, unit: str) -> float:
    return {"°C": value, "°F": value * 9 / 5 + 32, "K": value + 273.15}[unit]


def convert(text: str) -> Optional[Tuple[float, str, float, str]]:
    m = _PATTERN.match(text)
    if not m:
        return None
    value = float(m.group(1).replace(",", "."))
    src, dst = m.group(2).lower(), m.group(3).lower()
    if src in TEMPS and dst in TEMPS:
        s, d = TEMPS[src], TEMPS[dst]
        return value, s, from_celsius(to_celsius(value, s), d), d
    if src in UNITS and dst in UNITS:
        (cat_s, f_s), (cat_d, f_d) = UNITS[src], UNITS[dst]
        if cat_s != cat_d:
            raise ValueError(f"Nie da się zamienić: {cat_s} → {cat_d}")
        return value, src, value * f_s / f_d, dst
    return None


class UnitsPlugin(Plugin):
    name = "Jednostki"
    description = "długość, masa, temperatura, dane, czas…"
    keywords = ["jedn", "unit", "przelicz"]
    examples = ["przelicz 5 km na mile", "przelicz 100 f na c", "przelicz 3 szklanki na ml"]
    icon = "📏"
    fallback = True

    def _results(self, text: str, score: float) -> List[Result]:
        try:
            res = convert(text)
        except ValueError as exc:
            return self.error(str(exc))
        if not res:
            return []
        value, src, out, dst = res
        text_out = format_number(round(out, 6))
        return [Result(title=f"{format_number(value)} {src} = {text_out} {dst}",
                       subtitle="Enter kopiuje wynik", icon=self.icon,
                       copy_text=text_out, score=score)]

    def handle(self, query: Query) -> List[Result]:
        if not query.args:
            return self.usage()
        return self._results(query.args, 10) or self.error(
            "Nie znam tych jednostek – spróbuj np. „5 km na mile”")

    def handle_fallback(self, query: Query) -> List[Result]:
        try:
            return self._results(query.raw, 25)
        except Exception:
            return []
