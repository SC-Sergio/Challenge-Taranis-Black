import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from taranis.data import FIN_FILE, kit_dir  # noqa: E402

KIT_AVAILABLE = (kit_dir() / FIN_FILE).exists()
requires_kit = pytest.mark.skipif(not KIT_AVAILABLE, reason="Kit oficial privado no disponible (private/source/kit)")


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def fd():
    """Datos financieros: desde el kit si existe; si no, desde data/processed."""
    if KIT_AVAILABLE:
        from taranis.data import load_finance
        return load_finance()
    from taranis.processed import load_finance_processed
    return load_finance_processed()
