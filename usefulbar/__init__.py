"""UsefulBar – pasek szybkich akcji (jak Spotlight / Raycast) dla Windows i macOS."""

try:  # plik dopisuje packaging/build.py na podstawie tagu wersji
    from ._build_version import VERSION as __version__
except ImportError:
    __version__ = "1.1.0"

REPO = "UsefulBar"  # github.com/SmileyyPK/<REPO>: stąd sprawdzanie aktualizacji
APP_NAME = "UsefulBar"  # nazwa plików w Releases
