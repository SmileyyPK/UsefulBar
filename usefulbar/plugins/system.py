"""Polecenia systemowe i pomoc.

  ?  / pomoc        -> lista wszystkich wtyczek z przykładami
  ip                -> lokalny adres IP komputera
  zablokuj          -> blokada ekranu
  ustawienia        -> otwiera plik config.json
  wtyczki           -> otwiera folder na własne wtyczki
  wyjdz             -> zamyka UsefulBar
"""
from __future__ import annotations

import platform
import socket
from typing import List

from .. import platform_utils
from ..plugin_base import Plugin, Query, Result


def local_ip() -> str:
    # Połączenie UDP nic nie wysyła – służy tylko do ustalenia, która karta sieciowa jest aktywna.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


class HelpPlugin(Plugin):
    name = "Pomoc"
    description = "lista wszystkich poleceń"
    keywords = ["?", "pomoc", "help"]
    examples = ["?", "pomoc pogoda"]
    icon = "❓"

    def handle(self, query: Query) -> List[Result]:
        manager = self.ctx.manager
        if manager is None:
            return []
        needle = query.args.lower().strip()
        results: List[Result] = []
        for plugin in manager.plugins:
            hay = f"{plugin.name} {plugin.description} {' '.join(plugin.keywords)}".lower()
            if needle and needle not in hay:
                continue
            example = plugin.examples[0] if plugin.examples else plugin.keywords[0]
            kws = ", ".join(plugin.keywords[:6]) + ("…" if len(plugin.keywords) > 6 else "")
            results.append(Result(
                title=f"{plugin.name} – {plugin.description}",
                subtitle=f"Polecenia: {kws} · np. „{example}” · Tab wstawia przykład",
                icon=plugin.icon, complete_to=example + " ", hide_after=False))
        if needle and len(results) == 1:  # szczegóły jednej wtyczki
            plugin = next(p for p in manager.plugins
                          if needle in f"{p.name} {p.description} {' '.join(p.keywords)}".lower())
            results.extend(plugin.usage())
        for err in manager.load_errors[:3]:
            results.append(Result(title="Błąd ładowania wtyczki", subtitle=err.splitlines()[0],
                                  icon="⚠️", hide_after=False))
        return results


class SystemPlugin(Plugin):
    name = "System"
    description = "IP, blokada ekranu, ustawienia, wyjście"
    keywords = ["ip", "zablokuj", "lock", "ustawienia", "settings", "wtyczki",
                "plugins", "wyjdz", "wyjdź", "quit", "info"]
    examples = ["ip", "zablokuj", "ustawienia", "wtyczki", "info"]
    icon = "⚙️"

    def handle(self, query: Query) -> List[Result]:
        kw = query.keyword
        ctx = self.ctx
        if kw == "ip":
            ip = local_ip()
            return [Result(title=ip, subtitle=f"Lokalny adres IP ({socket.gethostname()}) · Enter kopiuje",
                           icon="🌐", copy_text=ip, score=10)]
        if kw in ("zablokuj", "lock"):
            return [Result(title="Zablokuj ekran", icon="🔒",
                           action=platform_utils.lock_screen, score=10)]
        if kw in ("ustawienia", "settings"):
            return [Result(title="Otwórz ustawienia (config.json)",
                           subtitle="Po zmianie uruchom UsefulBar ponownie", icon=self.icon,
                           action=lambda: ctx.open_path(str(ctx.config.path)), score=10),
                    Result(title="Otwórz folder danych", subtitle=str(ctx.data_dir), icon="📂",
                           action=lambda: ctx.open_path(str(ctx.data_dir)))]
        if kw in ("wtyczki", "plugins"):
            folder = ctx.data_dir / "plugins"
            return [Result(title="Otwórz folder własnych wtyczek",
                           subtitle=f"Wrzuć tu plik .py z klasą Plugin · {folder}",
                           icon="🧩", action=lambda: ctx.open_path(str(folder)), score=10)]
        if kw in ("wyjdz", "wyjdź", "quit"):
            return [Result(title="Zamknij UsefulBar", icon="👋", action=ctx.quit, score=10)]
        if kw == "info":
            n = len(ctx.manager.plugins) if ctx.manager else 0
            return [Result(
                title=f"UsefulBar · {platform_utils.platform_name()} · Python {platform.python_version()}",
                subtitle=f"Załadowane wtyczki: {n} · skrót: {ctx.config.get('hotkey')}",
                icon="ℹ️", hide_after=False, score=10)]
        return []
