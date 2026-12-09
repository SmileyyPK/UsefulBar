"""Losowanie: `kostka`, `kostka 2d6`, `moneta`, `losuj 1 100`, `losuj Ala, Bartek, Celina`.

Przydatne na lekcji – np. losowanie kolejności prezentacji albo grup.
Imiona wpisane do losowania nie są nigdzie zapisywane.
"""
from __future__ import annotations

import random
import re
from typing import List

from ..plugin_base import Plugin, Query, Result

_rng = random.SystemRandom()


class RandomPlugin(Plugin):
    name = "Losowanie"
    description = "kostka, moneta, liczby, losowanie z listy, grupy"
    keywords = ["kostka", "moneta", "losuj", "grupy"]
    examples = ["kostka 2d6", "moneta", "losuj 1 100", "losuj Ala, Bartek, Celina",
                "grupy 3: Ala, Bartek, Celina, Darek, Ewa, Franek"]
    icon = "🎲"

    def handle(self, query: Query) -> List[Result]:
        args = query.args.strip()
        if query.keyword == "moneta":
            side = _rng.choice(["Orzeł 🦅", "Reszka 🪙"])
            return [self._res(side, "Rzut monetą · wpisz spację, by rzucić ponownie", query)]

        if query.keyword == "kostka":
            m = re.fullmatch(r"(?:(\d+)\s*[dk])?\s*(\d*)", args.lower())
            count = int(m.group(1)) if m and m.group(1) else 1
            sides = int(m.group(2)) if m and m.group(2) else 6
            count, sides = min(max(count, 1), 20), min(max(sides, 2), 1000)
            rolls = [_rng.randint(1, sides) for _ in range(count)]
            title = " + ".join(map(str, rolls)) + (f" = {sum(rolls)}" if count > 1 else "")
            return [self._res(title, f"{count}× kostka k{sides} · wpisz spację, by rzucić ponownie", query)]

        if query.keyword == "grupy":
            m = re.fullmatch(r"(\d+)\s*[:;]?\s*(.+)", args)
            if not m:
                return self.usage()
            n = max(1, int(m.group(1)))
            people = [p.strip() for p in re.split(r"[,;\n]", m.group(2)) if p.strip()]
            if len(people) < n:
                return self.error("Za mało osób na tyle grup")
            _rng.shuffle(people)
            groups = [people[i::n] for i in range(n)]
            text = "\n".join(f"Grupa {i + 1}: {', '.join(g)}" for i, g in enumerate(groups))
            results = [Result(title=f"Grupa {i + 1}: {', '.join(g)}", icon="👥",
                              copy_text=text, subtitle="Enter kopiuje wszystkie grupy",
                              score=10 - i)
                       for i, g in enumerate(groups)]
            return results

        # losuj
        if not args:
            return self.usage()
        m = re.fullmatch(r"(-?\d+)\s*(?:-|do|\s)\s*(-?\d+)", args)
        if m:
            lo, hi = sorted((int(m.group(1)), int(m.group(2))))
            return [self._res(str(_rng.randint(lo, hi)), f"Losowa liczba z zakresu {lo}–{hi}", query)]
        items = [p.strip() for p in re.split(r"[,;]", args) if p.strip()]
        if len(items) >= 2:
            order = items[:]
            _rng.shuffle(order)
            return [
                self._res(_rng.choice(items), f"Wylosowano 1 z {len(items)} · Enter kopiuje", query),
                Result(title="Kolejność: " + " → ".join(order), icon="🔀",
                       copy_text="\n".join(order), subtitle="Losowa kolejność · Enter kopiuje"),
            ]
        return self.error("Podaj zakres (1 100) albo listę po przecinkach")

    def _res(self, title: str, subtitle: str, query: Query) -> Result:
        return Result(title=title, subtitle=subtitle, icon=self.icon, copy_text=title,
                      score=10)
