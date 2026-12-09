"""Daty i odliczanie: `ile do 24.12`, `data`, `data +30`, `tydzień`.

  ile do 24.12         -> ile dni zostało (np. do świąt)
  ile do 2027-06-25    -> pełna data
  data                 -> dzisiejsza data, dzień tygodnia, numer tygodnia
  data +30             -> jaka data będzie za 30 dni
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from typing import List, Optional

from ..plugin_base import Plugin, Query, Result

DAYS = ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela"]
MONTHS = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca",
          "sierpnia", "września", "października", "listopada", "grudnia"]

NAMED = {
    "święta": (12, 24), "swieta": (12, 24), "wigilia": (12, 24),
    "sylwester": (12, 31), "nowy rok": (1, 1), "walentynki": (2, 14),
    "dzień nauczyciela": (10, 14), "dzien nauczyciela": (10, 14),
}


def pl_date(d: date) -> str:
    return f"{DAYS[d.weekday()]}, {d.day} {MONTHS[d.month - 1]} {d.year}"


def pl_date_short(d: date) -> str:
    """"24 grudnia 2026 (czwartek)" – pasuje po słowach "do" / "od"."""
    return f"{d.day} {MONTHS[d.month - 1]} {d.year} ({DAYS[d.weekday()]})"


def parse_date(text: str, today: Optional[date] = None) -> Optional[date]:
    today = today or date.today()
    text = text.strip().lower()
    if text in NAMED:
        month, day = NAMED[text]
        d = date(today.year, month, day)
        return d if d >= today else date(today.year + 1, month, day)
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.fullmatch(r"(\d{1,2})[./-](\d{1,2})(?:[./-](\d{2,4}))?", text)
    if m:
        day, month = int(m.group(1)), int(m.group(2))
        if m.group(3):
            year = int(m.group(3))
            year += 2000 if year < 100 else 0
            return date(year, month, day)
        d = date(today.year, month, day)
        return d if d >= today else date(today.year + 1, month, day)
    return None


def plural_days(n: int) -> str:
    n = abs(n)
    if n == 1:
        return "dzień"
    return "dni"


class DatesPlugin(Plugin):
    name = "Daty"
    description = "dzisiejsza data, odliczanie dni"
    keywords = ["ile", "data", "dzis", "dziś", "kalendarz"]
    examples = ["ile do 24.12", "ile do święta", "data", "data +100"]
    icon = "📅"

    def handle(self, query: Query) -> List[Result]:
        today = date.today()
        args = query.args.strip()
        if query.keyword == "ile":
            target_text = re.sub(r"^(dni\s+)?do\s+", "", args, flags=re.IGNORECASE)
            if not target_text:
                return self.usage()
            try:
                target = parse_date(target_text, today)
            except ValueError:
                return self.error("Taka data nie istnieje")
            if not target:
                return self.error("Podaj datę, np. 24.12 albo 2027-06-25")
            diff = (target - today).days
            weeks, days = divmod(abs(diff), 7)
            if diff > 0:
                title = f"Zostało {diff} {plural_days(diff)} do {pl_date_short(target)}"
            elif diff < 0:
                title = f"Minęło {-diff} {plural_days(diff)} od {pl_date_short(target)}"
            else:
                title = "To dzisiaj! 🎉"
            return [Result(title=title, subtitle=f"To {weeks} tyg. i {days} dni · Enter kopiuje liczbę dni",
                           icon=self.icon, copy_text=str(abs(diff)), score=10)]

        m = re.fullmatch(r"([+-])\s*(\d+)\s*(?:d|dni)?", args)
        if m:
            delta = int(m.group(2)) * (1 if m.group(1) == "+" else -1)
            d = today + timedelta(days=delta)
            return [Result(title=pl_date(d), subtitle=f"{'Za' if delta > 0 else 'Przed'} {abs(delta)} dni",
                           icon=self.icon, copy_text=d.isoformat(), score=10)]
        iso_week = today.isocalendar()[1]
        day_of_year = today.timetuple().tm_yday
        return [
            Result(title=pl_date(today), subtitle="Enter kopiuje datę (RRRR-MM-DD)",
                   icon=self.icon, copy_text=today.isoformat(), score=10),
            Result(title=f"Tydzień {iso_week}. · dzień {day_of_year}. roku",
                   subtitle=f"Do końca roku: {(date(today.year, 12, 31) - today).days} dni",
                   icon="🗓️", copy_text=str(iso_week), score=9),
        ]
