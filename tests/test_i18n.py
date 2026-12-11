"""Interface language: English by default, Polish on request, both complete."""
from __future__ import annotations

import json
import os
import string
from unittest import mock

import pytest

from usefulbar import i18n
from usefulbar.config import Config
from usefulbar.context import AppContext
from usefulbar.plugin_manager import PluginManager


def _fields(text: str) -> set:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name is not None}


# --- the tables --------------------------------------------------------------
def test_every_key_exists_in_both_languages():
    en, pl = set(i18n.STRINGS["en"]), set(i18n.STRINGS["pl"])
    assert en - pl == set(), "missing in Polish"
    assert pl - en == set(), "missing in English"


def test_placeholders_and_types_match():
    for key, en in i18n.STRINGS["en"].items():
        pl = i18n.STRINGS["pl"][key]
        assert type(en) is type(pl), key
        if isinstance(en, str):
            assert _fields(en) == _fields(pl), key
        elif not key.endswith(".examples"):
            assert len(en) == len(pl), key


def test_no_empty_texts():
    for lang, table in i18n.STRINGS.items():
        for key, value in table.items():
            assert value, f"{lang}:{key}"


# --- switching ---------------------------------------------------------------
def test_default_language_is_english(tmp_path):
    cfg = Config(tmp_path)
    assert cfg.get("language") == "en"
    AppContext(cfg)
    assert i18n.get_language() == "en"
    assert i18n.t("tray.show") == "Show bar"


def test_old_config_without_language_gets_english(tmp_path):
    (tmp_path / "config.json").write_text(json.dumps({"hotkey": "alt+space"}), encoding="utf-8")
    i18n.set_language("pl")
    AppContext(Config(tmp_path))
    assert i18n.get_language() == "en"


def test_unknown_language_falls_back_to_english():
    assert i18n.set_language("de") == "en"
    assert i18n.set_language(None) == "en"


def test_switching_to_polish_changes_texts(tmp_path):
    ctx = AppContext(Config(tmp_path))
    manager = PluginManager(ctx)
    ctx.manager = manager
    manager.load_all()
    calc = next(p for p in manager.plugins if "calc" in p.keywords)
    assert calc.name == "Calculator"
    assert manager.search("calc 1/0", slow=False)[0].title == "Don't divide by zero 🙂"
    i18n.set_language("pl")
    assert calc.name == "Kalkulator"  # class attribute is read anew
    assert manager.search("calc 1/0", slow=False)[0].title == "Nie dziel przez zero 🙂"
    assert i18n.t("tray.show") == "Pokaż pasek"


def test_language_setting_persists(tmp_path):
    Config(tmp_path).set("language", "pl")
    cfg = Config(tmp_path)
    assert cfg.get("language") == "pl"
    AppContext(cfg)
    assert i18n.get_language() == "pl"


def test_plurals():
    assert [i18n.plural("results", n) for n in (1, 3, 14)] == ["1 result", "3 results", "14 results"]
    i18n.set_language("pl")
    assert [i18n.plural("results", n) for n in (1, 3, 5, 14, 22)] == [
        "1 wynik", "3 wyniki", "5 wyników", "14 wyników", "22 wyniki"]


def test_help_lists_examples_in_current_language(tmp_path):
    ctx = AppContext(Config(tmp_path))
    manager = PluginManager(ctx)
    ctx.manager = manager
    manager.load_all()
    titles = [r.title for r in manager.search("help weather", slow=False)]
    assert titles[0] == "Weather – current weather and forecast"
    i18n.set_language("pl")
    titles = [r.title for r in manager.search("pomoc pogoda", slow=False)]
    assert titles[0] == "Pogoda – aktualna pogoda i prognoza"


def test_user_plugin_with_plain_strings_still_works(tmp_path):
    from usefulbar.plugin_base import Plugin

    class Hello(Plugin):
        name = "Hello"
        description = "says hi"
        keywords = ["hey"]

    plugin = Hello(AppContext(Config(tmp_path)))
    assert plugin.name == "Hello"
    assert plugin.error("x")[0].subtitle == "Hello"
    assert Plugin(plugin.ctx).name == "Plugin"


# --- the window (Qt, without a screen) ---------------------------------------
def test_tray_menu_switches_language(tmp_path):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication

    from usefulbar import app as app_module

    qapp = QApplication.instance() or QApplication([])
    cfg = Config(tmp_path)  # temporary settings: the user's real config.json is never touched
    with mock.patch.object(app_module, "create_hotkey", return_value=(None, [])):
        bar = app_module.UsefulBarApp(qapp, cfg)
    try:
        def labels():
            out = []
            for act in bar._menu.actions():
                out.append(act.menu().title() if act.menu() else act.text())
            return out

        assert "Show bar" in labels() and "Language" in labels()
        assert bar.window.input.placeholderText().startswith("Type a command")
        bar.set_language("pl")
        assert "Pokaż pasek" in labels() and "Język" in labels()
        assert bar.window.input.placeholderText().startswith("Wpisz polecenie")
        assert bar.hotkey_label == "Skrót nieaktywny – kliknij ikonę w zasobniku"
        assert json.loads(cfg.path.read_text(encoding="utf-8"))["language"] == "pl"
        checked = [a.text() for a in bar.language_actions.actions() if a.isChecked()]
        assert checked == ["Polski"]
        bar.set_language("en")
        assert "Show bar" in labels()
    finally:
        bar.clip_timer.stop()
        bar.tray.hide()


def test_pretty_hotkey_follows_language():
    pytest.importorskip("PySide6")
    from usefulbar import app as app_module

    with mock.patch.object(app_module.platform_utils, "IS_MAC", False):
        assert app_module.pretty_hotkey("alt+space") == "Alt+Space"
        i18n.set_language("pl")
        assert app_module.pretty_hotkey("alt+space") == "Alt+Spacja"

