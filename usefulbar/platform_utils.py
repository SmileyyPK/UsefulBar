"""Wszystko, co różni się między Windows a macOS, zebrane w jednym miejscu."""
from __future__ import annotations

import os
import subprocess
import sys
import webbrowser
from pathlib import Path
from typing import Dict, List

IS_WINDOWS = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"


def platform_name() -> str:
    if IS_WINDOWS:
        return "Windows"
    if IS_MAC:
        return "macOS"
    return "Linux"


def open_url(url: str) -> None:
    webbrowser.open(url)


def open_path(path: str) -> None:
    """Otwiera plik / folder / aplikację domyślnym programem systemu."""
    if IS_WINDOWS:
        os.startfile(path)  # type: ignore[attr-defined]
    elif IS_MAC:
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


def lock_screen() -> None:
    if IS_WINDOWS:
        import ctypes
        ctypes.windll.user32.LockWorkStation()
    elif IS_MAC:
        # Skrót Ctrl+Cmd+Q – blokada ekranu
        subprocess.Popen([
            "osascript", "-e",
            'tell application "System Events" to keystroke "q" using {control down, command down}',
        ])
    else:
        subprocess.Popen(["loginctl", "lock-session"])


def find_applications() -> Dict[str, str]:
    """Zwraca słownik: nazwa aplikacji -> ścieżka do uruchomienia."""
    apps: Dict[str, str] = {}
    roots: List[Path] = []
    if IS_MAC:
        roots = [Path("/Applications"), Path("/System/Applications"),
                 Path("/System/Applications/Utilities"), Path("/Applications/Utilities"),
                 Path.home() / "Applications"]
        for root in roots:
            if not root.is_dir():
                continue
            for item in root.iterdir():
                if item.suffix == ".app":
                    apps[item.stem] = str(item)
    elif IS_WINDOWS:
        roots = [
            Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData"))
            / "Microsoft" / "Windows" / "Start Menu" / "Programs",
            Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs",
        ]
        skip = ("uninstall", "odinstaluj", "readme", "help", "pomoc")
        for root in roots:
            if not root.is_dir():
                continue
            for item in root.rglob("*.lnk"):
                if any(s in item.stem.lower() for s in skip):
                    continue
                apps.setdefault(item.stem, str(item))
    else:
        for root in [Path("/usr/share/applications"), Path.home() / ".local/share/applications"]:
            if root.is_dir():
                for item in root.glob("*.desktop"):
                    apps[item.stem] = str(item)
    return apps


def prepare_background_app() -> None:
    """macOS: ukrywa ikonę z Docka (aplikacja żyje w pasku menu)."""
    if not IS_MAC:
        return
    try:
        import AppKit  # pyobjc – instalowane razem z pynput na macOS
        AppKit.NSApplication.sharedApplication().setActivationPolicy_(
            AppKit.NSApplicationActivationPolicyAccessory)
    except Exception:
        pass


def bring_to_front(win_id: int | None = None) -> None:
    """Wymusza aktywację okna – oba systemy utrudniają to aplikacjom w tle."""
    if IS_MAC:
        try:
            import AppKit
            AppKit.NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
        except Exception:
            pass
    elif IS_WINDOWS and win_id:
        try:
            import ctypes
            user32 = ctypes.windll.user32
            user32.ShowWindow(win_id, 5)  # SW_SHOW
            user32.SetForegroundWindow(win_id)
        except Exception:
            pass
