import plistlib
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from usefulbar import autostart


def fake_winreg() -> types.ModuleType:
    """Klucz Run jako słownik — testy rejestru działają też na Macu i Linuksie."""
    values: dict[str, str] = {}

    class Key:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def query(_key, name):
        if name not in values:
            raise FileNotFoundError(name)
        return values[name], 1

    def delete(_key, name):
        if name not in values:
            raise FileNotFoundError(name)
        del values[name]

    module = types.ModuleType("winreg")
    module.HKEY_CURRENT_USER, module.KEY_SET_VALUE, module.REG_SZ = 1, 2, 1
    module.OpenKey = lambda *_args: Key()
    module.QueryValueEx = query
    module.SetValueEx = lambda _key, name, _reserved, _type, value: values.__setitem__(name, value)
    module.DeleteValue = delete
    module.values = values
    return module


class MacAutostartTest(unittest.TestCase):
    def setUp(self) -> None:
        home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, home, True)
        for patch in (mock.patch.object(sys, "platform", "darwin"),
                      mock.patch("pathlib.Path.home", return_value=home)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_enable_writes_agent_and_disable_removes_it(self) -> None:
        self.assertFalse(autostart.is_enabled())
        autostart.set_enabled(True)
        self.assertTrue(autostart.is_enabled())
        plist = plistlib.loads(autostart.agent_path().read_bytes())
        self.assertEqual(plist["Label"], "pl.smileyy.usefulbar")
        self.assertTrue(plist["RunAtLoad"])
        self.assertEqual(plist["ProgramArguments"][-2:], ["-m", "usefulbar"])
        autostart.set_enabled(False)
        self.assertFalse(autostart.is_enabled())
        autostart.set_enabled(False)  # drugi raz bez błędu

    def test_app_bundle_is_opened(self) -> None:
        exe = "/Applications/UsefulBar.app/Contents/MacOS/UsefulBar"
        with mock.patch.object(sys, "frozen", True, create=True), mock.patch.object(sys, "executable", exe):
            self.assertEqual(autostart.command(), ["/usr/bin/open", "-a", str(Path(exe).resolve().parents[2])])

    def test_refresh_fixes_moved_app(self) -> None:
        autostart.agent_path().parent.mkdir(parents=True)
        autostart.agent_path().write_bytes(plistlib.dumps({"Label": "stary", "ProgramArguments": ["/stara/ścieżka"]}))
        autostart.refresh()
        self.assertEqual(autostart.agent_path().read_bytes(), autostart.agent_plist())

    def test_refresh_does_nothing_when_disabled(self) -> None:
        autostart.refresh()
        self.assertFalse(autostart.agent_path().exists())


class WindowsAutostartTest(unittest.TestCase):
    exe = r"C:\Users\ja\Pobrane\UsefulBar-Windows.exe"

    def setUp(self) -> None:
        self.winreg = fake_winreg()
        for patch in (mock.patch.object(sys, "platform", "win32"),
                      mock.patch.dict(sys.modules, {"winreg": self.winreg}),
                      mock.patch.object(sys, "frozen", True, create=True),
                      mock.patch.object(sys, "executable", self.exe)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_enable_writes_run_value_and_disable_removes_it(self) -> None:
        self.assertTrue(autostart.available())
        autostart.set_enabled(True)
        self.assertTrue(autostart.is_enabled())
        self.assertEqual(self.winreg.values["UsefulBar"], subprocess.list2cmdline([self.exe]))
        autostart.set_enabled(False)
        self.assertFalse(autostart.is_enabled())
        autostart.set_enabled(False)

    def test_refresh_fixes_moved_exe(self) -> None:
        self.winreg.values["UsefulBar"] = r'"C:\stary\UsefulBar-Windows.exe"'
        autostart.refresh()
        self.assertIn(self.exe, self.winreg.values["UsefulBar"])

    def test_not_available_from_source(self) -> None:
        with mock.patch.object(sys, "frozen", False):
            self.assertFalse(autostart.available())


if __name__ == "__main__":
    unittest.main()
