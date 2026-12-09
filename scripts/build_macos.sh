#!/usr/bin/env bash
# Buduje dist/upload/UsefulBar-macOS-*.zip (aplikacja .app). Uruchom z dowolnego miejsca.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
chflags -R nohidden .venv 2>/dev/null || true
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python packaging/build.py
echo "Rozpakuj zip i przeciągnij UsefulBar.app do folderu Aplikacje. Skrót: Option (⌥) + Spacja"
