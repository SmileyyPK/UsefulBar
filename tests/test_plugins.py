"""Testy logiki wtyczek – bez GUI i bez internetu.

Uruchom: python -m pytest
"""
from __future__ import annotations

import math
from datetime import date

import pytest

from usefulbar import i18n
from usefulbar.config import Config
from usefulbar.context import AppContext
from usefulbar.hotkey import parse_hotkey
from usefulbar.plugin_base import Query
from usefulbar.plugin_manager import PluginManager
from usefulbar.plugins import calc, currency, dates, timer, translate, units, worldtime
from usefulbar.plugins.apps import fuzzy_score
from usefulbar.plugins.notes import NotesPlugin
from usefulbar.plugins.password import PasswordPlugin


@pytest.fixture
def ctx(tmp_path):
    return AppContext(Config(tmp_path))


@pytest.fixture
def manager(ctx):
    m = PluginManager(ctx)
    ctx.manager = m
    m.load_all()
    return m


# --- kalkulator -------------------------------------------------------------
@pytest.mark.parametrize("expr,expected", [
    ("15% z 240", 36),
    ("15 % of 240", 36),
    ("2+2*2", 6),
    ("(2+3)^2", 25),
    ("2,5 * 4", 10),
    ("240 + 23%", 295.2),
    ("100 - 10%", 90),
    ("10 % 3", 1),
    ("50%", 0.5),
    ("sqrt(16) + silnia(4)", 28),
    ("10 : 4", 2.5),
])
def test_calc(expr, expected):
    assert calc.evaluate(expr) == pytest.approx(expected)


def test_calc_is_safe():
    for bad in ["__import__('os')", "open('x')", "().__class__", "2**99999"]:
        with pytest.raises(calc.CalcError):
            calc.evaluate(bad)


def test_calc_division_by_zero():
    with pytest.raises(calc.CalcError):
        calc.evaluate("1/0")


def test_calc_fallback_only_for_math():
    assert calc.looks_like_math("2+2")
    assert calc.looks_like_math("15% z 240")
    assert not calc.looks_like_math("kurs eur")
    assert not calc.looks_like_math("spotify")


def test_format_number():
    assert calc.format_number(4.0) == "4"
    assert calc.format_number(math.pi) == "3.141592654"


# --- waluty -----------------------------------------------------------------
def test_currency_parse():
    assert currency.parse("eur") == (1.0, "EUR", "PLN")
    assert currency.parse("100 usd na eur") == (100.0, "USD", "EUR")
    assert currency.parse("50,5 euro w zł") == (50.5, "EUR", "PLN")
    assert currency.parse("eur na") == (1.0, "EUR", "PLN")  # w trakcie pisania


def test_currency_with_fake_api(ctx, monkeypatch):
    rates = {"eur": 4.0, "usd": 3.5}

    def fake_get_json(url, params=None, **kw):
        code = url.rstrip("/").split("/")[-1]
        return {"rates": [{"mid": rates[code], "effectiveDate": "2026-12-09"}]}

    monkeypatch.setattr(ctx, "get_json", fake_get_json)
    plugin = currency.CurrencyPlugin(ctx)
    res = plugin.handle(Query.parse("kurs 10 eur"))
    assert res[0].title == "10 EUR = 40,00 PLN"
    res = plugin.handle(Query.parse("kurs 7 usd na eur"))
    assert res[0].copy_text == "6.12"


# --- minutnik ---------------------------------------------------------------
@pytest.mark.parametrize("text,seconds,label", [
    ("10m", 600, ""),
    ("90s", 90, ""),
    ("1h 30m pranie", 5400, "pranie"),
    ("5 min herbata", 300, "herbata"),
    ("1,5h", 5400, ""),
    ("15", 900, ""),
])
def test_timer_parse(text, seconds, label):
    assert timer.parse_duration(text) == (seconds, label)


def test_timer_clock_time():
    seconds, label = timer.parse_duration("23:59 spać")
    assert 0 < seconds <= 24 * 3600 and label == "spać"


def test_timer_rejects_garbage():
    assert timer.parse_duration("herbata")[0] is None


def test_timer_start_and_cancel(ctx):
    plugin = timer.TimerPlugin(ctx)
    t = plugin.start_timer(1000, "test")
    assert plugin.timers
    plugin.cancel_timer(t.id)
    assert not plugin.timers


# --- jednostki --------------------------------------------------------------
def test_units():
    assert units.convert("5 km na m")[2] == pytest.approx(5000)
    assert units.convert("100 f na c")[2] == pytest.approx(37.7778, rel=1e-4)
    assert units.convert("1 gib na mb")[2] == pytest.approx(1073.741824)
    assert units.convert("2 szklanki na ml")[2] == pytest.approx(500)
    assert units.convert("kurs eur") is None
    with pytest.raises(ValueError):
        units.convert("5 kg na km")


