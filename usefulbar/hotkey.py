"""Globalny skrót klawiszowy (np. Alt+Spacja) – osobno dla każdego systemu.

* Windows – biblioteka `keyboard` (nie wymaga uprawnień administratora).
            Skrót jest „połykany”, więc Alt+Spacja nie otwiera menu okna.
* macOS   – natywne API Carbon `RegisterEventHotKey` (przez ctypes). Nie wymaga
            zgody na „Monitorowanie wprowadzania”, w przeciwieństwie do
            bibliotek `keyboard`/`pynput`, i działa w głównym wątku Qt.
* Linux / zapas – `pynput`.

Callback może zostać wywołany z innego wątku – aplikacja przekazuje go dalej
sygnałem Qt, który bezpiecznie przenosi wywołanie do wątku GUI.
"""
from __future__ import annotations

import sys
from typing import Callable, List, Optional, Tuple

MODIFIERS = {"alt", "option", "opt", "ctrl", "control", "shift", "cmd", "command", "win", "super", "meta"}


def parse_hotkey(text: str) -> Tuple[List[str], str]:
    """"Ctrl+Shift+K" -> (["ctrl", "shift"], "k")."""
    parts = [p.strip().lower() for p in text.replace(" ", "").split("+") if p.strip()]
    if not parts:
        raise ValueError("Pusty skrót klawiszowy")
    mods = []
    for p in parts[:-1]:
        if p not in MODIFIERS:
            raise ValueError(f"Nieznany modyfikator: {p}")
        mods.append({"option": "alt", "opt": "alt", "control": "ctrl", "command": "cmd",
                     "win": "cmd", "super": "cmd", "meta": "cmd"}.get(p, p))
    return mods, parts[-1]


class HotkeyBackend:
    name = "brak"

    def register(self, hotkey: str, callback: Callable[[], None]) -> None:
        raise NotImplementedError

    def unregister(self) -> None:
        pass


# --------------------------------------------------------------------------- Windows
class KeyboardBackend(HotkeyBackend):
    name = "keyboard"

    def register(self, hotkey: str, callback: Callable[[], None]) -> None:
        import keyboard  # type: ignore

        mods, key = parse_hotkey(hotkey)
        mods = ["windows" if m == "cmd" else m for m in mods]
        self._keyboard = keyboard
        self._handle = keyboard.add_hotkey("+".join(mods + [key]), callback, suppress=True)

    def unregister(self) -> None:
        try:
            self._keyboard.remove_hotkey(self._handle)
        except Exception:
            pass


# --------------------------------------------------------------------------- macOS
_MAC_KEYCODES = {
    "a": 0, "s": 1, "d": 2, "f": 3, "h": 4, "g": 5, "z": 6, "x": 7, "c": 8, "v": 9,
    "b": 11, "q": 12, "w": 13, "e": 14, "r": 15, "y": 16, "t": 17, "1": 18, "2": 19,
    "3": 20, "4": 21, "6": 22, "5": 23, "=": 24, "9": 25, "7": 26, "-": 27, "8": 28,
    "0": 29, "]": 30, "o": 31, "u": 32, "[": 33, "i": 34, "p": 35, "enter": 36,
    "return": 36, "l": 37, "j": 38, "'": 39, "k": 40, ";": 41, "\\": 42, ",": 43,
    "/": 44, "n": 45, "m": 46, ".": 47, "tab": 48, "space": 49, "spacja": 49, "`": 50,
    "esc": 53, "escape": 53, "f1": 122, "f2": 120, "f3": 99, "f4": 118, "f5": 96,
    "f6": 97, "f7": 98, "f8": 100, "f9": 101, "f10": 109, "f11": 103, "f12": 111,
}
_MAC_MODS = {"cmd": 1 << 8, "shift": 1 << 9, "alt": 1 << 11, "ctrl": 1 << 12}


def _fourcc(code: str) -> int:
    return int.from_bytes(code.encode("ascii"), "big")


