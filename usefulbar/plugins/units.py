"""Przelicznik jednostek: `5 km na mile`, `20 c na f`, `2 gb na mb`.

Działa też bez słowa kluczowego – wystarczy wpisać "5 km na mile".
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result
from .calc import format_number

# jednostka -> (kategoria, ile jednostek bazowych); nazwy kategorii w i18n.py ("units.cat.<id>")
UNITS: Dict[str, Tuple[str, float]] = {
    # długość (metr)
    "mm": ("length", 0.001), "cm": ("length", 0.01), "dm": ("length", 0.1),
    "m": ("length", 1), "km": ("length", 1000), "in": ("length", 0.0254),
    "cal": ("length", 0.0254), "cale": ("length", 0.0254), "ft": ("length", 0.3048),
    "stopa": ("length", 0.3048), "stopy": ("length", 0.3048), "yd": ("length", 0.9144),
    "mi": ("length", 1609.344), "mila": ("length", 1609.344), "mile": ("length", 1609.344),
    "mil": ("length", 1609.344), "nmi": ("length", 1852),
    # masa (kilogram)
    "mg": ("mass", 1e-6), "g": ("mass", 0.001), "dag": ("mass", 0.01), "kg": ("mass", 1),
    "t": ("mass", 1000), "lb": ("mass", 0.45359237), "lbs": ("mass", 0.45359237),
    "funt": ("mass", 0.45359237), "funty": ("mass", 0.45359237), "oz": ("mass", 0.028349523),
    # objętość (litr)
    "ml": ("volume", 0.001), "l": ("volume", 1), "litr": ("volume", 1),
    "litry": ("volume", 1), "gal": ("volume", 3.785411784), "galon": ("volume", 3.785411784),
    "m3": ("volume", 1000), "szklanka": ("volume", 0.25), "szklanki": ("volume", 0.25),
    "łyżka": ("volume", 0.015), "łyżki": ("volume", 0.015),
    # dane (bajt)
    "b": ("data", 1), "kb": ("data", 1e3), "mb": ("data", 1e6), "gb": ("data", 1e9),
    "tb": ("data", 1e12), "kib": ("data", 1024), "mib": ("data", 1024 ** 2),
    "gib": ("data", 1024 ** 3), "bit": ("data", 1 / 8), "bity": ("data", 1 / 8),
    # czas (sekunda)
    "s": ("time", 1), "min": ("time", 60), "h": ("time", 3600), "doba": ("time", 86400),
    "dni": ("time", 86400), "dzień": ("time", 86400), "tydzień": ("time", 604800),
    "tygodnie": ("time", 604800), "rok": ("time", 31557600), "lata": ("time", 31557600),
    # prędkość (m/s)
    "m/s": ("speed", 1), "km/h": ("speed", 1 / 3.6), "mph": ("speed", 0.44704),
    "węzły": ("speed", 0.514444), "kn": ("speed", 0.514444),
    # powierzchnia (m²)
    "m2": ("area", 1), "km2": ("area", 1e6), "ha": ("area", 1e4),
    "ar": ("area", 100), "a": ("area", 100), "cm2": ("area", 1e-4),
    "akr": ("area", 4046.8564224),
}
# angielskie nazwy jednostek
UNITS.update({
    "inch": UNITS["in"], "inches": UNITS["in"], "foot": UNITS["ft"], "feet": UNITS["ft"],
    "miles": UNITS["mi"], "pound": UNITS["lb"], "pounds": UNITS["lb"],
    "liter": UNITS["l"], "liters": UNITS["l"], "litre": UNITS["l"], "litres": UNITS["l"],
    "cup": UNITS["szklanka"], "cups": UNITS["szklanki"], "tbsp": UNITS["łyżka"],
    "day": UNITS["doba"], "days": UNITS["doba"], "week": UNITS["tydzień"],
    "weeks": UNITS["tydzień"], "year": UNITS["rok"], "years": UNITS["rok"],
    "knots": UNITS["kn"], "acre": UNITS["akr"], "acres": UNITS["akr"],
})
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
            raise ValueError(t("units.err.mismatch", src=t(f"units.cat.{cat_s}"),
                               dst=t(f"units.cat.{cat_d}")))
        return value, src, value * f_s / f_d, dst
    return None


class UnitsPlugin(Plugin):
    name = Text("units.name")
    description = Text("units.desc")
    keywords = ["jedn", "unit", "przelicz", "convert"]
    examples = Text("units.examples")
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
                       subtitle=t("units.sub"), icon=self.icon,
                       copy_text=text_out, score=score)]

    def handle(self, query: Query) -> List[Result]:
        if not query.args:
            return self.usage()
        return self._results(query.args, 10) or self.error(t("units.err.unknown"))

    def handle_fallback(self, query: Query) -> List[Result]:
        try:
            return self._results(query.raw, 25)
        except Exception:
            return []
