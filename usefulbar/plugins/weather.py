"""Pogoda z Open-Meteo (darmowe API bez klucza).

  pogoda             -> miasto domyślne z konfiguracji
  pogoda Kraków      -> aktualna pogoda + prognoza na 3 dni
"""
from __future__ import annotations

from datetime import date
from typing import List
from urllib.parse import quote

from ..plugin_base import Plugin, Query, Result

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Kody pogody WMO -> (opis, emoji)
WMO = {
    0: ("bezchmurnie", "☀️"), 1: ("przeważnie słonecznie", "🌤️"), 2: ("częściowe zachmurzenie", "⛅"),
    3: ("pochmurno", "☁️"), 45: ("mgła", "🌫️"), 48: ("szadź", "🌫️"),
    51: ("lekka mżawka", "🌦️"), 53: ("mżawka", "🌦️"), 55: ("gęsta mżawka", "🌧️"),
    56: ("marznąca mżawka", "🌧️"), 57: ("marznąca mżawka", "🌧️"),
    61: ("słaby deszcz", "🌦️"), 63: ("deszcz", "🌧️"), 65: ("ulewa", "🌧️"),
    66: ("marznący deszcz", "🌧️"), 67: ("marznący deszcz", "🌧️"),
    71: ("słaby śnieg", "🌨️"), 73: ("śnieg", "🌨️"), 75: ("intensywny śnieg", "❄️"),
    77: ("ziarna śniegu", "🌨️"), 80: ("przelotny deszcz", "🌦️"), 81: ("przelotne opady", "🌧️"),
    82: ("gwałtowne ulewy", "⛈️"), 85: ("przelotny śnieg", "🌨️"), 86: ("śnieżyca", "❄️"),
    95: ("burza", "⛈️"), 96: ("burza z gradem", "⛈️"), 99: ("silna burza z gradem", "⛈️"),
}
DAYS = ["pon", "wt", "śr", "czw", "pt", "sob", "niedz"]


def describe(code: int):
    return WMO.get(int(code), ("?", "🌡️"))


class WeatherPlugin(Plugin):
    name = "Pogoda"
    description = "aktualna pogoda i prognoza"
    keywords = ["pogoda", "weather", "prognoza"]
    examples = ["pogoda", "pogoda Kraków", "pogoda Gdańsk"]
    icon = "🌤️"
    slow = True

    def handle(self, query: Query) -> List[Result]:
        city = query.args.strip() or self.ctx.config.get("default_city", "Warszawa")
        if len(city) < 2:
            return []
        try:
            geo = self.ctx.get_json(GEO_URL, {"name": city, "count": 1, "language": "pl"},
                                    cache_seconds=86400)
        except Exception:
            return self.error("Brak połączenia z serwisem pogody")
        if not geo.get("results"):
            return self.error(f"Nie znaleziono miejscowości „{city}”")
        place = geo["results"][0]
        try:
            data = self.ctx.get_json(FORECAST_URL, {
                "latitude": place["latitude"], "longitude": place["longitude"],
                "current": "temperature_2m,apparent_temperature,weather_code,wind_speed_10m,relative_humidity_2m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "auto", "forecast_days": 4,
            }, cache_seconds=900)
        except Exception:
            return self.error("Nie udało się pobrać prognozy")

        cur = data["current"]
        desc, emoji = describe(cur["weather_code"])
        where = place["name"] + (f", {place.get('country', '')}" if place.get("country") else "")
        open_web = lambda: self.ctx.open_url(  # noqa: E731
            f"https://www.google.com/search?q=pogoda+{quote(place['name'])}")
        results = [Result(
            title=f"{where}: {round(cur['temperature_2m'])}°C, {desc}",
            subtitle=(f"Odczuwalna {round(cur['apparent_temperature'])}°C · wiatr "
                      f"{round(cur['wind_speed_10m'])} km/h · wilgotność {cur['relative_humidity_2m']}%"),
            icon=emoji, action=open_web, score=10)]

        daily = data["daily"]
        for i, day in enumerate(daily["time"][1:4], start=1):
            d = date.fromisoformat(day)
            label = "jutro" if i == 1 else f"{DAYS[d.weekday()]} {d.day}.{d.month:02d}"
            ddesc, demoji = describe(daily["weather_code"][i])
            rain = daily.get("precipitation_probability_max", [None] * 5)[i]
            results.append(Result(
                title=f"{label}: {round(daily['temperature_2m_min'][i])}…"
                      f"{round(daily['temperature_2m_max'][i])}°C, {ddesc}",
                subtitle=f"Szansa opadów {rain}%" if rain is not None else "",
                icon=demoji, action=open_web, score=9 - i))
        return results
