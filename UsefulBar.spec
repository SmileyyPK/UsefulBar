# -*- mode: python ; coding: utf-8 -*-
# Plik PyInstallera wspólny dla Windows i macOS.
#   Windows: scripts\build_windows.bat  -> dist\UsefulBar\UsefulBar.exe
#   macOS:   scripts/build_macos.sh     -> dist/UsefulBar.app
import sys
from PyInstaller.utils.hooks import collect_submodules

hidden = collect_submodules("usefulbar.plugins")
if sys.platform == "win32":
    hidden += ["keyboard"]
elif sys.platform == "darwin":
    hidden += ["AppKit", "pynput.keyboard._darwin"]

a = Analysis(
    ["run.py"],
    pathex=["."],
    hiddenimports=hidden,
    excludes=["tkinter", "PySide6.QtWebEngineCore", "PySide6.Qt3DCore", "PySide6.QtQuick"],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="UsefulBar",
    console=False,          # bez czarnego okna konsoli na Windows
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="UsefulBar", upx=False)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="UsefulBar.app",
        bundle_identifier="pl.infotech.usefulbar",
        info_plist={
            "LSUIElement": True,               # bez ikony w Docku – tylko pasek menu
            "CFBundleShortVersionString": "1.0.0",
            "NSHighResolutionCapable": True,
        },
    )
