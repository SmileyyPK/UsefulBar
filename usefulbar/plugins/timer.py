"""Minutniki, przypomnienia i Pomodoro.

  timer 10m                 -> minutnik 10 minut
  timer 1h 30m herbata      -> z własnym opisem
  timer 15:45 wyjście       -> do konkretnej godziny
  timer                     -> lista aktywnych minutników (Enter = anuluj)
  pomodoro                  -> 25 min pracy, potem 5 min przerwy
"""
from __future__ import annotations

import itertools
import re
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result

_UNIT_SECONDS = {
    "s": 1, "sek": 1, "sec": 1, "sekund": 1, "sekundy": 1,
    "secs": 1, "second": 1, "seconds": 1,
    "m": 60, "min": 60, "minut": 60, "minuty": 60, "minuta": 60,
    "mins": 60, "minute": 60, "minutes": 60,
    "h": 3600, "godz": 3600, "godzin": 3600, "godziny": 3600, "godzina": 3600,
    "hr": 3600, "hrs": 3600, "hour": 3600, "hours": 3600,
}
_PART = re.compile(r"(\d+(?:[.,]\d+)?)\s*([a-z]+)?", re.IGNORECASE)
_CLOCK = re.compile(r"^(?:(?:o|at)\s+)?(\d{1,2})[:.](\d{2})\b\s*(.*)$")


def parse_duration(text: str) -> Tuple[Optional[int], str]:
    """Zwraca (sekundy, opis). Opis to tekst po części czasowej."""
    text = text.strip()
    m = _CLOCK.match(text)
    if m:
        hour, minute = int(m.group(1)), int(m.group(2))
        if hour > 23 or minute > 59:
            return None, text
        now = datetime.now()
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        return int((target - now).total_seconds()), m.group(3).strip()

    total = 0.0
    pos = 0
    tokens = text.split()
    used = 0
    # zbieramy kolejne fragmenty typu "1h", "30m", "5 min"
    joined = " ".join(tokens)
    while pos < len(joined):
        m = _PART.match(joined, pos)
        if not m:
            break
        number = float(m.group(1).replace(",", "."))
        unit = (m.group(2) or "m").lower()  # sama liczba = minuty
        if unit not in _UNIT_SECONDS:
            break
        total += number * _UNIT_SECONDS[unit]
        pos = m.end()
        while pos < len(joined) and joined[pos] == " ":
            pos += 1
        used = pos
    if total <= 0:
        return None, text
    return int(round(total)), joined[used:].strip()


def human(seconds: float) -> str:
    seconds = max(0, int(round(seconds)))
    h, rest = divmod(seconds, 3600)
    m, s = divmod(rest, 60)
    parts = []
    if h:
        parts.append(f"{h} h")
    if m:
        parts.append(f"{m} min")
    if s and not h:
        parts.append(f"{s} s")
    return " ".join(parts) or "0 s"


@dataclass
class ActiveTimer:
    id: int
    label: str
    ends_at: float
    handle: Any = None


class TimerPlugin(Plugin):
    name = Text("timer.name")
    description = Text("timer.desc")
    keywords = ["timer", "minutnik", "przypomnij", "pomodoro", "remind"]
    examples = Text("timer.examples")
    icon = "⏱️"

    def __init__(self, ctx) -> None:
        super().__init__(ctx)
        self.timers: Dict[int, ActiveTimer] = {}
        self._ids = itertools.count(1)

    # --- logika ----------------------------------------------------------
    def start_timer(self, seconds: int, label: str, on_done=None) -> ActiveTimer:
        timer = ActiveTimer(id=next(self._ids), label=label, ends_at=time.time() + seconds)

        def fire() -> None:
            self.timers.pop(timer.id, None)
            self.ctx.notify(t("timer.done_title"), label or t("timer.done"), alert=True)
            if on_done:
                on_done()

        timer.handle = self.ctx.schedule(seconds, fire)
        self.timers[timer.id] = timer
        self.ctx.notify(t("timer.set_title"),
                        t("timer.set", label=label or t("timer.default_label"), time=human(seconds)))
        return timer

    def cancel_timer(self, timer_id: int) -> None:
        timer = self.timers.pop(timer_id, None)
        if timer:
            self.ctx.cancel(timer.handle)
            self.ctx.notify(t("timer.cancelled"), timer.label or "")

    def start_pomodoro(self, work_min: int = 25, break_min: int = 5) -> None:
        def start_break() -> None:
            self.start_timer(break_min * 60, t("timer.pomo_back"))
        self.start_timer(work_min * 60, t("timer.pomo_break", n=break_min),
                         on_done=start_break)

    # --- wyniki ------------------------------------------------------------
    def list_active(self) -> List[Result]:
        if not self.timers:
            return [Result(title=t("timer.none"),
                           subtitle=t("timer.none_sub"), icon=self.icon,
                           complete_to="timer ", hide_after=False)]
        now = time.time()
        return [Result(
            title=t("timer.left", label=tm.label or t("timer.default_label"),
                    time=human(tm.ends_at - now)),
            subtitle=t("timer.cancel_sub"), icon="⏳",
            action=lambda tid=tm.id: self.cancel_timer(tid))
            for tm in sorted(self.timers.values(), key=lambda tm: tm.ends_at)]

    def handle(self, query: Query) -> List[Result]:
        if query.keyword == "pomodoro":
            parts = [int(p) for p in query.args.split() if p.isdigit()]
            work = parts[0] if parts else 25
            brk = parts[1] if len(parts) > 1 else 5
            return [Result(title=t("timer.pomo", work=work, brk=brk),
                           subtitle=t("timer.pomo_sub"),
                           icon="🍅", action=lambda: self.start_pomodoro(work, brk), score=10)]
        args = query.args.strip()
        if not args or args in ("lista", "list"):
            return self.list_active()
        if args in ("stop", "anuluj", "wszystkie stop", "cancel", "stop all"):
            return [Result(title=t("timer.cancel_all", n=len(self.timers)),
                           icon="🛑", action=lambda: [self.cancel_timer(i) for i in list(self.timers)])]
        seconds, label = parse_duration(args)
        if not seconds:
            return self.error(t("timer.err.parse"))
        if seconds > 7 * 24 * 3600:
            return self.error(t("timer.err.max"))
        end = datetime.now() + timedelta(seconds=seconds)
        return [Result(
            title=t("timer.title", time=human(seconds)) + (f" – {label}" if label else ""),
            subtitle=t("timer.sub", time=f"{end:%H:%M:%S}"),
            icon=self.icon, action=lambda: self.start_timer(seconds, label), score=10)]
