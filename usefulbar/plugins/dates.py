"""Daty i odliczanie: `ile do 24.12` / `days until 24.12`, `data` / `date`, `data +30`.

  ile do 24.12         -> ile dni zostało (np. do świąt)
  ile do 2027-06-25    -> pełna data
  data                 -> dzisiejsza data, dzień tygodnia, numer tygodnia
  data +30             -> jaka data będzie za 30 dni
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from typing import List, Optional

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result

NAMED = {
    "święta": (12, 24), "swieta": (12, 24), "wigilia": (12, 24),
    "sylwester": (12, 31), "nowy rok": (1, 1), "walentynki": (2, 14),
    "dzień nauczyciela": (10, 14), "dzien nauczyciela": (10, 14),
    "christmas": (12, 24), "christmas eve": (12, 24), "new year's eve": (12, 31),
    "new year": (1, 1), "valentine's day": (2, 14), "valentines": (2, 14),
}


def _parts(d: date) -> dict:
    return {"weekday": t("dates.weekdays")[d.weekday()], "day": d.day,
            "month": t("dates.months")[d.month - 1], "year": d.year}


def full_date(d: date) -> str:
    """"Thursday, 24 December 2026" / "czwartek, 24 grudnia 2026"."""
    return t("dates.full", **_parts(d))


def short_date(d: date) -> str:
    """"24 December 2026 (Thursday)" / "24 grudnia 2026 (czwartek)"."""
    return t("dates.short", **_parts(d))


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
        return t("dates.day_one")
    return t("dates.day_many")


class DatesPlugin(Plugin):
    name = Text("dates.name")
    description = Text("dates.desc")
    keywords = ["ile", "data", "dzis", "dziś", "kalendarz", "days", "date", "today"]
    examples = Text("dates.examples")
    icon = "📅"

    def handle(self, query: Query) -> List[Result]:
        today = date.today()
        args = query.args.strip()
        if query.keyword in ("ile", "days"):
            target_text = re.sub(r"^(?:(?:dni|days)\s+)?(?:do|until|to)\s+", "", args,
                                 flags=re.IGNORECASE)
            if not target_text:
                return self.usage()
            try:
                target = parse_date(target_text, today)
            except ValueError:
                return self.error(t("dates.err.no_such"))
            if not target:
                return self.error(t("dates.err.give"))
            diff = (target - today).days
            weeks, days = divmod(abs(diff), 7)
            if diff > 0:
                title = t("dates.left", n=diff, days=plural_days(diff), date=short_date(target))
            elif diff < 0:
                title = t("dates.ago", n=-diff, days=plural_days(diff), date=short_date(target))
            else:
                title = t("dates.today")
            return [Result(title=title, subtitle=t("dates.weeks_sub", weeks=weeks, days=days),
                           icon=self.icon, copy_text=str(abs(diff)), score=10)]

        m = re.fullmatch(r"([+-])\s*(\d+)\s*(?:d|dni|days?)?", args)
        if m:
            delta = int(m.group(2)) * (1 if m.group(1) == "+" else -1)
            d = today + timedelta(days=delta)
            return [Result(title=full_date(d),
                           subtitle=t("dates.in" if delta > 0 else "dates.before", n=abs(delta)),
                           icon=self.icon, copy_text=d.isoformat(), score=10)]
        iso_week = today.isocalendar()[1]
        day_of_year = today.timetuple().tm_yday
        return [
            Result(title=full_date(today), subtitle=t("dates.copy_sub"),
                   icon=self.icon, copy_text=today.isoformat(), score=10),
            Result(title=t("dates.week", week=iso_week, day=day_of_year),
                   subtitle=t("dates.year_left", n=(date(today.year, 12, 31) - today).days),
                   icon="🗓️", copy_text=str(iso_week), score=9),
        ]
