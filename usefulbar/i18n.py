"""Interface texts: English (default) and Polish.

Every text visible in the app lives here. Code asks for a text by key:

    t("tray.show")                  -> "Show bar" / "Pokaż pasek"
    t("fx.sub", day="2026-12-09")   -> placeholders are filled with str.format
    plural("results", 3)            -> "3 results" / "3 wyniki"

Plugin classes use `Text("apps.name")` as a class attribute: it is read anew on
every access, so switching the language changes plugin names right away.
English is the default; the choice is stored as "language" in config.json.
"""
from __future__ import annotations

from typing import Any, Dict

DEFAULT_LANGUAGE = "en"
LANGUAGE_NAMES = {"en": "English", "pl": "Polski"}

_current = DEFAULT_LANGUAGE


def set_language(code: Any) -> str:
    """Sets the interface language. Unknown codes fall back to English."""
    global _current
    _current = code if code in STRINGS else DEFAULT_LANGUAGE
    return _current


def get_language() -> str:
    return _current


def has(key: str) -> bool:
    return key in STRINGS[DEFAULT_LANGUAGE]


def t(key: str, /, **kwargs: Any) -> Any:
    """Text for `key` in the current language (lists are returned as they are)."""
    value = STRINGS[_current].get(key, STRINGS[DEFAULT_LANGUAGE].get(key, key))
    if isinstance(value, str) and kwargs:
        return value.format(**kwargs)
    return value


def plural(key: str, n: int) -> str:
    """Count with the right word form: keys `<key>.one`, `<key>.few`, `<key>.many`.

    Polish: 1 wynik, 2–4 wyniki (but 12–14 wyników), 5+ wyników. English: one / many.
    """
    if n == 1:
        form = "one"
    elif _current == "pl" and 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        form = "few"
    else:
        form = "many"
    return t(f"{key}.{form}", n=n)


class Text:
    """Class attribute translated on every read, e.g. `name = Text("apps.name")`."""

    def __init__(self, key: str) -> None:
        self.key = key

    def __get__(self, obj: Any, owner: Any = None) -> Any:
        return t(self.key)


