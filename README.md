<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="UsefulBar icon">
</p>

<h1 align="center">UsefulBar</h1>

<p align="center">
  <b>A quick-action bar like Spotlight or Raycast, for Windows and macOS.</b><br>
  One hotkey, type a command and press Enter: calculator, exchange rates, weather, translation, time zones, timers, notes and 16 plugins in total, and you can write your own in Python.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/UsefulBar/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/UsefulBar?label=release&color=ff2a3d" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Qt-PySide6-41CD52?logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/plugins-16-ff2a3d" alt="16 plugins">
  <img src="https://img.shields.io/badge/language-English%20%7C%20Polski-555" alt="English and Polish">
  <a href="https://github.com/SmileyyPK/UsefulBar/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/UsefulBar/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · all my apps in one place · <a href="https://smileyypk.github.io/#demo">try it in the browser</a>
</p>

---

## At a glance

| You type | You get |
|---|---|
| `calc 15% of 240` | **36** (works without `calc` too) |
| `fx eur` | 1 EUR = 4,45 PLN (NBP average rate) |
| `weather Kraków` | current weather and a 3-day forecast |
| `tl hello` | **cześć** (translation, Enter copies it) |
| `15:00 new york to pl` | 15:00 New York = 21:00 Poland |
| `timer 10m tea` | a timer with a notification |
| `yt lofi` | a YouTube search in your browser |

Open the bar with **Alt+Space** on Windows or **⌥ Option+Space** on a Mac. Every command is a separate
**plugin**, so new ones can be added endlessly. UsefulBar tells you about a new version itself: with a
notification and an **Update to … now** item in the tray menu that installs it and restarts the app. The interface is in **English** by default;
**Polish** is one click away in the tray menu.

## Contents

