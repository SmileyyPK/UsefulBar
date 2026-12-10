<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="Ikona UsefulBar">
</p>

<h1 align="center">UsefulBar</h1>

<p align="center">
  <b>Pasek szybkich akcji jak Spotlight albo Raycast, na Windows i macOS.</b><br>
  Jeden skrót, wpisujesz polecenie i Enter: kalkulator, kursy walut, pogoda, tłumacz, strefy czasowe, minutniki, notatki i 16 wtyczek, a własne dopiszesz w Pythonie.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/UsefulBar/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/UsefulBar?label=wydanie&color=ff2a3d" alt="Najnowsze wydanie"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 i 11">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Qt-PySide6-41CD52?logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/wtyczki-16-ff2a3d" alt="16 wtyczek">
  <a href="https://github.com/SmileyyPK/UsefulBar/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/UsefulBar/actions/workflows/tests.yml/badge.svg" alt="Testy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencja-MIT-blue" alt="Licencja MIT"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · wszystkie moje aplikacje w jednym miejscu · <a href="https://smileyypk.github.io/#demo">wypróbuj w przeglądarce</a>
</p>

---

## W skrócie

| Wpisujesz | Dostajesz |
|---|---|
| `calc 15% z 240` | **36** (działa też bez `calc`) |
| `kurs eur` | 1 EUR = 4,45 PLN (kurs średni NBP) |
| `pogoda Kraków` | pogoda teraz i prognoza na 3 dni |
| `tl hello` | **Cześć** (tłumaczenie, Enter kopiuje) |
| `15:00 nowy jork na pl` | 15:00 Nowy Jork = 21:00 Polska |
| `timer 10m herbata` | minutnik z powiadomieniem |
| `yt lofi` | wyszukiwanie na YouTube w przeglądarce |

Pasek wywołujesz **Alt+Spacja** na Windowsie albo **⌥ Option+Spacja** na Macu. Każde polecenie to osobna
**wtyczka**, więc możesz dopisywać nowe bez końca. O nowej wersji UsefulBar powie sam: powiadomieniem
i pozycją **Pobierz nową wersję** w menu zasobnika.

## Spis treści

