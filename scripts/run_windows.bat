@echo off
REM Uruchamia UsefulBar ze zrodel (Windows). Pierwsze uruchomienie instaluje zaleznosci.
cd /d "%~dp0\.."
if not exist .venv (
  py -3 -m venv .venv || python -m venv .venv
  .venv\Scripts\python -m pip install -q --upgrade pip
  .venv\Scripts\python -m pip install -q -r requirements.txt
)
start "" .venv\Scripts\pythonw.exe run.py %*
