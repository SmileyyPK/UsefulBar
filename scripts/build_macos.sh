#!/usr/bin/env bash
# Buduje dist/UsefulBar.app (macOS). Uruchom z katalogu głównego repozytorium.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/pyinstaller --noconfirm --clean UsefulBar.spec
# Podpis lokalny (ad-hoc). Atrybuty xattr (np. z folderu Biurko w iCloud) psują codesign.
xattr -cr dist/UsefulBar.app
codesign --force --deep -s - dist/UsefulBar.app
echo
echo "Gotowe: dist/UsefulBar.app"
echo "Przeciągnij ją do folderu Aplikacje i uruchom. Skrót: Option (⌥) + Spacja"