- [Polecenia](#polecenia)
- [Pobierz](#-pobierz)
- [Pierwsze uruchomienie](#pierwsze-uruchomienie)
- [Obsługa klawiaturą](#obsługa-klawiaturą)
- [Ustawienia](#ustawienia)
- [Własne wtyczki](#własne-wtyczki)
- [Prywatność i bezpieczeństwo](#prywatność-i-bezpieczeństwo)
- [Rozwiązywanie problemów](#rozwiązywanie-problemów)
- [Budowanie ze źródeł](#budowanie-ze-źródeł)
- [Jak to działa (architektura)](#jak-to-działa-architektura)
- [Wydawanie nowej wersji](#wydawanie-nowej-wersji)
- [Odinstalowanie](#odinstalowanie)
- [Licencja](#licencja)

## Polecenia

| Wtyczka | Przykłady | Co robi |
|---|---|---|
| 🧮 Kalkulator | `calc 15% z 240`, `calc 240 + 23%`, `calc 30 z 120`, `2*(3+4)^2` | działania, procenty, VAT, `sqrt`, `silnia`, `sin`… Działa też **bez słowa kluczowego** |
| 💱 Kursy walut | `kurs eur`, `kurs 100 usd`, `kurs 50 eur na gbp` | kursy średnie NBP i przeliczanie walut |
| 🌤️ Pogoda | `pogoda`, `pogoda Gdańsk` | pogoda teraz i na 3 dni (Open-Meteo, bez klucza API) |
| 🌍 Tłumacz | `tl hello`, `tl dzień dobry`, `tl de: good morning` | tłumaczenie w pasku przez MyMemory (ta sama usługa co w aplikacji [Tłumacz](https://github.com/SmileyyPK/tlumacz)): obcy język → polski, polski → angielski, `xx:` wybiera język docelowy. Enter kopiuje wynik |
| 🕒 Strefy czasowe | `czas tokio`, `czas`, `15:00 nowy jork na pl`, `3pm londyn`, `czas 9:30 pl na tokio` | godzina w ~45 miastach i krajach, różnica względem Ciebie, przeliczanie godziny między strefami (działa też **bez słowa kluczowego**, offline) |
| ⏱️ Minutnik | `timer 10m`, `timer 1h 30m pranie`, `timer 15:45 wyjście`, `timer` | minutniki, przypomnienia o godzinie, lista i anulowanie |
| 🍅 Pomodoro | `pomodoro`, `pomodoro 50 10` | blok pracy, potem automatycznie przerwa |
| 🔎 Wyszukiwarki | `yt`, `g`, `wiki`, `mapa`, `gh`, `so`, `tlumacz`, `sjp`, `pypi` | otwiera wyszukiwanie w przeglądarce |
| 📏 Jednostki | `5 km na mile`, `100 f na c`, `2 szklanki na ml`, `1 gib na mb` | długość, masa, temperatura, objętość, dane, czas, prędkość, powierzchnia |
| 🚀 Aplikacje | `spotify`, `app chrome` | uruchamia zainstalowane programy (dopasowanie rozmyte, np. `vsc` → Visual Studio Code) |
| 📋 Historia schowka | `schowek`, `schowek szukaj link`, `schowek wyczyść` | ostatnie 25 skopiowanych tekstów, **trzymane tylko w pamięci** |
| 📝 Notatki | `notatka kupić mleko`, `notatki`, `notatki szukaj matma`, `notatki usuń 2` | szybkie notatki zapisywane lokalnie |
| 🔑 Hasła | `haslo`, `haslo 24`, `haslo 4 slowa` | bezpieczne hasła (moduł `secrets`), nie trafiają do historii |
| 📅 Daty | `data`, `data +100`, `ile do 24.12`, `ile do święta` | dzisiejsza data, numer tygodnia, odliczanie dni |
| 🎲 Losowanie | `kostka 2d6`, `moneta`, `losuj 1 100`, `losuj Ala, Bartek, Celina`, `grupy 3: Ala, Bartek, …` | kostki, moneta, liczby, losowanie osób, podział na grupy (przydatne na lekcji) |
| ⚙️ System | `ip`, `zablokuj`, `ustawienia`, `wtyczki`, `info`, `wyjdz` | narzędzia systemowe |
| ❓ Pomoc | `?`, `pomoc pogoda` | lista wszystkich wtyczek |

## 📥 Pobierz

Gotowe wersje, bez instalowania Pythona, są w [Releases](https://github.com/SmileyyPK/UsefulBar/releases/latest)
i na stronie [smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS – Apple Silicon (M1 i nowsze) | [UsefulBar-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-macOS-AppleSilicon.zip) |
| macOS – Intel | [UsefulBar-macOS-Intel.zip](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-macOS-Intel.zip) |
| Windows 10 i 11 | [UsefulBar-Windows.exe](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-Windows.exe) |

## Pierwsze uruchomienie

1. **Ostrzeżenie systemu.** Aplikacja nie jest podpisana płatnym certyfikatem, więc za pierwszym razem:
   na macOS **Ustawienia systemowe → Prywatność i ochrona → Otwórz mimo to**, na Windowsie
   **Więcej informacji → Uruchom mimo to**.
2. **Gdzie jest aplikacja.** Na Macu nie ma ikony w Docku, tylko **U** na pasku menu. Na Windowsie ikona jest
   w zasobniku obok zegara.
3. **Wciśnij skrót** (Alt+Spacja / ⌥+Spacja) i wpisz `?`, żeby zobaczyć wszystkie wtyczki.
4. **Start z systemem:** w menu ikony zaznacz **Uruchamiaj przy logowaniu**. Po zalogowaniu UsefulBar czeka
   schowany, gotowy na skrót.

> Na Macu skrót działa przez natywne API (Carbon `RegisterEventHotKey`), więc **nie trzeba** nadawać uprawnień
> „Monitorowanie wprowadzania” ani „Dostępność”.

## Obsługa klawiaturą

| Klawisz | Działanie |
|---|---|
| `Alt+Spacja` / `⌥+Spacja` | pokaż / schowaj pasek |
| `↑` `↓` | wybór wyniku (`↑` przy pustym polu przywołuje poprzednie polecenia) |
| `Enter` | uruchom albo skopiuj wynik |
| `Tab` | uzupełnij polecenie (np. `pog` + Tab → `pogoda `) |
| `Ctrl+1…9` / `⌘1…9` | szybki wybór wyniku |
| `Esc` | wyczyść pole, przy drugim wciśnięciu schowaj pasek |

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

| Klucz | Znaczenie |
|---|---|
| `hotkey` | skrót, np. `ctrl+space`, `ctrl+shift+k`, `cmd+shift+space` (macOS) |
| `default_city` | miasto dla samego `pogoda` |
| `base_currency` | waluta, na którą przelicza `kurs` |
| `max_results` | ile wyników pokazać |
| `theme` | tylko `dark` (czarno-czerwony motyw), stara wartość `light` jest ignorowana |
| `clipboard_history_size` | ile tekstów pamięta historia schowka |
| `search_engines` | własne wyszukiwarki: słowo → adres z `{q}` |

Po zmianie uruchom aplikację ponownie.

## Własne wtyczki

1. Wpisz w pasku `wtyczki`, a otworzy się folder na własne wtyczki.
2. Wrzuć tam plik `.py`, np. [`examples/hello_plugin.py`](examples/hello_plugin.py).
3. Uruchom UsefulBar ponownie.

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

| Element API | Do czego |
|---|---|
| `Result(title, subtitle, icon, action=..., copy_text=..., complete_to=..., score=...)` | wynik; `action` to funkcja po Enter, `copy_text` to tekst kopiowany do schowka |
| `self.ctx.open_url(url)`, `self.ctx.copy(text)` | otwarcie adresu, kopiowanie |
| `self.ctx.notify(tytuł, treść)`, `self.ctx.schedule(sekundy, funkcja)` | powiadomienie, opóźnione zadanie |
| `self.ctx.get_json(url, params)` | dane z internetu z pamięcią podręczną; ustaw wtedy `slow = True`, a wtyczka działa w tle |
| `fallback = True` + `handle_fallback(query)` | wtyczka reaguje też na zapytania bez słowa kluczowego |

## Prywatność i bezpieczeństwo

- 🌐 **Do internetu** trafiają tylko zapytania do **NBP** (kursy), **Open-Meteo** (pogoda: sama nazwa miasta)
  i **MyMemory** (tłumacz: tylko tekst wpisany po `tl`, do 500 znaków). Wyszukiwarki otwierają się w Twojej
  przeglądarce. Pozostałe 13 wtyczek działa offline.
- 🔔 **Sprawdzanie aktualizacji:** przy starcie i raz na dobę jedno zapytanie do `api.github.com` o najnowsze
  wydanie, bez żadnych Twoich danych. Ręcznie: menu zasobnika → **Sprawdź aktualizacje**. Automatyczne
  sprawdzanie wyłączysz zmienną środowiskową `SMILEYY_NO_UPDATE_CHECK=1`.
- 📋 **Historia schowka** jest tylko w pamięci RAM i znika po zamknięciu aplikacji, bo w schowku często bywają hasła.
- 🔑 **Hasła** są generowane lokalnie (`secrets`) i nie trafiają do historii poleceń.
- 📂 **Notatki** (`notes.json`) i historia poleceń (`history.json`) leżą tylko w folderze danych aplikacji.
- 🧮 **Kalkulator** liczy przez analizę składni (AST), a nie przez `eval`, więc wpisany tekst nie uruchomi żadnego kodu.
- 🎲 Imiona wpisane do losowania nie są zapisywane.

## Rozwiązywanie problemów

**macOS: ⌥+Spacja wpisuje spację zamiast otwierać pasek**
- ⌥+Spacja normalnie wpisuje twardą spację. Gdy UsefulBar nie działa, wpisze się spacja. Uruchom aplikację
  albo zmień `hotkey` w ustawieniach.

**Windows: Alt+Spacja otwiera menu okna**
- Skrót obsługuje biblioteka `keyboard`, która „połyka” Alt+Spacja. Gdy menu się pojawia, UsefulBar nie działa
  albo inny program zajął skrót.

**Nie startuje po zalogowaniu**
- Po przeniesieniu aplikacji (np. do **Aplikacji**) uruchom ją raz ręcznie, a sama poprawi zapisaną ścieżkę.
- macOS: sprawdź **Ustawienia systemowe → Ogólne → Rzeczy otwierane podczas logowania** („Pozwól w tle”).
- Windows: opcja działa tylko w wersji `.exe`. Sprawdź też **Menedżer zadań → Aplikacje autostartu**.

**Pogoda, kursy albo tłumacz się nie ładują**
- Te trzy wtyczki potrzebują internetu. Wyniki są pamiętane przez chwilę, więc po powrocie sieci spróbuj ponownie.
- Tłumacz: komunikat o limicie oznacza wyczerpanie darmowych ~5000 znaków dziennie w MyMemory. Następnego dnia działa znowu.

**`czas` nie zna mojego miasta**
- Wpisz stolicę lub kraj (`czas japonia`) albo pełną nazwę strefy IANA, np. `czas America/Phoenix`.

## Budowanie ze źródeł

**Wymagania:** Python 3.9+.

```bash
git clone https://github.com/SmileyyPK/UsefulBar.git
cd UsefulBar
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                    # --show od razu pokazuje pasek
```

Skróty: `scripts\run_windows.bat` i `scripts\build_windows.bat` (Windows), `./scripts/run_macos.sh`
i `./scripts/build_macos.sh` (macOS). Wynik budowania trafia do `dist/upload/`.

**Testy:**

```bash
pip install -r requirements-dev.txt
python -m pytest
python -m usefulbar --selftest   # szybki test wtyczek bez okna
```

Testy działają bez internetu i bez okna: sprawdzają kalkulator (procenty, dzielenie przez zero, bezpieczeństwo
bez `eval`), kursy walut i tłumacz (na podstawionym API), strefy czasowe, minutniki, jednostki, daty, hasła, notatki, dopasowanie
aplikacji, skróty, kierowanie zapytań do wtyczek i ładowanie własnych wtyczek.

## Jak to działa (architektura)

```
usefulbar/
├── app.py             // okno Qt, zasobnik, powiadomienia, historia (wspólne)
├── theme.py           // kolory i czcionki (czarno-czerwony motyw)
├── hotkey.py          // globalny skrót: keyboard (Windows) / Carbon (macOS) / pynput
├── platform_utils.py  // różnice Windows ↔ macOS (otwieranie, blokada, lista aplikacji)
├── plugin_base.py     // klasy Plugin, Result, Query
├── plugin_manager.py  // ładowanie wtyczek i kierowanie zapytań
├── context.py         // API dla wtyczek (schowek, internet, timery)
├── config.py          // ustawienia JSON
├── updates.py         // sprawdzanie aktualizacji (GitHub Releases)
├── autostart.py       // start przy logowaniu: LaunchAgent (macOS), klucz Run (Windows)
├── plugins/           // wbudowane wtyczki (każdy plik ładuje się automatycznie)
└── assets/fonts/      // Space Grotesk i JetBrains Mono (licencja OFL)
```

**Wtyczki.** `plugin_manager.py` ładuje każdy plik z `plugins/` i z folderu własnych wtyczek. Zapytanie trafia do
wtyczki po słowie kluczowym (`kurs`, `pogoda`…), a gdy żadna nie pasuje, do wtyczek z `fallback = True`
(np. kalkulator, jednostki, strefy czasowe przy `15:00 nowy jork na pl`).

**Aktualizacje.** `updates.py` w osobnym wątku pobiera `releases/latest` z API GitHuba i porównuje numer wersji
z tagiem, z którego zbudowano aplikację. Wynik wraca do wątku Qt sygnałem `update_checked`.

**Start przy logowaniu.** Na macOS `autostart.py` zapisuje agenta
`~/Library/LaunchAgents/pl.smileyy.usefulbar.plist`, na Windowsie ścieżkę do `.exe` w kluczu
`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`. Bez uprawnień administratora. Przy każdym starcie
UsefulBar sprawdza, czy zapisana ścieżka wciąż jest aktualna.

**Wolne wtyczki** (`slow = True`) działają w osobnym wątku, więc pasek nie zamarza, gdy czeka na NBP, pogodę albo tłumaczenie.
Zapytania są wysyłane dopiero po krótkiej przerwie w pisaniu i trzymane w pamięci podręcznej, więc tłumacz
nie zużywa dziennego limitu MyMemory przy każdym klawiszu.

**Strefy czasowe** korzystają z bazy IANA (`zoneinfo`); na Windowsie dostarcza ją pakiet `tzdata`,
dołączany do `.exe`.

## Wydawanie nowej wersji

Workflow [`release.yml`](.github/workflows/release.yml) buduje wersje na macOS (Apple Silicon i Intel)
i Windows i publikuje pliki w Releases:

```bash
git tag v1.1.1
git push --tags
```

## Odinstalowanie

1. W menu ikony odznacz **Uruchamiaj przy logowaniu**, potem wpisz w pasku `wyjdz` (albo **Zamknij UsefulBar** w menu).
2. Usuń `UsefulBar.app` z **Aplikacji** albo plik `UsefulBar-Windows.exe`.
3. Usuń dane: `~/Library/Application Support/UsefulBar` (macOS) albo `%APPDATA%\UsefulBar` (Windows).

## Licencja

[MIT](LICENSE): możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze.

Czcionki [Space Grotesk](https://github.com/floriankarsten/space-grotesk) i
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) są na licencji SIL Open Font License.

---

<p align="center">Zrobione przez <a href="https://smileyypk.github.io">Smileyy</a> · więcej aplikacji na <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