# --- daty -------------------------------------------------------------------
def test_dates():
    today = date(2026, 12, 9)
    assert dates.parse_date("24.12", today) == date(2026, 12, 24)
    assert dates.parse_date("1.12", today) == date(2027, 12, 1)  # już minęło -> za rok
    assert dates.parse_date("2027-06-25", today) == date(2027, 6, 25)
    assert dates.parse_date("święta", today) == date(2026, 12, 24)


# --- hasła i notatki --------------------------------------------------------
def test_password_length_and_variety(ctx):
    results = PasswordPlugin(ctx).handle(Query.parse("haslo 20"))
    pwd = results[0].copy_text
    assert len(pwd) == 20
    assert any(c.isupper() for c in pwd) and any(c.isdigit() for c in pwd)


def test_notes_roundtrip(ctx):
    plugin = NotesPlugin(ctx)
    plugin.add("kupić mleko")
    plugin.add("zadanie z matmy")
    assert [n["text"] for n in plugin.load()] == ["kupić mleko", "zadanie z matmy"]
    found = plugin.handle(Query.parse("notatki szukaj matm"))
    assert found[0].copy_text == "zadanie z matmy"
    plugin.delete(0)
    assert [n["text"] for n in plugin.load()] == ["zadanie z matmy"]


# --- aplikacje, skróty, menedżer --------------------------------------------
def test_fuzzy():
    assert fuzzy_score("spot", "Spotify") > fuzzy_score("spot", "Photo Booth")
    assert fuzzy_score("vsc", "Visual Studio Code") > 0
    assert fuzzy_score("xyz", "Safari") == 0


def test_parse_hotkey():
    assert parse_hotkey("Alt+Space") == (["alt"], "space")
    assert parse_hotkey("ctrl+shift+k") == (["ctrl", "shift"], "k")
    assert parse_hotkey("option+space") == (["alt"], "space")
    with pytest.raises(ValueError):
        parse_hotkey("foo+k")


def test_manager_routes_queries(manager):
    assert len(manager.plugins) >= 12
    assert not manager.load_errors
    assert manager.search("calc 2+2", slow=False)[0].title == "4"
    # bez słowa kluczowego – kalkulator jako pierwszy, Google na końcu
    res = manager.search("2*21", slow=False)
    assert res[0].title == "42"
    assert res[-1].title.startswith("Search Google")
    assert manager.search("5 km na m", slow=False)[0].title == "5 km = 5000 m"
    assert manager.search("yt lofi", slow=False)[0].subtitle.endswith("search_query=lofi")
    # wtyczki sieciowe nie działają w trybie szybkim
    assert manager.search("pogoda Kraków", slow=False) == []
    assert manager.keyword_completions("pog")[0].title == "pogoda"


def test_help_lists_plugins(manager):
    res = manager.search("?", slow=False)
    assert len(res) == len(manager.plugins)


def test_user_plugin_is_loaded(tmp_path):
    cfg = Config(tmp_path)
    (cfg.data_dir / "plugins" / "hello.py").write_text(
        "from usefulbar.plugin_base import Plugin, Result\n"
        "class Hello(Plugin):\n"
        "    name = 'Hello'\n"
        "    keywords = ['hej']\n"
        "    def handle(self, q):\n"
        "        return [Result(title='Cześć ' + q.args)]\n", encoding="utf-8")
    ctx = AppContext(cfg)
    m = PluginManager(ctx)
    m.load_all()
    assert m.search("hej Ola", slow=False)[0].title == "Cześć Ola"


# --- strefy czasowe ---------------------------------------------------------
def _fixed_now(iso):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return lambda: datetime.fromisoformat(iso).replace(tzinfo=ZoneInfo("Europe/Warsaw"))


def test_worldtime_parse():
    i18n.set_language("pl")  # polskie nazwy miast
    assert worldtime.parse_conversion("15:00 nowy jork na pl") == (
        15, 0, ("Nowy Jork", "America/New_York"), ("Polska", "Europe/Warsaw"))
    assert worldtime.parse_conversion("3pm londyn")[:3] == (15, 0, ("Londyn", "Europe/London"))
    assert worldtime.parse_conversion("9.30 pl -> tokio")[3] == ("Tokio", "Asia/Tokyo")
    assert worldtime.parse_conversion("15 km na m") is None
    assert worldtime.parse_conversion("25:00 tokio") is None
    assert worldtime.parse_conversion("23:59 spać") is None


def test_worldtime_conversion(ctx):
    i18n.set_language("pl")
    plugin = worldtime.WorldTimePlugin(ctx)
    plugin.now = _fixed_now("2026-12-10T12:00:00")
    res = plugin.handle_fallback(Query.parse("15:00 nowy jork na pl"))
    assert res[0].title == "15:00 Nowy Jork = 21:00 Polska" and res[0].copy_text == "21:00"
    res = plugin.handle(Query.parse("czas 20:00 pl na tokio"))
    assert res[0].title == "20:00 Polska = 04:00 Tokio (następnego dnia)"
    res = plugin.handle(Query.parse("czas tokio"))
    assert res[0].title == "Tokio: 20:00 (czwartek)"
    assert res[0].subtitle.startswith("+8 h względem Ciebie")
    assert len(plugin.handle(Query.parse("czas"))) == len(worldtime.OVERVIEW)
    assert plugin.handle(Query.parse("czas atlantyda"))[0].icon == "⚠️"


