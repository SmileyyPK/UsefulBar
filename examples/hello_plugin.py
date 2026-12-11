"""Example custom plugin.

Copy this file to the plugins folder (type "plugins" in UsefulBar),
restart the app and type: "roman 2026".
"""
from usefulbar.plugin_base import Plugin, Query, Result

ROMAN = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
         (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]


def to_roman(n: int) -> str:
    out = ""
    for value, letters in ROMAN:
        while n >= value:
            out += letters
            n -= value
    return out


class RomanPlugin(Plugin):
    name = "Roman numerals"
    description = "turns a number into Roman numerals"
    keywords = ["roman", "rzymskie"]
    examples = ["roman 2026"]
    icon = "🏛️"

    def handle(self, query: Query):
        if not query.args.isdigit() or not 0 < int(query.args) < 4000:
            return self.error("Enter a number from 1 to 3999")
        roman = to_roman(int(query.args))
        return [Result(title=roman, subtitle="Enter copies", icon=self.icon, copy_text=roman)]
