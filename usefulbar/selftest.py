"""Szybki test bez okna: `python -m usefulbar --selftest` (wypisuje po angielsku).

Sprawdza, czy wszystkie wtyczki się ładują i odpowiadają. Używa go też CI,
żeby upewnić się, że spakowana aplikacja (.app / .exe) ma wszystkie moduły.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path


def selftest() -> int:
    from .config import Config
    from .context import AppContext
    from .hotkey import parse_hotkey
    from .i18n import STRINGS
    from .plugin_manager import PluginManager
    from .theme import FONTS_DIR

    import certifi
    import PySide6.QtNetwork  # noqa: F401

    from . import updates  # noqa: F401
    import PySide6.QtWidgets  # noqa: F401

    if sys.platform == "win32":
        import keyboard  # noqa: F401

    ctx = AppContext(Config(tempfile.mkdtemp(prefix="usefulbar-selftest-")))
    manager = PluginManager(ctx)
    ctx.manager = manager
    manager.load_all()

    checks = {
        "plugins loaded without errors": not manager.load_errors,
        "at least 12 plugins": len(manager.plugins) >= 12,
        "calculator": manager.search("calc 15% of 240", slow=False)[0].title == "36",
        "units": manager.search("5 km to m", slow=False)[0].title == "5 km = 5000 m",
        "time zones": manager.search("15:00 new york to pl", slow=False)[0].title.startswith("15:00 New York"),
        "hotkey": parse_hotkey("alt+space") == (["alt"], "space"),
        "interface fonts": len(list(FONTS_DIR.glob("*.ttf"))) >= 6,
        "update certificates": Path(certifi.where()).is_file(),
        "both languages": set(STRINGS) == {"en", "pl"} and set(STRINGS["en"]) == set(STRINGS["pl"]),
    }
    for name, ok in checks.items():
        print(("OK    " if ok else "ERROR ") + name)
    for err in manager.load_errors:
        print(err)
    print(f"Plugins ({len(manager.plugins)}):", ", ".join(p.name for p in manager.plugins))
    return 0 if all(checks.values()) else 1
