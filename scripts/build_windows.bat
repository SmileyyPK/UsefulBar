@echo off
REM Buduje dist\UsefulBar\UsefulBar.exe (Windows). Uruchom z katalogu glownego repozytorium.
cd /d "%~dp0\.."
py -3 -m venv .venv || python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements-dev.txt
python -m pytest -q || exit /b 1
pyinstaller --noconfirm --clean UsefulBar.spec || exit /b 1
echo.
echo Gotowe: dist\UsefulBar\UsefulBar.exe   (skrot: Alt+Spacja)
