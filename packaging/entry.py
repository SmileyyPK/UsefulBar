"""Punkt startowy wersji do pobrania (PyInstaller)."""
import os
import sys

if os.environ.get("SMOKE_TEST"):  # CI: czy spakowana aplikacja ma wszystkie moduły
    from usefulbar.selftest import selftest

    sys.exit(selftest())

from usefulbar.app import main

sys.exit(main())
