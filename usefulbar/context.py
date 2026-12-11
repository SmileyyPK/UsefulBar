"""Kontekst aplikacji przekazywany wtyczkom.

Wtyczki nie odwołują się bezpośrednio do Qt ani do systemu – używają metod
kontekstu. Dzięki temu łatwo je testować (patrz `tests/`), a kod zależny od
systemu (Windows / macOS) jest w jednym miejscu (`platform_utils.py`).
"""
from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests

from . import i18n, platform_utils
from .config import Config

USER_AGENT = "UsefulBar/1.0 (+desktop quick launcher)"


class AppContext:
    def __init__(self, config: Config) -> None:
        self.config = config
        i18n.set_language(config.get("language"))  # English unless the user picked Polish
        self.data_dir: Path = config.data_dir
        self.clipboard_history: List[str] = []
        self._http_cache: Dict[str, Tuple[float, Any]] = {}
        self._cache_lock = threading.Lock()
        self.manager = None  # PluginManager – ustawiany przez aplikację
        self.history: List[str] = []  # ostatnie polecenia (bieżąca sesja + plik)

    def quit(self) -> None:
        """Zamyka aplikację (implementacja w wersji Qt)."""

    def show_text(self, text: str) -> None:
        """Wstawia tekst w pole wyszukiwania (implementacja w wersji Qt)."""

    # --- akcje systemowe -----------------------------------------------
    def open_url(self, url: str) -> None:
        platform_utils.open_url(url)

    def open_path(self, path: str) -> None:
        platform_utils.open_path(path)

    def copy(self, text: str) -> None:
        """Kopiuje tekst do schowka (implementacja w wersji Qt)."""
        self._last_copied = text

    def notify(self, title: str, message: str, alert: bool = False) -> None:
        """Pokazuje powiadomienie. `alert=True` – dodatkowo okienko + dźwięk."""
        print(f"[{title}] {message}")

    def schedule(self, seconds: float, callback: Callable[[], None]) -> Any:
        """Wywołuje `callback` w wątku GUI po `seconds` sekundach."""
        timer = threading.Timer(seconds, callback)
        timer.daemon = True
        timer.start()
        return timer

    def cancel(self, handle: Any) -> None:
        try:
            handle.cancel()
        except Exception:
            pass

    # --- internet --------------------------------------------------------
    def get_json(self, url: str, params: Optional[dict] = None,
                 cache_seconds: int = 600, timeout: float = 6.0) -> Any:
        """GET + JSON z prostą pamięcią podręczną (żeby nie odpytywać API
        przy każdym naciśnięciu klawisza)."""
        key = url + "?" + "&".join(f"{k}={v}" for k, v in sorted((params or {}).items()))
        now = time.time()
        with self._cache_lock:
            hit = self._http_cache.get(key)
            if hit and now - hit[0] < cache_seconds:
                return hit[1]
        resp = requests.get(url, params=params, timeout=timeout,
                            headers={"User-Agent": USER_AGENT})
        resp.raise_for_status()
        data = resp.json()
        with self._cache_lock:
            self._http_cache[key] = (now, data)
        return data