def test_worldtime_routed_without_keyword(manager):
    res = manager.search("15:00 nowy jork na pl", slow=False)
    assert res[0].title.startswith("15:00 New York = ")
    i18n.set_language("pl")
    res = manager.search("15:00 nowy jork na pl", slow=False)
    assert res[0].title.startswith("15:00 Nowy Jork = ")


def test_worldtime_in_english(ctx):
    plugin = worldtime.WorldTimePlugin(ctx)
    plugin.now = _fixed_now("2026-12-10T12:00:00")
    res = plugin.handle(Query.parse("time 20:00 warsaw to tokyo"))
    assert res[0].title == "20:00 Poland = 04:00 Tokyo (next day)"
    res = plugin.handle(Query.parse("time tokyo"))
    assert res[0].title == "Tokyo: 20:00 (Thursday)"
    assert res[0].subtitle.startswith("+8 h relative to you")


# --- tłumacz ----------------------------------------------------------------
def _fake_mymemory(answers):
    calls = []

    def fake_get_json(url, params=None, **kw):
        calls.append(params["langpair"])
        return answers[params["langpair"]]
    return fake_get_json, calls


def test_translate_split_target():
    assert translate.split_target("de: good morning") == ("de", "good morning")
    assert translate.split_target("hello: world") == (None, "hello: world")
    assert translate.split_target("hello") == (None, "hello")


def test_translate_to_polish(ctx, monkeypatch):
    fake, calls = _fake_mymemory({"autodetect|pl": {
        "responseStatus": 200, "responseData": {"translatedText": "cześć !",
                                                "detectedLanguage": "en-GB"}}})
    monkeypatch.setattr(ctx, "get_json", fake)
    res = translate.TranslatePlugin(ctx).handle(Query.parse("tl hello"))
    assert res[0].title == "cześć!" and res[0].copy_text == "cześć!"
    assert res[0].subtitle.startswith("English → Polish")
    i18n.set_language("pl")
    res = translate.TranslatePlugin(ctx).handle(Query.parse("tl hello"))
    assert res[0].subtitle.startswith("angielski → polski")


def test_translate_polish_goes_to_english(ctx, monkeypatch):
    fake, calls = _fake_mymemory({
        "autodetect|pl": {"responseStatus": 403,
                          "responseDetails": "PLEASE SELECT TWO DISTINCT LANGUAGES"},
        "pl|en": {"responseStatus": 200, "responseData": {"translatedText": "good morning"}},
    })
    monkeypatch.setattr(ctx, "get_json", fake)
    res = translate.TranslatePlugin(ctx).handle(Query.parse("tl dzień dobry"))
    assert res[0].title == "good morning" and calls == ["autodetect|pl", "pl|en"]


def test_translate_errors(ctx, monkeypatch):
    def offline(*a, **kw):
        raise OSError("no network")
    monkeypatch.setattr(ctx, "get_json", offline)
    res = translate.TranslatePlugin(ctx).handle(Query.parse("tl hello"))
    assert res[0].icon == "⚠️" and "internet" in res[0].title
    fake, _ = _fake_mymemory({"autodetect|pl": {"quotaFinished": True}})
    monkeypatch.setattr(ctx, "get_json", fake)
    assert "limit" in translate.TranslatePlugin(ctx).handle(Query.parse("tl hi"))[0].title


# --- angielskie aliasy poleceń ---------------------------------------------
def test_english_aliases(manager):
    assert manager.search("calc 30 of 120", slow=False)[0].title == "25%"
    assert manager.search("convert 5 km to m", slow=False)[0].title == "5 km = 5000 m"
    assert manager.search("2 cups to ml", slow=False)[0].title == "2 cups = 500 ml"
    assert " left until " in manager.search("days until 2099-01-01", slow=False)[0].title
    assert manager.search("coin", slow=False)[0].title in ("Heads 🦅", "Tails 🪙")
    assert manager.search("pick 1 3", slow=False)[0].title in ("1", "2", "3")
    assert len(manager.search("password 4 words", slow=False)[0].copy_text.split("-")) == 4
    assert timer.parse_duration("10 minutes tea") == (600, "tea")
    # polskie słowa kluczowe działają dalej
    i18n.set_language("pl")
    assert manager.search("ile do 2099-01-01", slow=False)[0].title.startswith("Zostało")
    assert manager.search("przelicz 5 km na m", slow=False)[0].title == "5 km = 5000 m"
    assert manager.search("moneta", slow=False)[0].title in ("Orzeł 🦅", "Reszka 🪙")