- [✨ Features](#-features)
- [Download](#-download)
- [First launch](#first-launch)
- [How to use](#how-to-use)
- [Settings](#settings)
- [Custom plugins](#custom-plugins)
- [Privacy](#privacy)
- [Troubleshooting](#troubleshooting)
- [Build from source](#build-from-source)
- [Architecture](#architecture)
- [Releasing a new version](#releasing-a-new-version)
- [Uninstall](#uninstall)
- [License](#license)

## ✨ Features

| Plugin | Examples | What it does |
|---|---|---|
| 🧮 Calculator | `calc 15% of 240`, `calc 240 + 23%`, `calc 30 of 120`, `2*(3+4)^2` | arithmetic, percentages, VAT, `sqrt`, `fact`, `sin`… Works **without a keyword** too |
| 💱 Exchange rates | `fx eur`, `fx 100 usd`, `fx 50 eur to gbp` | NBP (National Bank of Poland) average rates and currency conversion |
| 🌤️ Weather | `weather`, `weather Gdańsk` | weather now and for 3 days (Open-Meteo, no API key) |
| 🌍 Translate | `tl hello`, `tl dzień dobry`, `tl de: good morning` | translation in the bar via MyMemory (the same service as the [Tłumacz](https://github.com/SmileyyPK/Tlumacz) app): foreign language → Polish, Polish → English, `xx:` picks the target language. Enter copies the result |
| 🕒 Time zones | `time tokyo`, `time`, `15:00 new york to pl`, `3pm london`, `time 9:30 pl to tokyo` | the time in ~45 cities and countries, the difference from yours, converting a time between zones (works **without a keyword** too, offline) |
| ⏱️ Timer | `timer 10m`, `timer 1h 30m laundry`, `timer 15:45 leave`, `timer` | timers, reminders at a set time, list and cancel |
| 🍅 Pomodoro | `pomodoro`, `pomodoro 50 10` | a work block, then a break starts automatically |
| 🔎 Web search | `yt`, `g`, `ddg`, `wiki`, `maps`, `gh`, `so`, `tlumacz`, `sjp`, `pypi` | opens a search in your browser |
| 📏 Units | `5 km to mi`, `100 f to c`, `2 cups to ml`, `1 gib to mb` | length, mass, temperature, volume, data, time, speed, area |
| 🚀 Apps | `spotify`, `app chrome` | launches installed programs (fuzzy matching, e.g. `vsc` → Visual Studio Code) |
| 📋 Clipboard history | `clip`, `clip search link`, `clip clear` | the last 25 copied texts, **kept in memory only** |
| 📝 Notes | `note buy milk`, `notes`, `notes find math`, `notes delete 2` | quick notes saved locally |
| 🔑 Passwords | `password`, `password 24`, `password 4 words` | secure passwords (the `secrets` module), never saved to history |
| 📅 Dates | `date`, `date +100`, `days until 24.12`, `days until christmas` | today's date, week number, day countdown |
| 🎲 Random | `dice 2d6`, `coin`, `pick 1 100`, `pick Alice, Bob, Carol`, `groups 3: Alice, Bob, …` | dice, coin, numbers, picking people, splitting into groups (handy in class) |
| ⚙️ System | `ip`, `lock`, `settings`, `plugins`, `info`, `quit` | system tools |
| ❓ Help | `?`, `help weather` | a list of all plugins |
| 🌐 Language | tray menu → **Language** | English (default) or Polish, switched instantly |

The Polish keywords work in both languages: `kurs eur`, `pogoda`, `czas tokio`, `notatka`, `haslo`, `ile do 24.12`,
`kostka`, `moneta`, `losuj`, `schowek`, `przelicz`, `zablokuj`, `ustawienia`, `wtyczki`, `wyjdz`, `pomoc`.

## 📥 Download

Ready-made builds, no Python needed, are in [Releases](https://github.com/SmileyyPK/UsefulBar/releases/latest)
and on [smileyypk.github.io](https://smileyypk.github.io):

| System | File |
|---|---|
| macOS – Apple Silicon (M1 and newer) | [UsefulBar-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-macOS-AppleSilicon.zip) |
| macOS – Intel | [UsefulBar-macOS-Intel.zip](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-macOS-Intel.zip) |
| Windows 10 and 11 | [UsefulBar-Windows.exe](https://github.com/SmileyyPK/UsefulBar/releases/latest/download/UsefulBar-Windows.exe) |

## First launch

1. **System warning.** The app isn't signed with a paid certificate, so the first time:
   on macOS **System Settings → Privacy & Security → Open Anyway**, on Windows
   **More info → Run anyway**.
2. **Where the app is.** On a Mac there's no Dock icon, just a **U** in the menu bar. On Windows the icon is
   in the tray next to the clock.
3. **Press the hotkey** (Alt+Space / ⌥+Space) and type `?` to see all plugins.
4. **Start with the system:** tick **Launch at login** in the icon's menu. After you log in, UsefulBar waits
   hidden, ready for the hotkey.
5. **Polski?** Tray menu → **Language → Polski**. The menu and the bar switch at once.

> On a Mac the hotkey uses a native API (Carbon `RegisterEventHotKey`), so you **don't** need to grant
> “Input Monitoring” or “Accessibility” permissions.

## How to use

| Key | Action |
|---|---|
| `Alt+Space` / `⌥+Space` | show / hide the bar |
| `↑` `↓` | pick a result (`↑` in an empty field brings back previous commands) |
| `Enter` | run or copy the result |
| `Tab` | complete the command (e.g. `wea` + Tab → `weather `) |
| `Ctrl+1…9` / `⌘1…9` | pick a result quickly |
| `Esc` | clear the field, press again to hide the bar |

## Settings

**Language:** tray menu → **Language → English / Polski**. The change applies immediately (menu, bar, plugin
results) and is saved as `"language"` in `config.json`. Without that key the app is in English.

Other settings: type `settings` in the bar or open the file yourself:

- Windows: `%APPDATA%\UsefulBar\config.json`
- macOS: `~/Library/Application Support/UsefulBar/config.json`

```json
{
  "language": "en",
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

| Key | Meaning |
|---|---|
| `language` | `en` (English, default) or `pl` (Polish); easier to change from the tray menu |
| `hotkey` | the hotkey, e.g. `ctrl+space`, `ctrl+shift+k`, `cmd+shift+space` (macOS) |
| `default_city` | the city for plain `weather` |
| `base_currency` | the currency `fx` converts to |
| `max_results` | how many results to show |
| `theme` | only `dark` (black-and-red theme), an old `light` value is ignored |
| `clipboard_history_size` | how many texts the clipboard history keeps |
| `search_engines` | your own search engines: keyword → address with `{q}` |

Restart the app after editing the file (the language doesn't need a restart).

**Started from [SmileyyHub](https://github.com/SmileyyPK/SmileyyHub).** The hub passes `--language en|pl`
(saved in `config.json` like the tray menu choice) and, for **Open full settings**, `--settings`: UsefulBar
starts and opens `config.json` in your default editor, the same as **Settings** in the tray menu.

## Custom plugins

1. Type `plugins` in the bar to open the custom plugins folder.
2. Drop a `.py` file there, e.g. [`examples/hello_plugin.py`](examples/hello_plugin.py).
3. Restart UsefulBar.

```python
from usefulbar.plugin_base import Plugin, Query, Result

class HelloPlugin(Plugin):
    name = "Greeting"
    description = "says hi"
    keywords = ["hey"]
    examples = ["hey Ola"]
    icon = "👋"

    def handle(self, query: Query):
        text = f"Hi, {query.args or 'stranger'}!"
        return [Result(title=text, subtitle="Enter copies", copy_text=text)]
```

| API element | What for |
|---|---|
| `Result(title, subtitle, icon, action=..., copy_text=..., complete_to=..., score=...)` | a result; `action` is a function run on Enter, `copy_text` is text copied to the clipboard |
| `self.ctx.open_url(url)`, `self.ctx.copy(text)` | open an address, copy |
| `self.ctx.notify(title, message)`, `self.ctx.schedule(seconds, function)` | a notification, a delayed task |
| `self.ctx.get_json(url, params)` | data from the internet with a cache; set `slow = True` and the plugin runs in the background |
| `fallback = True` + `handle_fallback(query)` | the plugin also reacts to queries without a keyword |

## Privacy

- 🌐 **Only these go to the internet:** queries to **NBP** (exchange rates), **Open-Meteo** (weather: just the city
  name) and **MyMemory** (translation: only the text typed after `tl`, up to 500 characters). Search engines open in
  your browser. The other 13 plugins work offline.
- 🔔 **Update check:** at start and once a day, one request to `api.github.com` for the latest release, with none
  of your data. Manually: tray menu → **Check for updates**. Turn off the automatic check with the environment
  variable `SMILEYY_NO_UPDATE_CHECK=1`.
- 📋 **Clipboard history** lives only in RAM and is gone when the app closes, because clipboards often hold passwords.
- 🔑 **Passwords** are generated locally (`secrets`) and never go into the command history.
- 📂 **Notes** (`notes.json`) and the command history (`history.json`) stay only in the app's data folder.
- 🧮 **The calculator** evaluates through syntax analysis (AST), not `eval`, so typed text can't run any code.
- 🎲 Names typed into the random picker aren't saved.

## Troubleshooting

**macOS: ⌥+Space types a space instead of opening the bar**
- ⌥+Space normally types a non-breaking space. If UsefulBar isn't running, a space gets typed. Start the app
  or change `hotkey` in the settings.

**Windows: Alt+Space opens the window menu**
- The hotkey is handled by the `keyboard` library, which “swallows” Alt+Space. If the menu shows up, UsefulBar isn't
  running or another program took the hotkey.

**Doesn't start after login**
- After moving the app (e.g. to **Applications**) launch it once by hand and it fixes the saved path itself.
- macOS: check **System Settings → General → Login Items** (“Allow in the Background”).
- Windows: the option works only in the `.exe` build. Also check **Task Manager → Startup apps**.

**Weather, exchange rates or translation don't load**
- These three plugins need the internet. Results are cached for a while, so try again once you're back online.
- Translate: a message about the limit means the free ~5000 characters a day at MyMemory are used up. It works again the next day.

**`time` doesn't know my city**
- Type the capital or the country (`time japan`) or a full IANA zone name, e.g. `time America/Phoenix`.

## Build from source

**Requirements:** Python 3.9+.

```bash
git clone https://github.com/SmileyyPK/UsefulBar.git
cd UsefulBar
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py                    # --show shows the bar right away
```

Shortcuts: `scripts\run_windows.bat` and `scripts\build_windows.bat` (Windows), `./scripts/run_macos.sh`
and `./scripts/build_macos.sh` (macOS). Build output goes to `dist/upload/`.

**Tests:**

```bash
pip install -r requirements-dev.txt
python -m pytest
python -m usefulbar --selftest   # quick plugin test without a window
```

The tests run without the internet and without a window: they check the calculator (percentages, division by zero,
safety without `eval`), exchange rates and translation (on a stand-in API), time zones, timers, units, dates,
passwords, notes, app matching, hotkeys, routing queries to plugins, loading custom plugins, English command
aliases and both languages (every text exists in English and Polish, the tray menu switches language and the
choice is saved).

## Architecture

```
usefulbar/
├── app.py             // Qt window, tray, notifications, history (shared)
├── i18n.py            // all interface texts: English (default) and Polish
├── theme.py           // colours and fonts (black-and-red theme)
├── hotkey.py          // global hotkey: keyboard (Windows) / Carbon (macOS) / pynput
├── platform_utils.py  // Windows ↔ macOS differences (opening, lock, app list)
├── plugin_base.py     // Plugin, Result, Query classes
├── plugin_manager.py  // loading plugins and routing queries
├── context.py         // API for plugins (clipboard, internet, timers)
├── config.py          // JSON settings
├── updates.py         // update check (GitHub Releases)
├── selfupdate.py      // one-click update: verified download, swap after quitting, restart
├── autostart.py       // launch at login: LaunchAgent (macOS), Run key (Windows)
├── plugins/           // built-in plugins (every file loads automatically)
└── assets/fonts/      // Space Grotesk and JetBrains Mono (OFL license)
```

**Plugins.** `plugin_manager.py` loads every file from `plugins/` and from the custom plugins folder. A query goes to
a plugin by keyword (`fx`, `weather`…), and when none matches, to plugins with `fallback = True`
(e.g. calculator, units, time zones for `15:00 new york to pl`).

**Languages.** `i18n.py` holds every text as `STRINGS = {"en": {...}, "pl": {...}}`; code asks for one with
`t("key")`. Built-in plugins declare `name = Text("calc.name")`, read anew on each access, so a language switch from
the tray menu changes the menu, the bar and plugin results without a restart.

**Updates.** `updates.py` fetches `releases/latest` from the GitHub API in a separate thread and compares the
version number with the tag the app was built from. The result returns to the Qt thread through the `update_checked` signal.

**Launch at login.** On macOS `autostart.py` writes the agent
`~/Library/LaunchAgents/pl.smileyy.usefulbar.plist`, on Windows the path to the `.exe` under the key
`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`. No administrator rights needed. On every start
UsefulBar checks that the saved path is still correct.

**Slow plugins** (`slow = True`) run in a separate thread, so the bar doesn't freeze while waiting for NBP, the weather or a translation.
Requests are sent only after a short pause in typing and cached, so the translator doesn't use up the daily
MyMemory limit on every keystroke.

**Time zones** use the IANA database (`zoneinfo`); on Windows it comes from the `tzdata` package,
bundled into the `.exe`.

## Releasing a new version

The [`release.yml`](.github/workflows/release.yml) workflow builds macOS (Apple Silicon and Intel)
and Windows versions and publishes the files in Releases:

```bash
git tag v1.5.0
git push --tags
```

## Uninstall

1. In the icon's menu untick **Launch at login**, then type `quit` in the bar (or **Quit UsefulBar** in the menu).
2. Delete `UsefulBar.app` from **Applications** or the `UsefulBar-Windows.exe` file.
3. Delete the data: `~/Library/Application Support/UsefulBar` (macOS) or `%APPDATA%\UsefulBar` (Windows).

## License

[MIT](LICENSE): you can use, change and share this code as long as you keep the author notice.

The [Space Grotesk](https://github.com/floriankarsten/space-grotesk) and
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) fonts are under the SIL Open Font License.

---

<p align="center">Made by <a href="https://smileyypk.github.io">Smileyy</a> · more apps at <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
