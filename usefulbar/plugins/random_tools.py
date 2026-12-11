"""Losowanie: `kostka`, `kostka 2d6`, `moneta`, `losuj 1 100`, `losuj Ala, Bartek, Celina`.

Przydatne na lekcji – np. losowanie kolejności prezentacji albo grup.
Imiona wpisane do losowania nie są nigdzie zapisywane.
"""
from __future__ import annotations

import random
import re
from typing import List

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result

_rng = random.SystemRandom()


class RandomPlugin(Plugin):
    name = Text("rnd.name")
    description = Text("rnd.desc")
    keywords = ["kostka", "moneta", "losuj", "grupy", "dice", "coin", "pick", "random", "groups"]
    examples = Text("rnd.examples")
    icon = "🎲"

    def handle(self, query: Query) -> List[Result]:
        args = query.args.strip()
        if query.keyword in ("moneta", "coin"):
            side = _rng.choice([t("rnd.heads"), t("rnd.tails")])
            return [self._res(side, t("rnd.coin_sub"), query)]

        if query.keyword in ("kostka", "dice"):
            m = re.fullmatch(r"(?:(\d+)\s*[dk])?\s*(\d*)", args.lower())
            count = int(m.group(1)) if m and m.group(1) else 1
            sides = int(m.group(2)) if m and m.group(2) else 6
            count, sides = min(max(count, 1), 20), min(max(sides, 2), 1000)
            rolls = [_rng.randint(1, sides) for _ in range(count)]
            title = " + ".join(map(str, rolls)) + (f" = {sum(rolls)}" if count > 1 else "")
            return [self._res(title, t("rnd.dice_sub", count=count, sides=sides), query)]

        if query.keyword in ("grupy", "groups"):
            m = re.fullmatch(r"(\d+)\s*[:;]?\s*(.+)", args)
            if not m:
                return self.usage()
            n = max(1, int(m.group(1)))
            people = [p.strip() for p in re.split(r"[,;\n]", m.group(2)) if p.strip()]
            if len(people) < n:
                return self.error(t("rnd.err.groups"))
            _rng.shuffle(people)
            groups = [people[i::n] for i in range(n)]
            lines = [t("rnd.group", n=i + 1, names=", ".join(g)) for i, g in enumerate(groups)]
            text = "\n".join(lines)
            results = [Result(title=line, icon="👥",
                              copy_text=text, subtitle=t("rnd.groups_sub"),
                              score=10 - i)
                       for i, line in enumerate(lines)]
            return results

        # losuj / pick / random
        if not args:
            return self.usage()
        m = re.fullmatch(r"(-?\d+)\s*(?:-|do|to|\s)\s*(-?\d+)", args)
        if m:
            lo, hi = sorted((int(m.group(1)), int(m.group(2))))
            return [self._res(str(_rng.randint(lo, hi)), t("rnd.number_sub", lo=lo, hi=hi), query)]
        items = [p.strip() for p in re.split(r"[,;]", args) if p.strip()]
        if len(items) >= 2:
            order = items[:]
            _rng.shuffle(order)
            return [
                self._res(_rng.choice(items), t("rnd.picked_sub", n=len(items)), query),
                Result(title=t("rnd.order", order=" → ".join(order)), icon="🔀",
                       copy_text="\n".join(order), subtitle=t("rnd.order_sub")),
            ]
        return self.error(t("rnd.err.usage"))

    def _res(self, title: str, subtitle: str, query: Query) -> Result:
        return Result(title=title, subtitle=subtitle, icon=self.icon, copy_text=title,
                      score=10)
