"""Kalkulator: `calc 15% z 240`, `calc (2+3)^2`, albo po prostu `2*21`.

Wyrażenia są liczone bezpiecznie – przez analizę drzewa składni (AST),
a NIE przez `eval`, więc nie da się w ten sposób uruchomić żadnego kodu.
"""
from __future__ import annotations

import ast
import math
import operator
import re
from typing import List, Union

from ..i18n import Text, t
from ..plugin_base import Plugin, Query, Result

Number = Union[int, float]

_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_FUNCS = {
    "sqrt": math.sqrt, "pierw": math.sqrt, "abs": abs, "round": round,
    "sin": lambda x: math.sin(math.radians(x)), "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "log": math.log10, "ln": math.log, "silnia": math.factorial, "fact": math.factorial,
    "floor": math.floor, "ceil": math.ceil, "min": min, "max": max,
}
_CONSTS = {"pi": math.pi, "e": math.e}

# "15% z 240", "15 % of 240", "15 procent z 240"
_PERCENT_OF = re.compile(
    r"^\s*(-?[\d.]+)\s*(?:%|procent\w*)\s*(?:z|of|ze)\s+(.+)$", re.IGNORECASE)
# "240 + 15%", "240 - 15 %"
_PLUS_PERCENT = re.compile(r"^\s*(.+?)\s*([+-])\s*([\d.]+)\s*%\s*$")
# "ile procent 30 z 120" / "30 z 120 w %" / "what percent 30 of 120"
_WHAT_PERCENT = re.compile(
    r"^\s*(?:ile\s+procent\s+|what\s+percent\s+(?:is\s+)?)?([\d.]+)\s+(?:z|of)\s+([\d.]+)"
    r"(?:\s+(?:w|in)\s*%)?\s*$", re.IGNORECASE)


class CalcError(ValueError):
    pass


def _eval_node(node: ast.AST) -> Number:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise CalcError(t("calc.err.power"))
        return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    if isinstance(node, ast.Name) and node.id.lower() in _CONSTS:
        return _CONSTS[node.id.lower()]
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id.lower() in _FUNCS and not node.keywords):
        args = [_eval_node(a) for a in node.args]
        if node.func.id.lower() in ("silnia", "fact") and args and args[0] > 500:
            raise CalcError(t("calc.err.factorial"))
        return _FUNCS[node.func.id.lower()](*args)
    raise CalcError(t("calc.err.unsupported"))


def normalize(expr: str) -> str:
    expr = expr.strip().lower()
    expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**").replace(":", "/")
    expr = re.sub(r"(\d),(\d)", r"\1.\2", expr)  # 2,5 -> 2.5
    expr = expr.replace(" mod ", " % ")
    # Samo "X%" (bez liczby po nim) oznacza procent, a "a % b" – resztę z dzielenia.
    expr = re.sub(r"(\d+(?:\.\d+)?)\s*%(?!\s*[\d(])", r"(\1/100)", expr)
    return expr


def evaluate(expr: str) -> Number:
    expr = expr.strip()
    m = _PERCENT_OF.match(expr)
    if m:
        return float(m.group(1)) / 100 * evaluate(m.group(2))
    m = _PLUS_PERCENT.match(expr)
    if m:
        base = evaluate(m.group(1))
        pct = float(m.group(3)) / 100
        return base * (1 + pct) if m.group(2) == "+" else base * (1 - pct)
    try:
        tree = ast.parse(normalize(expr), mode="eval")
    except SyntaxError as exc:
        raise CalcError(t("calc.err.invalid")) from exc
    try:
        return _eval_node(tree)
    except ZeroDivisionError as exc:
        raise CalcError(t("calc.err.zero")) from exc
    except (OverflowError, ValueError, TypeError) as exc:
        raise CalcError(str(exc)) from exc


def format_number(value: Number) -> str:
    if isinstance(value, float):
        if value.is_integer() and abs(value) < 1e15:
            return str(int(value))
        return f"{value:.10g}"
    return str(value)


def looks_like_math(text: str) -> bool:
    """Czy zapytanie bez słowa kluczowego wygląda na działanie matematyczne."""
    if not re.search(r"\d", text):
        return False
    if _PERCENT_OF.match(text):
        return True
    return bool(re.fullmatch(r"[\d\s.,+\-*/^%()×÷:a-z]*", text.lower())) and \
        bool(re.search(r"[+\-*/^%×÷:(]|sqrt|pierw|silnia", text))


class CalcPlugin(Plugin):
    name = Text("calc.name")
    description = Text("calc.desc")
    keywords = ["calc", "=", "oblicz", "licz"]
    examples = Text("calc.examples")
    icon = "🧮"
    fallback = True

    def _results(self, expr: str, score: float) -> List[Result]:
        m = _WHAT_PERCENT.match(expr)
        if m and float(m.group(2)) != 0:
            pct = float(m.group(1)) / float(m.group(2)) * 100
            text = format_number(round(pct, 4)) + "%"
            return [Result(title=text, subtitle=t("calc.percent_sub", part=m.group(1), pct=text, whole=m.group(2)),
                           icon=self.icon, copy_text=text, score=score)]
        value = evaluate(expr)
        text = format_number(value)
        return [Result(title=text, subtitle=t("calc.result_sub", expr=expr),
                       icon=self.icon, copy_text=text, score=score)]

    def handle(self, query: Query) -> List[Result]:
        if not query.args:
            return self.usage()
        try:
            return self._results(query.args, score=10)
        except CalcError as exc:
            return self.error(str(exc))

    def handle_fallback(self, query: Query) -> List[Result]:
        if not looks_like_math(query.raw):
            return []
        try:
            return self._results(query.raw, score=20)
        except CalcError:
            return []
