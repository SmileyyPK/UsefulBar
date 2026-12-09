@echo off
REM Buduje dist\upload\UsefulBar-Windows.exe. Uruchom z dowolnego miejsca.
cd /d "%~dp0\.."
py -3 -m venv .venv || python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements-dev.txt
python -m pytest -q || exit /b 1
python packaging\build.py || exit /b 1
echo Gotowe: dist\upload\UsefulBar-Windows.exe   (skrot: Alt+Spacja)
