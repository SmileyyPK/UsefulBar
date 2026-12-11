"""Konfiguracja użytkownika – plik JSON w katalogu domowym.

Windows: %APPDATA%\\UsefulBar\\config.json
macOS:   ~/Library/Application Support/UsefulBar/config.json
Linux:   ~/.config/usefulbar/config.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

from .i18n import t

DEFAULTS: Dict[str, Any] = {
    # Interface language: "en" (default) or "pl". A config without this key gets English.
    "language": "en",
    # Skrót globalny. Format: modyfikatory + klawisz, np. "alt+space", "ctrl+shift+k".
    "hotkey": "alt+space",
    "default_city": "Warszawa",
    "base_currency": "PLN",
    "max_results": 8,
    "theme": "dark",  # tylko ciemny motyw; stara wartość "light" jest ignorowana
    "clipboard_history_size": 25,
    # Własne wyszukiwarki: słowo kluczowe -> adres z {q}
    "search_engines": {},
}


def default_data_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return base / "UsefulBar"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "UsefulBar"
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "usefulbar"


class Config:
    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = Path(data_dir) if data_dir else default_data_dir()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "plugins").mkdir(exist_ok=True)
        self.path = self.data_dir / "config.json"
        self.values: Dict[str, Any] = dict(DEFAULTS)
        self.load()

    def load(self) -> None:
        if self.path.exists():
            try:
                self.values.update(json.loads(self.path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError) as exc:
                print(t("config.load_error", error=exc))
        else:
            self.save()

    def save(self) -> None:
        self.path.write_text(json.dumps(self.values, indent=2, ensure_ascii=False),
                             encoding="utf-8")

    def get(self, key: str, default: Any = None) -> Any:
        return self.values.get(key, DEFAULTS.get(key, default))

    def set(self, key: str, value: Any) -> None:
        self.values[key] = value
        self.save()