class CarbonBackend(HotkeyBackend):
    name = "carbon"

    def register(self, hotkey: str, callback: Callable[[], None]) -> None:
        import ctypes
        from ctypes import POINTER, Structure, byref, c_int32, c_uint32, c_void_p

        mods, key = parse_hotkey(hotkey)
        if key not in _MAC_KEYCODES:
            raise ValueError(f"Nieobsługiwany klawisz na macOS: {key}")
        modifiers = 0
        for m in mods:
            modifiers |= _MAC_MODS[m]

        carbon = ctypes.CDLL("/System/Library/Frameworks/Carbon.framework/Carbon")

        class EventTypeSpec(Structure):
            _fields_ = [("eventClass", c_uint32), ("eventKind", c_uint32)]

        class EventHotKeyID(Structure):
            _fields_ = [("signature", c_uint32), ("id", c_uint32)]

        handler_type = ctypes.CFUNCTYPE(c_int32, c_void_p, c_void_p, c_void_p)
        carbon.GetApplicationEventTarget.restype = c_void_p
        carbon.InstallEventHandler.argtypes = [c_void_p, handler_type, c_uint32,
                                               POINTER(EventTypeSpec), c_void_p, POINTER(c_void_p)]
        carbon.InstallEventHandler.restype = c_int32
        carbon.RegisterEventHotKey.argtypes = [c_uint32, c_uint32, EventHotKeyID, c_void_p,
                                               c_uint32, POINTER(c_void_p)]
        carbon.RegisterEventHotKey.restype = c_int32
        carbon.UnregisterEventHotKey.argtypes = [c_void_p]

        def _on_event(_next, _event, _data):
            try:
                callback()
            except Exception as exc:  # pragma: no cover
                print("Błąd obsługi skrótu:", exc, file=sys.stderr)
            return 0

        # Referencje muszą żyć – inaczej garbage collector usunie callback.
        self._carbon = carbon
        self._handler = handler_type(_on_event)
        self._spec = EventTypeSpec(_fourcc("keyb"), 5)  # kEventHotKeyPressed
        target = carbon.GetApplicationEventTarget()
        self._handler_ref = c_void_p()
        err = carbon.InstallEventHandler(target, self._handler, 1, byref(self._spec), None,
                                         byref(self._handler_ref))
        if err:
            raise OSError(f"InstallEventHandler zwrócił błąd {err}")
        self._hotkey_ref = c_void_p()
        err = carbon.RegisterEventHotKey(_MAC_KEYCODES[key], modifiers,
                                         EventHotKeyID(_fourcc("UBar"), 1), target, 0,
                                         byref(self._hotkey_ref))
        if err:
            raise OSError(f"Skrót {hotkey} jest zajęty przez inną aplikację (błąd {err})")

    def unregister(self) -> None:
        try:
            self._carbon.UnregisterEventHotKey(self._hotkey_ref)
        except Exception:
            pass


# --------------------------------------------------------------------------- zapas
class PynputBackend(HotkeyBackend):
    name = "pynput"

    def register(self, hotkey: str, callback: Callable[[], None]) -> None:
        from pynput import keyboard  # type: ignore

        mods, key = parse_hotkey(hotkey)
        key = "space" if key == "spacja" else key
        combo = "+".join([f"<{m}>" for m in mods] + [f"<{key}>" if len(key) > 1 else key])
        self._listener = keyboard.GlobalHotKeys({combo: callback})
        self._listener.daemon = True
        self._listener.start()

    def unregister(self) -> None:
        try:
            self._listener.stop()
        except Exception:
            pass


def create_hotkey(hotkey: str, callback: Callable[[], None]) -> Tuple[Optional[HotkeyBackend], List[str]]:
    """Próbuje kolejnych implementacji; zwraca (backend lub None, lista błędów)."""
    if sys.platform == "win32":
        order = [KeyboardBackend, PynputBackend]
    elif sys.platform == "darwin":
        order = [CarbonBackend, PynputBackend]
    else:
        order = [PynputBackend, KeyboardBackend]
    errors: List[str] = []
    for cls in order:
        backend = cls()
        try:
            backend.register(hotkey, callback)
            return backend, errors
        except Exception as exc:
            errors.append(f"{cls.name}: {exc}")
    return None, errors