EN: Dict[str, Any] = {
    # --- general -------------------------------------------------------------
    "config.load_error": "Could not load settings: {error}",
    "error.title": "Error",
    "notify.copied": "Copied",
    "num.decimal": ".",
    "key.space": "Space",
    "results.one": "1 result",
    "results.few": "{n} results",
    "results.many": "{n} results",

    # --- bar window ----------------------------------------------------------
    "bar.placeholder": "Type a command…  (? = list of commands)",
    "bar.loading": "Loading…",
    "hint.run": "↵ run",
    "hint.copy": "↵ copy",
    "hint.insert": "↵ insert",
    "home.recent": "Recently used · Enter inserts",
    "home.tip": "{desc} · Tab inserts",
    "home.tips": [["?", "Help – all commands"], ["calc 15% of 240", "Calculator"],
                  ["fx eur", "Euro rate (NBP)"], ["weather", "Weather"],
                  ["timer 10m", "Timer"], ["yt lofi", "Search YouTube"]],
    "home.footer": "{hotkey} · [↑][↓] select · [↵] run · [Tab] complete · [Esc] close",
    "status.footer": "{results} · [↵] run · [Tab] complete",
    "hotkey.inactive": "Hotkey inactive – click the tray icon",

    # --- tray menu -----------------------------------------------------------
    "tray.show": "Show bar",
    "tray.help": "Help (list of commands)",
    "tray.settings": "Settings…",
    "tray.plugins": "Plugins folder…",
    "tray.login": "Launch at login",
    "tray.language": "Language",
    "tray.quit": "Quit UsefulBar",
    "tray.update_download": "Download new version {version}…",
    "tray.update_check": "Check for updates (v{version})…",
    "tray.update_checking": "Checking for updates…",
    "login.error": "Could not change launch at login: {error}",
    "update.available_title": "New version of UsefulBar: {version}",
    "update.available_text": "Click to download (or choose “Download new version” in the menu).",
    "update.latest": "You have the latest version ({version}).",
    "update.err.no_release": "There are no releases on GitHub yet.",
    "update.err.rate_limit": "GitHub is limiting requests for now. Try again later.",
    "update.err.http": "GitHub responded with error {code}.",
    "update.err.offline": "No connection to GitHub. Check your internet connection.",
    "update.err.no_version": "GitHub returned a release without a version number.",
    "update.err.failed": "Could not check for updates ({error}).",

    # --- console -------------------------------------------------------------
    "console.already_running": "UsefulBar is already running – showing the bar.",
    "console.fonts_failed": "Could not load fonts – using system fonts.",
    "console.running": "UsefulBar {version} is running. Hotkey: {hotkey} (backend: {backend})",
    "console.no_backend": "none",
    "console.hotkey_failed": "Could not register the hotkey:",
    "console.plugin_error": "Plugin error:",
    "hotkey.err.empty": "Empty hotkey",
    "hotkey.err.modifier": "Unknown modifier: {key}",
    "hotkey.err.mac_key": "Unsupported key on macOS: {key}",
    "hotkey.err.callback": "Hotkey handler error:",
    "hotkey.err.install": "InstallEventHandler returned error {err}",
    "hotkey.err.taken": "Hotkey {hotkey} is taken by another app (error {err})",

    # --- plugin system -------------------------------------------------------
    "plugin.default_name": "Plugin",
    "plugin.example": "Example – {name}",
    "plugin.error": "Plugin error {name}: {error}",
    "plugin.error_sub": "Details in the console",

    # --- apps ----------------------------------------------------------------
    "apps.name": "Apps",
    "apps.desc": "launches installed programs",
    "apps.examples": ["app notes", "app spotify", "chrome"],
    "apps.launch_sub": "Launch app · {path}",
    "apps.count": "I know {count} apps – type a name",
    "apps.not_found": "No such app found",

    # --- calculator ----------------------------------------------------------
    "calc.name": "Calculator",
    "calc.desc": "arithmetic, percentages, functions",
    "calc.examples": ["calc 15% of 240", "calc 240 + 23%", "calc 30 of 120",
                      "calc sqrt(2)^2 + fact(5)"],
    "calc.err.power": "Exponent too large",
    "calc.err.factorial": "Factorial too large",
    "calc.err.unsupported": "Unsupported expression",
    "calc.err.invalid": "Invalid expression",
    "calc.err.zero": "Don't divide by zero 🙂",
    "calc.percent_sub": "{part} is {pct} of {whole} · Enter copies",
    "calc.result_sub": "{expr} · Enter copies the result",

    # --- clipboard -----------------------------------------------------------
    "clip.name": "Clipboard history",
    "clip.desc": "recently copied texts (memory only)",
    "clip.examples": ["clip", "clip search link", "clip clear"],
    "clip.title": "Clipboard",
    "clip.cleared": "Clipboard history cleared",
    "clip.clear": "Clear clipboard history",
    "clip.empty": "Clipboard history is empty",
    "clip.empty_sub": "Copy something (Ctrl/Cmd+C) and it will show up here",
    "clip.item_sub": "{count} characters · Enter copies again",

    # --- currency ------------------------------------------------------------
    "fx.name": "Exchange rates",
    "fx.desc": "current NBP average rates",
    "fx.examples": ["fx eur", "fx 100 usd", "fx 50 eur to gbp"],
    "fx.usage": "Try e.g.: fx eur, fx 100 usd to eur",
    "fx.unknown": "NBP doesn't know the currency {code}",
    "fx.offline": "No connection to NBP – check your internet",
    "fx.sub": "NBP average rate from {day} · Enter copies",
    "fx.in_pln": "Rate in zloty",
    "fx.chart": "Show rate chart",
    "fx.chart_sub": "Opens a page with the rate history",

    # --- dates ---------------------------------------------------------------
    "dates.name": "Dates",
    "dates.desc": "today's date, day countdown",
    "dates.examples": ["days until 24.12", "days until christmas", "date", "date +100"],
    "dates.weekdays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday",
                       "Sunday"],
    "dates.months": ["January", "February", "March", "April", "May", "June", "July",
                     "August", "September", "October", "November", "December"],
    "dates.full": "{weekday}, {day} {month} {year}",
    "dates.short": "{day} {month} {year} ({weekday})",
    "dates.day_one": "day",
    "dates.day_many": "days",
    "dates.err.no_such": "That date doesn't exist",
    "dates.err.give": "Enter a date, e.g. 24.12 or 2027-06-25",
    "dates.left": "{n} {days} left until {date}",
    "dates.ago": "{n} {days} since {date}",
    "dates.today": "That's today! 🎉",
    "dates.weeks_sub": "That's {weeks} wk and {days} d · Enter copies the number of days",
    "dates.in": "In {n} days",
    "dates.before": "{n} days ago",
    "dates.copy_sub": "Enter copies the date (YYYY-MM-DD)",
    "dates.week": "Week {week} · day {day} of the year",
    "dates.year_left": "Until the end of the year: {n} days",

    # --- notes ---------------------------------------------------------------
    "notes.name": "Notes",
    "notes.desc": "quick notes saved locally",
    "notes.examples": ["note math homework for Friday", "notes", "notes find math"],
    "notes.saved": "Note saved",
    "notes.deleted": "Note deleted",
    "notes.save": "Save note: {text}",
    "notes.save_sub": "Enter to save",
    "notes.delete": "Delete note {n}: {text}",
    "notes.delete_sub": "Enter to delete",
    "notes.err.number": "Enter a note number, e.g. “notes delete 2”",
    "notes.empty": "You have no notes yet",
    "notes.empty_sub": "Type “note text” to add your first one",
    "notes.new": "note ",
    "notes.item_sub": "{created} · Enter copies · “notes delete {n}” deletes",
    "notes.open_file": "Open the notes file",

    # --- passwords -----------------------------------------------------------
    "pw.name": "Password generator",
    "pw.desc": "secure passwords and passphrases",
    "pw.examples": ["password", "password 24", "password 4 words"],
    "pw.weak": "weak",
    "pw.medium": "medium",
    "pw.strong": "strong",
    "pw.very_strong": "very strong",
    "pw.phrase_sub": "Passphrase, {strength} · Enter copies",
    "pw.sub": "{length} characters, {strength} · Enter copies",
    "pw.tip": "Tip: don't reuse the same password in many places",
    "pw.tip_sub": "Best keep your passwords in a password manager",

    # --- random --------------------------------------------------------------
    "rnd.name": "Random",
    "rnd.desc": "dice, coin, numbers, picking from a list, groups",
    "rnd.examples": ["dice 2d6", "coin", "pick 1 100", "pick Alice, Bob, Carol",
                     "groups 3: Alice, Bob, Carol, Dave, Eve, Frank"],
    "rnd.heads": "Heads 🦅",
    "rnd.tails": "Tails 🪙",
    "rnd.coin_sub": "Coin toss · type a space to toss again",
    "rnd.dice_sub": "{count}× d{sides} · type a space to roll again",
    "rnd.err.groups": "Not enough people for that many groups",
    "rnd.group": "Group {n}: {names}",
    "rnd.groups_sub": "Enter copies all groups",
    "rnd.number_sub": "Random number from {lo}–{hi}",
    "rnd.picked_sub": "Picked 1 of {n} · Enter copies",
    "rnd.order": "Order: {order}",
    "rnd.order_sub": "Random order · Enter copies",
    "rnd.err.usage": "Enter a range (1 100) or a comma-separated list",

    # --- help and system -----------------------------------------------------
    "help.name": "Help",
    "help.desc": "list of all commands",
    "help.examples": ["?", "help weather"],
    "help.sub": "Commands: {keywords} · e.g. “{example}” · Tab inserts the example",
    "help.load_error": "Plugin failed to load",
    "sys.name": "System",
    "sys.desc": "IP, screen lock, settings, quit",
    "sys.examples": ["ip", "lock", "settings", "plugins", "info"],
    "sys.ip_sub": "Local IP address ({host}) · Enter copies",
    "sys.lock": "Lock screen",
    "sys.settings": "Open settings (config.json)",
    "sys.settings_sub": "Restart UsefulBar after changes",
    "sys.data_dir": "Open data folder",
    "sys.plugins": "Open custom plugins folder",
    "sys.plugins_sub": "Drop a .py file with a Plugin class here · {folder}",
    "sys.quit": "Quit UsefulBar",
    "sys.info_sub": "Loaded plugins: {n} · hotkey: {hotkey}",

    # --- timer ---------------------------------------------------------------
    "timer.name": "Timer",
    "timer.desc": "timers, reminders, pomodoro",
    "timer.examples": ["timer 10m", "timer 1h 30m laundry", "timer 15:45 leave", "pomodoro"],
    "timer.done_title": "⏰ Time's up!",
    "timer.done": "Timer finished",
    "timer.set_title": "Timer set",
    "timer.set": "{label} – in {time}",
    "timer.default_label": "Timer",
    "timer.cancelled": "Timer cancelled",
    "timer.pomo_back": "🍅 Break's over – back to work!",
    "timer.pomo_break": "🍅 Pomodoro: time for a {n}-minute break!",
    "timer.none": "No active timers",
    "timer.none_sub": "Type e.g. “timer 10m tea”",
    "timer.left": "{label} – {time} left",
    "timer.cancel_sub": "Enter = cancel this timer",
    "timer.pomo": "Start Pomodoro: {work} min work + {brk} min break",
    "timer.pomo_sub": "The Pomodoro technique helps you focus – Enter to start",
    "timer.cancel_all": "Cancel all timers ({n})",
    "timer.err.parse": "I don't understand the time – try “timer 10m” or “timer 15:30”",
    "timer.err.max": "7 days at most",
    "timer.title": "Timer: {time}",
    "timer.sub": "Rings at {time} · Enter to start",

    # --- translate -----------------------------------------------------------
    "tl.name": "Translate",
    "tl.desc": "text translation (MyMemory), foreign → PL, PL → EN",
    "tl.examples": ["tl hello", "tl dzień dobry", "tl de: good morning"],
    "tl.err.odd": "The translation service returned an odd response",
    "tl.err.offline": "No connection to the translation service – check your internet",
    "tl.err.quota": "Daily free translation limit used up – try tomorrow",
    "tl.err.refused": "The translation service refused",
    "tl.err.empty": "The translation service returned no result",
    "tl.sub": "{src} → {dst} · Enter copies the translation",
    "tl.google": "Open in Google Translate",
    "tl.google_sub": "More variants and pronunciation",
    "lang.pl": "Polish", "lang.en": "English", "lang.de": "German", "lang.es": "Spanish",
    "lang.fr": "French", "lang.it": "Italian", "lang.uk": "Ukrainian", "lang.cs": "Czech",
    "lang.pt": "Portuguese", "lang.nl": "Dutch", "lang.sv": "Swedish", "lang.ru": "Russian",
    "lang.ja": "Japanese", "lang.zh": "Chinese", "lang.ko": "Korean", "lang.tr": "Turkish",

    # --- units ---------------------------------------------------------------
    "units.name": "Units",
    "units.desc": "length, mass, temperature, data, time…",
    "units.examples": ["convert 5 km to mi", "convert 100 f to c", "convert 2 cups to ml"],
    "units.err.mismatch": "Can't convert: {src} → {dst}",
    "units.err.unknown": "I don't know these units – try e.g. “5 km to mi”",
    "units.sub": "Enter copies the result",
    "units.cat.length": "length", "units.cat.mass": "mass", "units.cat.volume": "volume",
    "units.cat.data": "data", "units.cat.time": "time", "units.cat.speed": "speed",
    "units.cat.area": "area",

    # --- weather -------------------------------------------------------------
    "wx.name": "Weather",
    "wx.desc": "current weather and forecast",
    "wx.examples": ["weather", "weather London", "weather Kraków"],
    "wx.err.offline": "No connection to the weather service",
    "wx.err.not_found": "Place “{city}” not found",
    "wx.err.forecast": "Could not fetch the forecast",
    "wx.sub": "Feels like {feels}°C · wind {wind} km/h · humidity {humidity}%",
    "wx.tomorrow": "tomorrow",
    "wx.days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    "wx.rain": "Chance of rain {rain}%",
    "wx.search": "weather",
    "wx.code.0": "clear sky", "wx.code.1": "mostly sunny", "wx.code.2": "partly cloudy",
    "wx.code.3": "overcast", "wx.code.45": "fog", "wx.code.48": "rime fog",
    "wx.code.51": "light drizzle", "wx.code.53": "drizzle", "wx.code.55": "dense drizzle",
    "wx.code.56": "freezing drizzle", "wx.code.57": "freezing drizzle",
    "wx.code.61": "light rain", "wx.code.63": "rain", "wx.code.65": "heavy rain",
    "wx.code.66": "freezing rain", "wx.code.67": "freezing rain",
    "wx.code.71": "light snow", "wx.code.73": "snow", "wx.code.75": "heavy snow",
    "wx.code.77": "snow grains", "wx.code.80": "rain showers", "wx.code.81": "showers",
    "wx.code.82": "violent showers", "wx.code.85": "snow showers", "wx.code.86": "blizzard",
    "wx.code.95": "thunderstorm", "wx.code.96": "thunderstorm with hail",
    "wx.code.99": "severe thunderstorm with hail",

    # --- web search ----------------------------------------------------------
    "web.name": "Web search",
    "web.desc": "YouTube, Google, Wikipedia, maps, translate…",
    "web.examples": ["yt lofi", "wiki Marie Curie", "maps Kraków", "tlumacz dzień dobry"],
    "web.search": "Search {name}: {text}",
    "web.type": "Type what to search for on {name}",
    "web.engine.mapa": "Google Maps",
    "web.engine.maps": "Google Maps",
    "web.engine.tlumacz": "Google Translate (→ PL)",
    "web.engine.tlumacz-en": "Google Translate (→ EN)",
    "web.engine.sjp": "Polish dictionary (SJP)",

    # --- world time ----------------------------------------------------------
    "wt.name": "Time zones",
    "wt.desc": "world clock and time zone conversion",
    "wt.examples": ["time tokyo", "15:00 new york to pl", "time 9:30 pl to tokyo"],
    "wt.err.python": "Time zones need Python 3.9+",
    "wt.err.tzdata": "No data for time zone {iana} (install the tzdata package)",
    "wt.err.unknown": "I don't know this place – try e.g. “time tokyo”",
    "wt.same": "same time as yours",
    "wt.offset": "{sign}{num} h relative to you",
    "wt.next_day": " (next day)",
    "wt.prev_day": " (previous day)",
    "wt.local": "your time",
    "wt.city_sub": "{offset} · {iana} · Enter copies the time",
    "wt.conv_sub": "{weekday} · Enter copies the time",
}

