"""Generator bezpiecznych haseł: `haslo`, `haslo 24`, `haslo 4 slowa`.

Używa modułu `secrets` (kryptograficznie bezpieczne losowanie).
Hasła NIE są nigdzie zapisywane.
"""
from __future__ import annotations

import math
import secrets
import string
from typing import List

from ..plugin_base import Plugin, Query, Result

# Krótka lista słów do haseł-zdań (łatwych do zapamiętania).
WORDS = (
    "kot pies las rzeka góra słońce księżyc chmura deszcz wiatr drzewo kwiat morze "
    "plaża zamek smok rycerz robot rakieta gwiazda planeta kometa ogień lód kamień "
    "piasek wyspa most wieża okno drzwi lampa zegar mapa kompas klucz skarb piórko "
    "orzeł sowa lis wilk żubr jeż bóbr wydra foka delfin wieloryb pingwin żyrafa "
    "zebra tygrys lew słoń mrówka pszczoła motyl ślimak żaba kaczka gęś łabędź bocian "
    "jabłko gruszka śliwka wiśnia malina jagoda cytryna banan arbuz melon kiwi mango "
    "rower hulajnoga pociąg tramwaj autobus statek balon latawiec gitara bęben flet "
    "skrzypce pianino farba pędzel kredka zeszyt plecak globus atlas ekran chmurka"
).split()

SYMBOLS = "!@#$%^&*-_=+?"


def strength(bits: float) -> str:
    if bits < 40:
        return "słabe"
    if bits < 60:
        return "średnie"
    if bits < 80:
        return "silne"
    return "bardzo silne"


def random_password(length: int) -> str:
    alphabet = string.ascii_letters + string.digits + SYMBOLS
    while True:
        pwd = "".join(secrets.choice(alphabet) for _ in range(length))
        # pilnujemy, by były małe, wielkie litery, cyfry i symbole
        if (length < 8 or (any(c.islower() for c in pwd) and any(c.isupper() for c in pwd)
                           and any(c.isdigit() for c in pwd) and any(c in SYMBOLS for c in pwd))):
            return pwd


def passphrase(words: int) -> str:
    chosen = [secrets.choice(WORDS).capitalize() for _ in range(words)]
    return "-".join(chosen) + str(secrets.randbelow(100))


class PasswordPlugin(Plugin):
    name = "Generator haseł"
    description = "bezpieczne hasła i hasła-zdania"
    keywords = ["haslo", "hasło", "password", "pass"]
    examples = ["haslo", "haslo 24", "haslo 4 slowa"]
    icon = "🔑"

    def handle(self, query: Query) -> List[Result]:
        args = query.args.lower().split()
        n = next((int(a) for a in args if a.isdigit()), 0)
        results: List[Result] = []
        if any(a.startswith("s") for a in args if not a.isdigit()):  # "slowa"/"słowa"
            count = min(max(n or 4, 3), 10)
            for _ in range(3):
                pwd = passphrase(count)
                bits = count * math.log2(len(WORDS)) + math.log2(100)
                results.append(Result(title=pwd, subtitle=f"Hasło-zdanie, {strength(bits)} · Enter kopiuje",
                                      icon=self.icon, copy_text=pwd))
            return results
        length = min(max(n or 16, 6), 128)
        bits = length * math.log2(len(string.ascii_letters + string.digits + SYMBOLS))
        for _ in range(3):
            pwd = random_password(length)
            results.append(Result(title=pwd, subtitle=f"{length} znaków, {strength(bits)} · Enter kopiuje",
                                  icon=self.icon, copy_text=pwd))
        results.append(Result(title="Wskazówka: nie używaj tego samego hasła w wielu miejscach",
                              subtitle="Najlepiej przechowuj hasła w menedżerze haseł",
                              icon="💡", hide_after=False, score=-5))
        return results
