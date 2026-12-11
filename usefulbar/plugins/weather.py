"""Pogoda z Open-Meteo (darmowe API bez klucza).

  pogoda             -> miasto domyślne z konfiguracji
  pogoda Kraków      -> aktualna pogoda + prognoza na 3 dni
"""
from __future__ import annotations

from datetime import date
from typing import List
from urllib.parse import quote

from ..i18n import Text, get_language, t
from ..plugin_base import Plugin, Query, Result

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Kody pogody WMO -> emoji; opisy są w i18n.py (klucze "wx.code.<kod>")
WMO = {
    0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️", 45: "🌫️", 48: "🌫️",
    51: "🌦️", 53: "🌦️", 55: "🌧️", 56: "🌧️", 57: "🌧️",
    61: "🌦️", 63: "🌧️", 65: "🌧️", 66: "🌧️", 67: "🌧️",
    71: "🌨️", 73: "🌨️", 75: "❄️", 77: "🌨️", 80: "🌦️", 81: "🌧️",
    82: "⛈️", 85: "🌨️", 86: "❄️", 95: "⛈️", 96: "⛈️", 99: "⛈️",
}


def describe(code: int):
    code = int(code)
    if code not in WMO:
        return "?", "🌡️"
    return t(f"wx.code.{code}"), WMO[code]


class WeatherPlugin(Plugin):
    name = Text("wx.name")
    description = Text("wx.desc")
    keywords = ["pogoda", "weather", "prognoza", "forecast"]
    examples = Text("wx.examples")
    icon = "🌤️"
    slow = True

    def handle(self, query: Query) -> List[Result]:
        city = query.args.strip() or self.ctx.config.get("default_city", "Warszawa")
        if len(city) < 2:
            return []
        try:
            geo = self.ctx.get_json(GEO_URL, {"name": city, "count": 1, "language": get_language()},
                                    cache_seconds=86400)
        except Exception:
            return self.error(t("wx.err.offline"))
        if not geo.get("results"):
            return self.error(t("wx.err.not_found", city=city))
        place = geo["results"][0]
        try:
            data = self.ctx.get_json(FORECAST_URL, {
                "latitude": place["latitude"], "longitude": place["longitude"],
                "current": "temperature_2m,apparent_temperature,weather_code,wind_speed_10m,relative_humidity_2m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "auto", "forecast_days": 4,
            }, cache_seconds=900)
        except Exception:
            return self.error(t("wx.err.forecast"))

        cur = data["current"]
        desc, emoji = describe(cur["weather_code"])
        where = place["name"] + (f", {place.get('country', '')}" if place.get("country") else "")
        open_web = lambda: self.ctx.open_url(  # noqa: E731
            f"https://www.google.com/search?q={quote(t('wx.search'))}+{quote(place['name'])}")
        results = [Result(
            title=f"{where}: {round(cur['temperature_2m'])}°C, {desc}",
            subtitle=t("wx.sub", feels=round(cur["apparent_temperature"]),
                       wind=round(cur["wind_speed_10m"]), humidity=cur["relative_humidity_2m"]),
            icon=emoji, action=open_web, score=10)]

        daily = data["daily"]
        for i, day in enumerate(daily["time"][1:4], start=1):
            d = date.fromisoformat(day)
            label = t("wx.tomorrow") if i == 1 else f"{t('wx.days')[d.weekday()]} {d.day}.{d.month:02d}"
            ddesc, demoji = describe(daily["weather_code"][i])
            rain = daily.get("precipitation_probability_max", [None] * 5)[i]
            results.append(Result(
                title=f"{label}: {round(daily['temperature_2m_min'][i])}…"
                      f"{round(daily['temperature_2m_max'][i])}°C, {ddesc}",
                subtitle=t("wx.rain", rain=rain) if rain is not None else "",
                icon=demoji, action=open_web, score=9 - i))
        return results
