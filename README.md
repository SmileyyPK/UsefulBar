# ⚡ UsefulBar

Własny pasek szybkich akcji, podobny do Spotlight albo Raycast, dla **Windows** i **macOS**.
Wciskasz **Alt+Spacja** (na Macu **⌥ Option+Spacja**), wpisujesz polecenie i wciskasz Enter.

```
calc 15% z 240        → 36
kurs eur              → 1 EUR = 4,45 PLN (kurs średni NBP)
pogoda Kraków         → aktualna pogoda + prognoza na 3 dni
timer 10m herbata     → minutnik z powiadomieniem
yt lofi               → wyszukiwanie na YouTube
```

Każde polecenie to osobna **wtyczka**, więc możesz dopisywać nowe bez końca.

## Polecenia

| Wtyczka | Przykłady | Co robi |
|---|---|---|
| 🧮 Kalkulator | `calc 15% z 240`, `calc 240 + 23%`, `calc 30 z 120`, `2*(3+4)^2` | działania, procenty, VAT, `sqrt`, `silnia`, `sin`… Działa też **bez słowa kluczowego** |
| 💱 Kursy walut | `kurs eur`, `kurs 100 usd`, `kurs 50 eur na gbp` | kursy średnie NBP i przeliczanie walut |
| 🌤️ Pogoda | `pogoda`, `pogoda Gdańsk` | pogoda teraz i na 3 dni (Open-Meteo, bez klucza API) |
| ⏱️ Minutnik | `timer 10m`, `timer 1h 30m pranie`, `timer 15:45 wyjście`, `timer` | minutniki, przypomnienia o godzinie, lista i anulowanie |
| 🍅 Pomodoro | `pomodoro`, `pomodoro 50 10` | blok pracy, potem automatycznie przerwa |
| 🔎 Wyszukiwarki | `yt`, `g`, `wiki`, `mapa`, `gh`, `so`, `tlumacz`, `sjp`, `pypi` | otwiera wyszukiwanie w przeglądarce |

### Funkcje dodatkowe

| Wtyczka | Przykłady | Co robi |
|---|---|---|
| 📏 Jednostki | `5 km na mile`, `100 f na c`, `2 szklanki na ml`, `1 gib na mb` | długość, masa, temperatura, objętość, dane, czas, prędkość, powierzchnia |
| 🚀 Aplikacje | `spotify`, `app chrome` | uruchamia zainstalowane programy (dopasowanie rozmyte, np. `vsc` → Visual Studio Code) |
| 📋 Historia schowka | `schowek`, `schowek szukaj link`, `schowek wyczyść` | ostatnie 25 skopiowanych tekstów, **trzymane tylko w pamięci** |
| 📝 Notatki | `notatka kupić mleko`, `notatki`, `notatki szukaj matma`, `notatki usuń 2` | szybkie notatki zapisywane lokalnie |
| 🔑 Hasła | `haslo`, `haslo 24`, `haslo 4 slowa` | bezpieczne hasła (moduł `secrets`), nie trafiają do historii |
| 📅 Daty | `data`, `data +100`, `ile do 24.12`, `ile do święta` | dzisiejsza data, numer tygodnia, odliczanie dni |
| 🎲 Losowanie | `kostka 2d6`, `moneta`, `losuj 1 100`, `losuj Ala, Bartek, Celina`, `grupy 3: Ala, Bartek, …` | kostki, moneta, liczby, losowanie osób, podział na grupy (przydatne na lekcji) |
| ⚙️ System | `ip`, `zablokuj`, `ustawienia`, `wtyczki`, `info`, `wyjdz` | narzędzia systemowe |
| ❓ Pomoc | `?`, `pomoc pogoda` | lista wszystkich wtyczek |

### Obsługa klawiaturą

