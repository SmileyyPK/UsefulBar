"""Kursy walut z API Narodowego Banku Polskiego (bez klucza, darmowe).

  kurs eur            -> 1 EUR = 4,27 PLN
  kurs eur usd        -> 1 EUR = 1,08 USD
  kurs 100 usd        -> 100 USD = 398,50 PLN
  kurs 50 eur na gbp  -> przeliczenie przez PLN
"""
from __future__ import annotations

import re
from datetime import date
from typing import List, Tuple

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result

NBP_URL = "https://api.nbp.pl/api/exchangerates/rates/a/{code}/"

ALIASES = {
    "euro": "EUR", "dolar": "USD", "dolara": "USD", "dolary": "USD", "dolarów": "USD",
    "funt": "GBP", "funty": "GBP", "frank": "CHF", "franki": "CHF", "jen": "JPY",
    "korona": "CZK", "korony": "CZK", "zł": "PLN", "zl": "PLN", "złoty": "PLN",
    "złotych": "PLN", "hrywna": "UAH",
}

_PATTERN = re.compile(
    r"^\s*(?P<amount>[\d.,]+)?\s*(?P<src>[a-ząćęłńóśźż]{2,8})"
    r"(?:\s+(?:na|w|do|to|in|->)?\s*(?P<dst>[a-ząćęłńóśźż]{2,8}))?\s*$",
    re.IGNORECASE)


def parse(args: str, base: str = "PLN") -> Tuple[float, str, str]:
    m = _PATTERN.match(args)
    if not m:
        raise ValueError(t("fx.usage"))
    amount = float((m.group("amount") or "1").replace(",", "."))
    src = ALIASES.get(m.group("src").lower(), m.group("src").upper())
    dst_raw = m.group("dst")
    if dst_raw and dst_raw.lower() in ("na", "w", "do", "to", "in"):
        dst_raw = None  # użytkownik jeszcze pisze, np. "kurs eur na"
    dst =ALIASES.get(dst_raw.lower(), dst_raw.upper()) if dst_raw else base
    if src == dst == base:
        dst = "EUR"
    return amount, src, dst


def fmt(value: float) -> str:
    return f"{value:,.4f}".rstrip("0").rstrip(".").replace(",", " ").replace(".", ",") \
        if value < 1 else f"{value:,.2f}".replace(",", " ").replace(".", ",")


class CurrencyPlugin(Plugin):
    name = Text("fx.name")
    description = Text("fx.desc")
    keywords = ["kurs", "waluta", "fx", "currency"]
    examples = Text("fx.examples")
    icon = "💱"
    slow = True

    def rate_to_pln(self, code: str) -> Tuple[float, str]:
        if code == "PLN":
            return 1.0, date.today().isoformat()
        data = self.ctx.get_json(NBP_URL.format(code=code.lower()), {"format": "json"},
                                 cache_seconds=1800)
        rate = data["rates"][0]
        return float(rate["mid"]), rate["effectiveDate"]

    def handle(self, query: Query) -> List[Result]:
        if not query.args:
            query = Query.parse("kurs eur")
        try:
            amount, src, dst = parse(query.args, self.ctx.config.get("base_currency", "PLN"))
        except ValueError as exc:
            return self.error(str(exc))
        try:
            src_rate, day = self.rate_to_pln(src)
            dst_rate, _ = self.rate_to_pln(dst)
        except Exception as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if status == 404:
                return self.error(t("fx.unknown", code=src if src != "PLN" else dst))
            return self.error(t("fx.offline"))
        value = amount * src_rate / dst_rate
        amount_txt = str(int(amount)) if float(amount).is_integer() else fmt(amount)
        title = f"{amount_txt} {src} = {fmt(value)} {dst}"
        results = [Result(title=title, subtitle=t("fx.sub", day=day),
                          icon=self.icon, copy_text=f"{value:.2f}", score=10)]
        if amount == 1 and dst != "PLN" and src != "PLN":
            results.append(Result(title=f"1 {src} = {fmt(src_rate)} PLN", icon=self.icon,
                                  copy_text=f"{src_rate:.4f}", subtitle=t("fx.in_pln")))
        results.append(Result(
            title=t("fx.chart"), subtitle=t("fx.chart_sub"), icon="📈",
            action=lambda: self.ctx.open_url(
                f"https://www.google.com/finance/quote/{src}-{dst}"), score=-1))
        return results
