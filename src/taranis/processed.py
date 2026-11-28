"""Carga de los datos procesados publicados (data/processed), sin requerir el kit privado."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .data import FinanceData, QUARTERS

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"


class MissingDataError(FileNotFoundError):
    pass


def _csv(name: str, base: Path) -> pd.DataFrame:
    p = base / name
    if not p.exists():
        raise MissingDataError(f"Falta {p}. Ejecuta scripts/build_data.py con el kit oficial.")
    return pd.read_csv(p)


def load_finance_processed(base: Path | None = None) -> FinanceData:
    base = base or PROCESSED
    pl = _csv("pl_wide.csv", base).set_index("key")
    var_cols = {}
    for p in QUARTERS + ["anual"]:
        b, a = pl[f"{p}_ppto"], pl[f"{p}_real"]
        var_cols[f"{p}_var"] = (a - b) / b.abs()
    pl_var = pd.DataFrame(var_cols, index=pl.index)
    products = _csv("products.csv", base).set_index("key")
    ops = _csv("operations.csv", base).set_index("key")
    return FinanceData(pl=pl, pl_excel_var=pl_var, products=products, operations=ops, source=base)


def load_table(name: str, base: Path | None = None) -> pd.DataFrame:
    return _csv(name, base or PROCESSED)


def load_json(name: str, base: Path | None = None) -> dict:
    p = (base or PROCESSED) / name
    if not p.exists():
        raise MissingDataError(f"Falta {p}.")
    return json.loads(p.read_text(encoding="utf-8"))
