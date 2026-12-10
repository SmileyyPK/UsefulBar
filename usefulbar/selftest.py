"""Szybki test bez okna: `python -m usefulbar --selftest`.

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
        "wtyczki załadowane bez błędów": not manager.load_errors,
        "co najmniej 12 wtyczek": len(manager.plugins) >= 12,
        "kalkulator": manager.search("calc 15% z 240", slow=False)[0].title == "36",
        "jednostki": manager.search("5 km na m", slow=False)[0].title == "5 km = 5000 m",
        "strefy czasowe": manager.search("15:00 nowy jork na pl", slow=False)[0].title.startswith("15:00 Nowy Jork"),
        "skrót": parse_hotkey("alt+space") == (["alt"], "space"),
        "czcionki interfejsu": len(list(FONTS_DIR.glob("*.ttf"))) >= 6,
        "certyfikaty do aktualizacji": Path(certifi.where()).is_file(),
    }
    for name, ok in checks.items():
        print(("OK   " if ok else "BŁĄD ") + name)
    for err in manager.load_errors:
        print(err)
    print(f"Wtyczki ({len(manager.plugins)}):", ", ".join(p.name for p in manager.plugins))
    return 0 if all(checks.values()) else 1