| Klawisz | Działanie |
|---|---|
| `↑` `↓` | wybór wyniku (`↑` przy pustym polu przywołuje poprzednie polecenia) |
| `Enter` | uruchom lub skopiuj wynik |
| `Tab` | uzupełnij polecenie (np. `pog` + Tab → `pogoda `) |
| `Ctrl+1…9` / `⌘1…9` | szybki wybór wyniku |
| `Esc` | wyczyść pole, przy drugim wciśnięciu schowaj pasek |

## 📥 Pobierz

Gotowe wersje (bez instalowania Pythona) są w [Releases](https://github.com/SmileyyPK/UsefulBar/releases/latest) i na stronie [smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS – Apple Silicon (M1 i nowsze) | [UsefulBar-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-macOS-AppleSilicon.zip) |
| macOS – Intel | [UsefulBar-macOS-Intel.zip](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-macOS-Intel.zip) |
| Windows 10/11 | [UsefulBar-Windows.exe](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-Windows.exe) |

Aplikacje nie są podpisane płatnym certyfikatem, więc przy pierwszym uruchomieniu system zapyta o zgodę:
na macOS wybierz **Ustawienia systemowe → Prywatność i ochrona → Otwórz mimo to**, a na Windows **Więcej informacji → Uruchom mimo to**.

## Instalacja i uruchomienie ze źródeł

Wymagany jest **Python 3.9+**.

### Windows

```bat
scripts\run_windows.bat
```

Gotowa aplikacja `.exe` bez Pythona:

```bat
scripts\build_windows.bat
:: wynik: dist\upload\UsefulBar-Windows.exe
```

Na Windows skrót obsługuje biblioteka `keyboard`, która „połyka” Alt+Spacja, więc nie otwiera się menu okna.
Żeby UsefulBar uruchamiał się razem z systemem, wciśnij `Win+R`, wpisz `shell:startup` i wrzuć tam skrót do `UsefulBar.exe`.

### macOS

```bash
./scripts/run_macos.sh
```

Gotowa aplikacja `.app`:

```bash
./scripts/build_macos.sh
# wynik: dist/upload/UsefulBar-macOS-AppleSilicon.zip (w środku UsefulBar.app)
```

Na macOS skrót jest rejestrowany przez natywne API (Carbon `RegisterEventHotKey`), więc **nie trzeba** nadawać uprawnień „Monitorowanie wprowadzania” ani „Dostępność”.
Aplikacja nie pokazuje się w Docku, tylko jako ikona **U** na pasku menu.
Żeby uruchamiała się razem z systemem: *Ustawienia systemowe → Ogólne → Rzeczy otwierane podczas logowania*.

> ⌥+Spacja w macOS normalnie wpisuje twardą spację. Jeśli wolisz inny skrót, zmień go w ustawieniach.

### Ręcznie (oba systemy)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS: source .venv/bin/activate
pip install -r requirements.txt
python run.py            # --show od razu pokazuje pasek
```

## Ustawienia

Wpisz `ustawienia` w pasku albo otwórz plik ręcznie:

- Windows: `%APPDATA%\UsefulBar\config.json`
- macOS: `~/Library/Application Support/UsefulBar/config.json`

```json
{
  "hotkey": "alt+space",
  "default_city": "Kraków",
  "base_currency": "PLN",
  "max_results": 8,
  "theme": "dark",
  "clipboard_history_size": 25,
  "search_engines": {
    "allegro": "https://allegro.pl/listing?string={q}",
    "librus": "https://www.google.com/search?q=site:librus.pl+{q}"
  }
}
```

`hotkey` może być np. `ctrl+space`, `ctrl+shift+k`, `cmd+shift+space` (macOS). `theme`: jest tylko
ciemny, czarno-czerwony motyw (`dark`); stara wartość `light` jest ignorowana.
Po zmianie uruchom aplikację ponownie.

## Własne wtyczki

1. Wpisz w pasku `wtyczki`, a otworzy się folder na własne wtyczki.
2. Wrzuć tam plik `.py`, np. [`examples/hello_plugin.py`](examples/hello_plugin.py).
3. Uruchom UsefulBar ponownie.

Minimalna wtyczka:

```python
from usefulbar.plugin_base import Plugin, Query, Result

class HelloPlugin(Plugin):
    name = "Powitanie"
    description = "mówi cześć"
    keywords = ["hej"]
    examples = ["hej Ola"]
    icon = "👋"

    def handle(self, query: Query):
        text = f"Cześć, {query.args or 'nieznajomy'}!"
        return [Result(title=text, subtitle="Enter kopiuje", copy_text=text)]
```

Przydatne elementy API:

- `Result(title, subtitle, icon, action=..., copy_text=..., complete_to=..., score=...)`. `action` to funkcja wywoływana po Enter, `copy_text` to tekst kopiowany do schowka.
- `self.ctx.open_url(url)`, `self.ctx.copy(text)`, `self.ctx.notify(tytuł, treść)`, `self.ctx.schedule(sekundy, funkcja)`
- `self.ctx.get_json(url, params)` pobiera dane z internetu z pamięcią podręczną. Ustaw wtedy `slow = True`, a wtyczka będzie działać w tle i nie zablokuje okna.
- `fallback = True` + `handle_fallback(query)`: wtyczka reaguje też na zapytania bez słowa kluczowego.

## Prywatność i bezpieczeństwo

- Do internetu trafiają tylko zapytania do **NBP** (kursy) i **Open-Meteo** (pogoda: sama nazwa miasta). Wyszukiwarki otwierają się w Twojej przeglądarce.
- **Historia schowka** jest tylko w pamięci RAM i znika po zamknięciu aplikacji, bo w schowku często bywają hasła i dane osobowe.
- **Hasła** są generowane lokalnie i nie trafiają do historii poleceń.
- Notatki (`notes.json`) i historia poleceń (`history.json`) leżą tylko na Twoim dysku, w folderze danych aplikacji.
- Kalkulator liczy przez analizę składni (AST), a nie przez `eval`, więc wpisany tekst nie może uruchomić żadnego kodu.
- Imiona wpisane do losowania nie są zapisywane.

## Struktura projektu

```
usefulbar/
  app.py             okno Qt, zasobnik, powiadomienia, historia (wspólne)
  theme.py           kolory i czcionki (czarno-czerwony motyw)
  assets/fonts/      Space Grotesk i JetBrains Mono (licencja OFL)
  hotkey.py          globalny skrót: keyboard (Windows) / Carbon (macOS) / pynput
  platform_utils.py  różnice Windows ↔ macOS (otwieranie, blokada, lista aplikacji)
  plugin_base.py     klasy Plugin, Result, Query
  plugin_manager.py  ładowanie wtyczek i kierowanie zapytań
  context.py         API dla wtyczek (schowek, internet, timery)
  config.py          ustawienia JSON
  plugins/           wbudowane wtyczki (każdy plik ładuje się automatycznie)
tests/               testy (pytest), bez internetu i bez GUI
scripts/             uruchamianie i budowanie dla Windows / macOS
packaging/           budowanie wersji do pobrania (PyInstaller, ikona)
.github/workflows/   automatyczne buildy macOS + Windows i publikacja w Releases
```

Testy:

```bash
pip install -r requirements-dev.txt
python -m pytest
python -m usefulbar --selftest   # szybki test wtyczek bez okna
```

Nowa wersja do pobrania: `git tag v1.0.1 && git push --tags`, a GitHub Actions zbuduje
aplikację na macOS (Apple Silicon i Intel) i Windows i doda pliki do Releases.

## Pomysły na kolejne wtyczki

- `tlumacz` z wynikiem w pasku (np. przez API DeepL)
- `plan`: plan lekcji na dziś z pliku CSV
- `todo` z terminami i przypomnieniami
- `emoji serce`: wyszukiwarka emoji
- `kolor #4c6ef5`: podgląd i konwersja HEX ↔ RGB
- `qr tekst`: generowanie kodu QR

## Licencja

MIT – możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze. Pełna treść jest w pliku [LICENSE](LICENSE).
