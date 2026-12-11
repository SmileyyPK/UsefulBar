"""Strefy czasowe: która godzina na świecie i przeliczanie godzin.

  czas tokio               -> Tokio: 23:15 (czwartek), +8 h względem Ciebie
  czas                     -> godzina w kilku dużych miastach
  15:00 nowy jork na pl    -> 15:00 w Nowym Jorku = 21:00 w Polsce
  czas 9:30 pl na tokio    -> to samo ze słowem kluczowym
  3pm londyn               -> bez celu: przelicza na Twoją strefę

Działa offline: strefy z bazy IANA (systemowej albo z pakietu tzdata).
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta, tzinfo
from typing import List, Optional, Tuple

try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:  # pragma: no cover - Python < 3.9
    ZoneInfo = None  # type: ignore

    class ZoneInfoNotFoundError(Exception):  # type: ignore
        pass

from ..i18n import Text, get_language, t
from ..plugin_base import Plugin, Query, Result

# nazwy wpisywane przez użytkownika -> (nazwa po polsku, nazwa po angielsku, strefa IANA)
_CITIES = {
    ("pl", "polska", "polsce", "polski", "warszawa", "warszawie", "kraków", "krakow",
     "poland", "warsaw"):
        ("Polska", "Poland", "Europe/Warsaw"),
    ("tokio", "tokyo", "japonia", "japan", "jp"): ("Tokio", "Tokyo", "Asia/Tokyo"),
    ("nowy jork", "new york", "nyc", "ny", "nowym jorku"): ("Nowy Jork", "New York", "America/New_York"),
    ("los angeles", "la", "kalifornia", "san francisco", "sf"):
        ("Los Angeles", "Los Angeles", "America/Los_Angeles"),
    ("chicago",): ("Chicago", "Chicago", "America/Chicago"),
    ("denver",): ("Denver", "Denver", "America/Denver"),
    ("toronto",): ("Toronto", "Toronto", "America/Toronto"),
    ("vancouver",): ("Vancouver", "Vancouver", "America/Vancouver"),
    ("meksyk", "mexico", "mexico city"): ("Meksyk", "Mexico City", "America/Mexico_City"),
    ("sao paulo", "são paulo", "brazylia", "brazil"): ("São Paulo", "São Paulo", "America/Sao_Paulo"),
    ("buenos aires", "argentyna"): ("Buenos Aires", "Buenos Aires", "America/Argentina/Buenos_Aires"),
    ("londyn", "london", "uk", "anglia", "wielka brytania"): ("Londyn", "London", "Europe/London"),
    ("dublin", "irlandia"): ("Dublin", "Dublin", "Europe/Dublin"),
    ("lizbona", "lisbon", "portugalia"): ("Lizbona", "Lisbon", "Europe/Lisbon"),
    ("paryż", "paryz", "paris", "francja"): ("Paryż", "Paris", "Europe/Paris"),
    ("berlin", "niemcy", "de"): ("Berlin", "Berlin", "Europe/Berlin"),
    ("madryt", "madrid", "hiszpania"): ("Madryt", "Madrid", "Europe/Madrid"),
    ("rzym", "rome", "włochy", "wlochy"): ("Rzym", "Rome", "Europe/Rome"),
    ("amsterdam", "holandia"): ("Amsterdam", "Amsterdam", "Europe/Amsterdam"),
    ("praga", "prague", "czechy"): ("Praga", "Prague", "Europe/Prague"),
    ("wiedeń", "wieden", "vienna", "austria"): ("Wiedeń", "Vienna", "Europe/Vienna"),
    ("sztokholm", "stockholm", "szwecja"): ("Sztokholm", "Stockholm", "Europe/Stockholm"),
    ("oslo", "norwegia"): ("Oslo", "Oslo", "Europe/Oslo"),
    ("helsinki", "finlandia"): ("Helsinki", "Helsinki", "Europe/Helsinki"),
    ("ateny", "athens", "grecja"): ("Ateny", "Athens", "Europe/Athens"),
    ("kijów", "kijow", "kyiv", "kiev", "ukraina"): ("Kijów", "Kyiv", "Europe/Kyiv"),
    ("wilno", "vilnius", "litwa"): ("Wilno", "Vilnius", "Europe/Vilnius"),
    ("stambuł", "stambul", "istanbul", "turcja"): ("Stambuł", "Istanbul", "Europe/Istanbul"),
    ("moskwa", "moscow", "rosja"): ("Moskwa", "Moscow", "Europe/Moscow"),
    ("dubaj", "dubai", "zea"): ("Dubaj", "Dubai", "Asia/Dubai"),
    ("kair", "cairo", "egipt"): ("Kair", "Cairo", "Africa/Cairo"),
    ("johannesburg", "rpa"): ("Johannesburg", "Johannesburg", "Africa/Johannesburg"),
    ("delhi", "new delhi", "indie", "india", "mumbaj", "mumbai"): ("Delhi", "Delhi", "Asia/Kolkata"),
    ("bangkok", "tajlandia"): ("Bangkok", "Bangkok", "Asia/Bangkok"),
    ("singapur", "singapore"): ("Singapur", "Singapore", "Asia/Singapore"),
    ("hongkong", "hong kong"): ("Hongkong", "Hong Kong", "Asia/Hong_Kong"),
    ("pekin", "beijing", "szanghaj", "shanghai", "chiny", "china"): ("Pekin", "Beijing", "Asia/Shanghai"),
    ("seul", "seoul", "korea"): ("Seul", "Seoul", "Asia/Seoul"),
    ("sydney", "australia"): ("Sydney", "Sydney", "Australia/Sydney"),
    ("melbourne",): ("Melbourne", "Melbourne", "Australia/Melbourne"),
    ("auckland", "nowa zelandia"): ("Auckland", "Auckland", "Pacific/Auckland"),
    ("honolulu", "hawaje"): ("Honolulu", "Honolulu", "Pacific/Honolulu"),
    ("utc", "gmt"): ("UTC", "UTC", "UTC"),
}
_NAMES = {iana: (pl, en) for pl, en, iana in _CITIES.values()}


def city_name(iana: str) -> str:
    """Nazwa miasta w języku interfejsu ("Nowy Jork" / "New York")."""
    pl, en = _NAMES[iana]
    return pl if get_language() == "pl" else en


CITIES = {alias: iana for aliases, (_, _, iana) in _CITIES.items() for alias in aliases}

# strefy pokazywane po samym "czas" / "time"
OVERVIEW = ["Europe/Warsaw", "Europe/London", "America/New_York", "America/Los_Angeles",
            "Asia/Tokyo", "Australia/Sydney"]


def weekday(d) -> str:
    return t("dates.weekdays")[d.weekday()]

_TIME = re.compile(
    r"^\s*(?P<h>\d{1,2})(?:[:.](?P<m>\d{2}))?\s*(?P<ampm>am|pm)?"
    r"\s+(?P<rest>.+?)\s*$", re.IGNORECASE)
_SPLIT = re.compile(r"\s+(?:na|w|do|to|in|->)\s+|\s*->\s*", re.IGNORECASE)


class ZoneError(ValueError):
    pass


def find_zone(name: str) -> Optional[Tuple[str, str]]:
    """Zwraca (nazwa wyświetlana, strefa IANA) albo None."""
    key = " ".join(name.lower().split())
    if key in CITIES:
        return city_name(CITIES[key]), CITIES[key]
    if "/" in name and ZoneInfo is not None:  # np. Europe/Warsaw
        try:
            ZoneInfo(name.strip())
            return name.strip().split("/")[-1].replace("_", " "), name.strip()
        except (ZoneInfoNotFoundError, ValueError):
            return None
    return None


def zone(iana: str) -> tzinfo:
    if ZoneInfo is None:
        raise ZoneError(t("wt.err.python"))
    try:
        return ZoneInfo(iana)
    except ZoneInfoNotFoundError as exc:
        raise ZoneError(t("wt.err.tzdata", iana=iana)) from exc


def offset_text(hours: float) -> str:
    if hours == 0:
        return t("wt.same")
    sign = "+" if hours > 0 else "−"
    value = abs(hours)
    num = str(int(value)) if value.is_integer() else f"{value:g}".replace(".", t("num.decimal"))
    return t("wt.offset", sign=sign, num=num)


def parse_conversion(text: str) -> Optional[Tuple[int, int, Tuple[str, str], Optional[Tuple[str, str]]]]:
    """"15:00 nowy jork na pl" -> (15, 0, źródło, cel). Cel None = strefa lokalna."""
    m = _TIME.match(text)
    if not m:
        return None
    hour, minute = int(m.group("h")), int(m.group("m") or 0)
    ampm = (m.group("ampm") or "").lower()
    if ampm:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if ampm == "pm" else 0)
    if hour > 23 or minute > 59:
        return None
    parts = _SPLIT.split(m.group("rest"), maxsplit=1)
    src = find_zone(parts[0])
    if not src:
        return None
    dst = None
    if len(parts) > 1:
        dst = find_zone(parts[1])
        if not dst:
            return None
    return hour, minute, src, dst


def convert(hour: int, minute: int, src_iana: str, dst_tz: tzinfo,
            day: Optional[date] = None) -> datetime:
    day = day or datetime.now(zone(src_iana)).date()
    start = datetime(day.year, day.month, day.day, hour, minute, tzinfo=zone(src_iana))
    return start.astimezone(dst_tz)


def day_shift(src: datetime, dst: datetime) -> str:
    diff = (dst.date() - src.date()).days
    return {1: t("wt.next_day"), -1: t("wt.prev_day")}.get(diff, "")


class WorldTimePlugin(Plugin):
    name = Text("wt.name")
    description = Text("wt.desc")
    keywords = ["czas", "strefa", "godzina", "time", "zone"]
    examples = Text("wt.examples")
    icon = "🕒"
    fallback = True

    def __init__(self, ctx) -> None:
        super().__init__(ctx)
        self.now = lambda: datetime.now().astimezone()  # podmieniane w testach

    def _local(self) -> Tuple[str, tzinfo]:
        local = self.now().tzinfo
        assert local is not None
        return t("wt.local"), local

    def _offset_hours(self, tz: tzinfo) -> float:
        now = self.now()
        return ((now.astimezone(tz).utcoffset() or timedelta())
                - (now.utcoffset() or timedelta())).total_seconds() / 3600

    def _city_now(self, label: str, iana: str, score: float) -> Result:
        when = self.now().astimezone(zone(iana))
        hm = when.strftime("%H:%M")
        return Result(title=f"{label}: {hm} ({weekday(when)})",
                      subtitle=t("wt.city_sub", offset=offset_text(self._offset_hours(zone(iana))),
                                 iana=iana),
                      icon=self.icon, copy_text=hm, score=score)

    def _conversion(self, parsed, score: float) -> List[Result]:
        hour, minute, (src_name, src_iana), dst = parsed
        where, dst_tz = (dst[0], zone(dst[1])) if dst else self._local()
        today = self.now().astimezone(zone(src_iana)).date()
        src_dt = datetime(today.year, today.month, today.day, hour, minute,
                          tzinfo=zone(src_iana))
        out = convert(hour, minute, src_iana, dst_tz, today)
        hm = out.strftime("%H:%M")
        return [Result(
            title=f"{src_dt:%H:%M} {src_name} = {hm} {where}{day_shift(src_dt, out)}",
            subtitle=t("wt.conv_sub", weekday=weekday(out)),
            icon=self.icon, copy_text=hm, score=score)]

    def handle(self, query: Query) -> List[Result]:
        args = query.args.strip()
        try:
            if not args:
                return [self._city_now(city_name(iana), iana, 10 - i)
                        for i, iana in enumerate(OVERVIEW)]
            parsed = parse_conversion(args)
            if parsed:
                return self._conversion(parsed, 10)
            found = find_zone(args)
            if found:
                return [self._city_now(found[0], found[1], 10)]
        except ZoneError as exc:
            return self.error(str(exc))
        return self.error(t("wt.err.unknown"))

    def handle_fallback(self, query: Query) -> List[Result]:
        try:
            parsed = parse_conversion(query.raw)
            return self._conversion(parsed, 25) if parsed else []
        except Exception:
            return []
