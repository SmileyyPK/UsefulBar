#!/usr/bin/env bash
# Uruchamia UsefulBar ze źródeł (macOS). Pierwsze uruchomienie instaluje zależności.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q --upgrade pip
  .venv/bin/pip install -q -r requirements.txt
fi
# macOS potrafi oznaczyć zawartość .venv jako ukrytą (np. folder Biurko w iCloud),
# a Qt pomija ukryte pliki wtyczek -> błąd "Could not find the Qt platform plugin cocoa".
chflags -R nohidden .venv 2>/dev/null || true
exec .venv/bin/python run.py "$@"