PL: Dict[str, Any] = {
    # --- ogólne --------------------------------------------------------------
    "config.load_error": "Nie udało się wczytać konfiguracji: {error}",
    "error.title": "Błąd",
    "notify.copied": "Skopiowano",
    "num.decimal": ",",
    "key.space": "Spacja",
    "results.one": "1 wynik",
    "results.few": "{n} wyniki",
    "results.many": "{n} wyników",

    # --- okno paska ----------------------------------------------------------
    "bar.placeholder": "Wpisz polecenie…  (? = lista poleceń)",
    "bar.loading": "Ładowanie…",
    "hint.run": "↵ uruchom",
    "hint.copy": "↵ kopiuj",
    "hint.insert": "↵ wpisz",
    "home.recent": "Ostatnio używane · Enter wstawia",
    "home.tip": "{desc} · Tab wstawia",
    "home.tips": [["?", "Pomoc – wszystkie polecenia"], ["calc 15% z 240", "Kalkulator"],
                  ["kurs eur", "Kurs euro (NBP)"], ["pogoda", "Pogoda"],
                  ["timer 10m", "Minutnik"], ["yt lofi", "Szukaj na YouTube"]],
    "home.footer": "{hotkey} · [↑][↓] wybór · [↵] uruchom · [Tab] uzupełnij · [Esc] zamknij",
    "status.footer": "{results} · [↵] uruchom · [Tab] uzupełnij",
    "hotkey.inactive": "Skrót nieaktywny – kliknij ikonę w zasobniku",

    # --- menu zasobnika ------------------------------------------------------
    "tray.show": "Pokaż pasek",
    "tray.help": "Pomoc (lista poleceń)",
    "tray.settings": "Ustawienia…",
    "tray.plugins": "Folder wtyczek…",
    "tray.login": "Uruchamiaj przy logowaniu",
    "tray.language": "Język",
    "tray.quit": "Zamknij UsefulBar",
    "tray.update_download": "Pobierz nową wersję {version}…",
    "tray.update_check": "Sprawdź aktualizacje (v{version})…",
    "tray.update_checking": "Sprawdzam aktualizacje…",
    "login.error": "Nie udało się zmienić startu przy logowaniu: {error}",
    "update.available_title": "Nowa wersja UsefulBar {version}",
    "update.available_text": "Kliknij, żeby pobrać (albo wybierz „Pobierz nową wersję” w menu).",
    "update.latest": "Masz najnowszą wersję ({version}).",
    "update.err.no_release": "Na GitHubie nie ma jeszcze żadnego wydania.",
    "update.err.rate_limit": "GitHub chwilowo ograniczył liczbę zapytań. Spróbuj później.",
    "update.err.http": "GitHub odpowiedział błędem {code}.",
    "update.err.offline": "Brak połączenia z GitHubem. Sprawdź internet.",
    "update.err.no_version": "GitHub zwrócił wydanie bez numeru wersji.",
    "update.err.failed": "Nie udało się sprawdzić aktualizacji ({error}).",

    # --- konsola -------------------------------------------------------------
    "console.already_running": "UsefulBar już działa – pokazuję pasek.",
    "console.fonts_failed": "Nie udało się wczytać czcionek – używam systemowych.",
    "console.running": "UsefulBar {version} działa. Skrót: {hotkey} (backend: {backend})",
    "console.no_backend": "brak",
    "console.hotkey_failed": "Nie udało się zarejestrować skrótu:",
    "console.plugin_error": "Błąd wtyczki:",
    "hotkey.err.empty": "Pusty skrót klawiszowy",
    "hotkey.err.modifier": "Nieznany modyfikator: {key}",
    "hotkey.err.mac_key": "Nieobsługiwany klawisz na macOS: {key}",
    "hotkey.err.callback": "Błąd obsługi skrótu:",
    "hotkey.err.install": "InstallEventHandler zwrócił błąd {err}",
    "hotkey.err.taken": "Skrót {hotkey} jest zajęty przez inną aplikację (błąd {err})",

    # --- system wtyczek ------------------------------------------------------
    "plugin.default_name": "Wtyczka",
    "plugin.example": "Przykład – {name}",
    "plugin.error": "Błąd wtyczki {name}: {error}",
    "plugin.error_sub": "Szczegóły w konsoli",

    # --- aplikacje -----------------------------------------------------------
    "apps.name": "Aplikacje",
    "apps.desc": "uruchamia zainstalowane programy",
    "apps.examples": ["app notes", "app spotify", "chrome"],
    "apps.launch_sub": "Uruchom aplikację · {path}",
    "apps.count": "Znam {count} aplikacji – wpisz nazwę",
    "apps.not_found": "Nie znaleziono takiej aplikacji",

    # --- kalkulator ----------------------------------------------------------
    "calc.name": "Kalkulator",
    "calc.desc": "działania, procenty, funkcje",
    "calc.examples": ["calc 15% z 240", "calc 240 + 23%", "calc 30 z 120",
                      "calc sqrt(2)^2 + silnia(5)"],
    "calc.err.power": "Za duża potęga",
    "calc.err.factorial": "Za duża silnia",
    "calc.err.unsupported": "Nieobsługiwane wyrażenie",
    "calc.err.invalid": "Niepoprawne wyrażenie",
    "calc.err.zero": "Nie dziel przez zero 🙂",
    "calc.percent_sub": "{part} to {pct} z {whole} · Enter kopiuje",
    "calc.result_sub": "{expr} · Enter kopiuje wynik",

    # --- schowek -------------------------------------------------------------
    "clip.name": "Historia schowka",
    "clip.desc": "ostatnio skopiowane teksty (tylko w pamięci)",
    "clip.examples": ["schowek", "schowek szukaj link", "schowek wyczyść"],
    "clip.title": "Schowek",
    "clip.cleared": "Historia schowka wyczyszczona",
    "clip.clear": "Wyczyść historię schowka",
    "clip.empty": "Historia schowka jest pusta",
    "clip.empty_sub": "Skopiuj coś (Ctrl/Cmd+C), a pojawi się tutaj",
    "clip.item_sub": "{count} znaków · Enter kopiuje ponownie",

    # --- waluty --------------------------------------------------------------
    "fx.name": "Kursy walut",
    "fx.desc": "aktualne kursy średnie NBP",
    "fx.examples": ["kurs eur", "kurs 100 usd", "kurs 50 eur na gbp"],
    "fx.usage": "Użyj np.: kurs eur, kurs 100 usd na eur",
    "fx.unknown": "NBP nie zna waluty {code}",
    "fx.offline": "Brak połączenia z NBP – sprawdź internet",
    "fx.sub": "Kurs średni NBP z {day} · Enter kopiuje",
    "fx.in_pln": "Kurs w złotówkach",
    "fx.chart": "Pokaż wykres kursu",
    "fx.chart_sub": "Otwiera stronę z historią kursu",

    # --- daty ----------------------------------------------------------------
    "dates.name": "Daty",
    "dates.desc": "dzisiejsza data, odliczanie dni",
    "dates.examples": ["ile do 24.12", "ile do święta", "data", "data +100"],
    "dates.weekdays": ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota",
                       "niedziela"],
    "dates.months": ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca",
                     "sierpnia", "września", "października", "listopada", "grudnia"],
    "dates.full": "{weekday}, {day} {month} {year}",
    "dates.short": "{day} {month} {year} ({weekday})",
    "dates.day_one": "dzień",
    "dates.day_many": "dni",
    "dates.err.no_such": "Taka data nie istnieje",
    "dates.err.give": "Podaj datę, np. 24.12 albo 2027-06-25",
    "dates.left": "Zostało {n} {days} do {date}",
    "dates.ago": "Minęło {n} {days} od {date}",
    "dates.today": "To dzisiaj! 🎉",
    "dates.weeks_sub": "To {weeks} tyg. i {days} dni · Enter kopiuje liczbę dni",
    "dates.in": "Za {n} dni",
    "dates.before": "Przed {n} dni",
    "dates.copy_sub": "Enter kopiuje datę (RRRR-MM-DD)",
    "dates.week": "Tydzień {week}. · dzień {day}. roku",
    "dates.year_left": "Do końca roku: {n} dni",

    # --- notatki -------------------------------------------------------------
    "notes.name": "Notatki",
    "notes.desc": "szybkie notatki zapisywane lokalnie",
    "notes.examples": ["notatka zadanie z matmy na piątek", "notatki", "notatki szukaj matma"],
    "notes.saved": "Notatka zapisana",
    "notes.deleted": "Notatka usunięta",
    "notes.save": "Zapisz notatkę: {text}",
    "notes.save_sub": "Enter, aby zapisać",
    "notes.delete": "Usuń notatkę {n}: {text}",
    "notes.delete_sub": "Enter, aby usunąć",
    "notes.err.number": "Podaj numer notatki, np. „notatki usuń 2”",
    "notes.empty": "Nie masz jeszcze notatek",
    "notes.empty_sub": "Wpisz „notatka treść”, żeby dodać pierwszą",
    "notes.new": "notatka ",
    "notes.item_sub": "{created} · Enter kopiuje · „notatki usuń {n}” usuwa",
    "notes.open_file": "Otwórz plik z notatkami",

    # --- hasła ---------------------------------------------------------------
    "pw.name": "Generator haseł",
    "pw.desc": "bezpieczne hasła i hasła-zdania",
    "pw.examples": ["haslo", "haslo 24", "haslo 4 slowa"],
    "pw.weak": "słabe",
    "pw.medium": "średnie",
    "pw.strong": "silne",
    "pw.very_strong": "bardzo silne",
    "pw.phrase_sub": "Hasło-zdanie, {strength} · Enter kopiuje",
    "pw.sub": "{length} znaków, {strength} · Enter kopiuje",
    "pw.tip": "Wskazówka: nie używaj tego samego hasła w wielu miejscach",
    "pw.tip_sub": "Najlepiej przechowuj hasła w menedżerze haseł",

    # --- losowanie -----------------------------------------------------------
    "rnd.name": "Losowanie",
    "rnd.desc": "kostka, moneta, liczby, losowanie z listy, grupy",
    "rnd.examples": ["kostka 2d6", "moneta", "losuj 1 100", "losuj Ala, Bartek, Celina",
                     "grupy 3: Ala, Bartek, Celina, Darek, Ewa, Franek"],
    "rnd.heads": "Orzeł 🦅",
    "rnd.tails": "Reszka 🪙",
    "rnd.coin_sub": "Rzut monetą · wpisz spację, by rzucić ponownie",
    "rnd.dice_sub": "{count}× kostka k{sides} · wpisz spację, by rzucić ponownie",
    "rnd.err.groups": "Za mało osób na tyle grup",
    "rnd.group": "Grupa {n}: {names}",
    "rnd.groups_sub": "Enter kopiuje wszystkie grupy",
    "rnd.number_sub": "Losowa liczba z zakresu {lo}–{hi}",
    "rnd.picked_sub": "Wylosowano 1 z {n} · Enter kopiuje",
    "rnd.order": "Kolejność: {order}",
    "rnd.order_sub": "Losowa kolejność · Enter kopiuje",
    "rnd.err.usage": "Podaj zakres (1 100) albo listę po przecinkach",

    # --- pomoc i system ------------------------------------------------------
    "help.name": "Pomoc",
    "help.desc": "lista wszystkich poleceń",
    "help.examples": ["?", "pomoc pogoda"],
    "help.sub": "Polecenia: {keywords} · np. „{example}” · Tab wstawia przykład",
    "help.load_error": "Błąd ładowania wtyczki",
    "sys.name": "System",
    "sys.desc": "IP, blokada ekranu, ustawienia, wyjście",
    "sys.examples": ["ip", "zablokuj", "ustawienia", "wtyczki", "info"],
    "sys.ip_sub": "Lokalny adres IP ({host}) · Enter kopiuje",
    "sys.lock": "Zablokuj ekran",
    "sys.settings": "Otwórz ustawienia (config.json)",
    "sys.settings_sub": "Po zmianie uruchom UsefulBar ponownie",
    "sys.data_dir": "Otwórz folder danych",
    "sys.plugins": "Otwórz folder własnych wtyczek",
    "sys.plugins_sub": "Wrzuć tu plik .py z klasą Plugin · {folder}",
    "sys.quit": "Zamknij UsefulBar",
    "sys.info_sub": "Załadowane wtyczki: {n} · skrót: {hotkey}",

    # --- minutnik ------------------------------------------------------------
    "timer.name": "Minutnik",
    "timer.desc": "minutniki, przypomnienia, pomodoro",
    "timer.examples": ["timer 10m", "timer 1h 30m pranie", "timer 15:45 wyjście", "pomodoro"],
    "timer.done_title": "⏰ Czas minął!",
    "timer.done": "Minutnik zakończony",
    "timer.set_title": "Minutnik ustawiony",
    "timer.set": "{label} – za {time}",
    "timer.default_label": "Minutnik",
    "timer.cancelled": "Minutnik anulowany",
    "timer.pomo_back": "🍅 Koniec przerwy – wracamy do pracy!",
    "timer.pomo_break": "🍅 Pomodoro: czas na {n}-minutową przerwę!",
    "timer.none": "Brak aktywnych minutników",
    "timer.none_sub": "Wpisz np. „timer 10m herbata”",
    "timer.left": "{label} – zostało {time}",
    "timer.cancel_sub": "Enter = anuluj ten minutnik",
    "timer.pomo": "Start Pomodoro: {work} min pracy + {brk} min przerwy",
    "timer.pomo_sub": "Technika Pomodoro pomaga się skupić – Enter, aby zacząć",
    "timer.cancel_all": "Anuluj wszystkie minutniki ({n})",
    "timer.err.parse": "Nie rozumiem czasu – spróbuj „timer 10m” albo „timer 15:30”",
    "timer.err.max": "Maksymalnie 7 dni",
    "timer.title": "Minutnik: {time}",
    "timer.sub": "Zadzwoni o {time} · Enter, aby uruchomić",

    # --- tłumacz -------------------------------------------------------------
    "tl.name": "Tłumacz",
    "tl.desc": "tłumaczenie tekstu (MyMemory), obcy → PL, PL → EN",
    "tl.examples": ["tl hello", "tl dzień dobry", "tl de: good morning"],
    "tl.err.odd": "Serwis tłumaczeń zwrócił dziwną odpowiedź",
    "tl.err.offline": "Brak połączenia z serwisem tłumaczeń – sprawdź internet",
    "tl.err.quota": "Wyczerpano dzienny limit darmowych tłumaczeń – spróbuj jutro",
    "tl.err.refused": "Serwis tłumaczeń odmówił",
    "tl.err.empty": "Serwis tłumaczeń nie zwrócił wyniku",
    "tl.sub": "{src} → {dst} · Enter kopiuje tłumaczenie",
    "tl.google": "Otwórz w Tłumaczu Google",
    "tl.google_sub": "Więcej wariantów i wymowa",
    "lang.pl": "polski", "lang.en": "angielski", "lang.de": "niemiecki", "lang.es": "hiszpański",
    "lang.fr": "francuski", "lang.it": "włoski", "lang.uk": "ukraiński", "lang.cs": "czeski",
    "lang.pt": "portugalski", "lang.nl": "niderlandzki", "lang.sv": "szwedzki",
    "lang.ru": "rosyjski", "lang.ja": "japoński", "lang.zh": "chiński", "lang.ko": "koreański",
    "lang.tr": "turecki",

    # --- jednostki -----------------------------------------------------------
    "units.name": "Jednostki",
    "units.desc": "długość, masa, temperatura, dane, czas…",
    "units.examples": ["przelicz 5 km na mile", "przelicz 100 f na c", "przelicz 3 szklanki na ml"],
    "units.err.mismatch": "Nie da się zamienić: {src} → {dst}",
    "units.err.unknown": "Nie znam tych jednostek – spróbuj np. „5 km na mile”",
    "units.sub": "Enter kopiuje wynik",
    "units.cat.length": "długość", "units.cat.mass": "masa", "units.cat.volume": "objętość",
    "units.cat.data": "dane", "units.cat.time": "czas", "units.cat.speed": "prędkość",
    "units.cat.area": "powierzchnia",

    # --- pogoda --------------------------------------------------------------
    "wx.name": "Pogoda",
    "wx.desc": "aktualna pogoda i prognoza",
    "wx.examples": ["pogoda", "pogoda Kraków", "pogoda Gdańsk"],
    "wx.err.offline": "Brak połączenia z serwisem pogody",
    "wx.err.not_found": "Nie znaleziono miejscowości „{city}”",
    "wx.err.forecast": "Nie udało się pobrać prognozy",
    "wx.sub": "Odczuwalna {feels}°C · wiatr {wind} km/h · wilgotność {humidity}%",
    "wx.tomorrow": "jutro",
    "wx.days": ["pon", "wt", "śr", "czw", "pt", "sob", "niedz"],
    "wx.rain": "Szansa opadów {rain}%",
    "wx.search": "pogoda",
    "wx.code.0": "bezchmurnie", "wx.code.1": "przeważnie słonecznie",
    "wx.code.2": "częściowe zachmurzenie", "wx.code.3": "pochmurno", "wx.code.45": "mgła",
    "wx.code.48": "szadź", "wx.code.51": "lekka mżawka", "wx.code.53": "mżawka",
    "wx.code.55": "gęsta mżawka", "wx.code.56": "marznąca mżawka",
    "wx.code.57": "marznąca mżawka", "wx.code.61": "słaby deszcz", "wx.code.63": "deszcz",
    "wx.code.65": "ulewa", "wx.code.66": "marznący deszcz", "wx.code.67": "marznący deszcz",
    "wx.code.71": "słaby śnieg", "wx.code.73": "śnieg", "wx.code.75": "intensywny śnieg",
    "wx.code.77": "ziarna śniegu", "wx.code.80": "przelotny deszcz",
    "wx.code.81": "przelotne opady", "wx.code.82": "gwałtowne ulewy",
    "wx.code.85": "przelotny śnieg", "wx.code.86": "śnieżyca", "wx.code.95": "burza",
    "wx.code.96": "burza z gradem", "wx.code.99": "silna burza z gradem",

    # --- wyszukiwarki --------------------------------------------------------
    "web.name": "Wyszukiwarki",
    "web.desc": "YouTube, Google, Wikipedia, mapy, tłumacz…",
    "web.examples": ["yt lofi", "wiki Maria Skłodowska-Curie", "mapa Infotech Kraków",
                     "tlumacz good morning"],
    "web.search": "Szukaj w {name}: {text}",
    "web.type": "Wpisz, czego szukać w {name}",
    "web.engine.mapa": "Mapy Google",
    "web.engine.maps": "Mapy Google",
    "web.engine.tlumacz": "Tłumacz (→ PL)",
    "web.engine.tlumacz-en": "Tłumacz (→ EN)",
    "web.engine.sjp": "Słownik języka polskiego",

    # --- strefy czasowe ------------------------------------------------------
    "wt.name": "Strefy czasowe",
    "wt.desc": "godzina na świecie i przeliczanie stref",
    "wt.examples": ["czas tokio", "15:00 nowy jork na pl", "czas 9:30 pl na tokio"],
    "wt.err.python": "Strefy czasowe wymagają Pythona 3.9+",
    "wt.err.tzdata": "Brak danych strefy {iana} (zainstaluj pakiet tzdata)",
    "wt.err.unknown": "Nie znam tego miejsca – spróbuj np. „czas tokio”",
    "wt.same": "ta sama godzina co u Ciebie",
    "wt.offset": "{sign}{num} h względem Ciebie",
    "wt.next_day": " (następnego dnia)",
    "wt.prev_day": " (poprzedniego dnia)",
    "wt.local": "u Ciebie",
    "wt.city_sub": "{offset} · {iana} · Enter kopiuje godzinę",
    "wt.conv_sub": "{weekday} · Enter kopiuje godzinę",
}

STRINGS: Dict[str, Dict[str, Any]] = {"en": EN, "pl": PL}
