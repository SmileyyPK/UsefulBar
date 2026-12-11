"""Wyszukiwanie i ładowanie wtyczek oraz kierowanie zapytań.

Wtyczki są ładowane z dwóch miejsc:
  1. wbudowane:  pakiet `usefulbar/plugins/`,
  2. użytkownika: folder `plugins/` w katalogu danych (patrz config.py).
Wystarczy wrzucić tam plik .py z klasą dziedziczącą po `Plugin`.
"""
from __future__ import annotations

import importlib
import importlib.util
import inspect
import pkgutil
import traceback
from pathlib import Path
from typing import List

from .context import AppContext
from .i18n import t
from .plugin_base import Plugin, PluginInfo, Query, Result


def _plugin_classes(module) -> List[type]:
    explicit = getattr(module, "PLUGINS", None)
    if explicit:
        return list(explicit)
    return [obj for _, obj in inspect.getmembers(module, inspect.isclass)
            if issubclass(obj, Plugin) and obj is not Plugin
            and obj.__module__ == module.__name__]


class PluginManager:
    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        self.infos: List[PluginInfo] = []
        self.load_errors: List[str] = []

    @property
    def plugins(self) -> List[Plugin]:
        return [i.plugin for i in self.infos]

    # --- ładowanie -----------------------------------------------------
    def load_all(self) -> None:
        from . import plugins as builtin_pkg

        for mod_info in pkgutil.iter_modules(builtin_pkg.__path__):
            name = f"{builtin_pkg.__name__}.{mod_info.name}"
            try:
                self._register_module(importlib.import_module(name), "wbudowana")
            except Exception:
                self.load_errors.append(f"{name}: {traceback.format_exc(limit=2)}")

        user_dir: Path = self.ctx.data_dir / "plugins"
        if user_dir.is_dir():
            for path in sorted(user_dir.glob("*.py")):
                if path.name.startswith("_"):
                    continue
                try:
                    spec = importlib.util.spec_from_file_location(
                        f"usefulbar_user_{path.stem}", path)
                    module = importlib.util.module_from_spec(spec)
                    assert spec and spec.loader
                    spec.loader.exec_module(module)
                    self._register_module(module, f"użytkownika ({path.name})")
                except Exception:
                    self.load_errors.append(f"{path.name}: {traceback.format_exc(limit=2)}")

    def _register_module(self, module, source: str) -> None:
        for cls in _plugin_classes(module):
            self.infos.append(PluginInfo(plugin=cls(self.ctx), source=source))

    def start(self) -> None:
        for plugin in self.plugins:
            try:
                plugin.on_start()
            except Exception:
                self.load_errors.append(f"{plugin.name}.on_start: {traceback.format_exc(limit=2)}")

    # --- wyszukiwanie ----------------------------------------------------
    def keyword_plugins(self, query: Query) -> List[Plugin]:
        return [p for p in self.plugins if p.matches_keyword(query.keyword)]

    def search(self, text: str, slow: bool) -> List[Result]:
        """Zwraca wyniki z wtyczek szybkich (`slow=False`) albo sieciowych (`slow=True`)."""
        query = Query.parse(text)
        if not query.raw:
            return []
        results: List[Result] = []
        by_keyword = self.keyword_plugins(query)
        for plugin in by_keyword:
            if plugin.slow == slow:
                results.extend(self._safe(plugin, plugin.handle, query))
        if not by_keyword:
            for plugin in self.plugins:
                if plugin.fallback and plugin.slow == slow:
                    results.extend(self._safe(plugin, plugin.handle_fallback, query))
        results.sort(key=lambda r: -r.score)
        return results

    def keyword_completions(self, text: str) -> List[Result]:
        """Podpowiedzi słów kluczowych podczas wpisywania pierwszego słowa."""
        text = text.strip().lower()
        if not text or " " in text:
            return []
        out: List[Result] = []
        for plugin in self.plugins:
            for kw in plugin.keywords:
                if kw.lower().startswith(text) and kw.lower() != text:
                    out.append(Result(
                        title=kw, subtitle=f"{plugin.name} – {plugin.description}",
                        icon=plugin.icon, complete_to=kw + " ", hide_after=False,
                        score=-1))
                    break
        return out

    @staticmethod
    def _safe(plugin: Plugin, fn, query: Query) -> List[Result]:
        try:
            return list(fn(query) or [])
        except Exception as exc:  # wtyczka nie może wywrócić aplikacji
            return [Result(title=t("plugin.error", name=plugin.name, error=exc),
                           subtitle=t("plugin.error_sub"), icon="⚠️", score=-5)]
