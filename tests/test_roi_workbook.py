"""Recalcula las fórmulas de la hoja Excel con un motor independiente (biblioteca `formulas`)
y compara con el modelo en Python."""
import json

import pandas as pd
import pytest

formulas = pytest.importorskip("formulas")

XLSX = "docs/ruta-0/priorizacion-roi/Modelo_ROI_Taranis_Black.xlsx"


@pytest.fixture(scope="module")
def solved(root):
    xl = formulas.ExcelModel().loads(str(root / XLSX)).finish()
    sol = xl.calculate()
    out = {}
    for k, v in sol.items():
        key = str(k).upper()
        if "!" in key:
            sheet, cell = key.rsplit("!", 1)
            out[(sheet.split("]")[-1].strip("'"), cell)] = v.value[0, 0] if hasattr(v, "value") else v
    return out


def _label_rows(root):
    from openpyxl import load_workbook
    ws = load_workbook(root / XLSX)["ROI"]
    rows = {ws.cell(r, 1).value: r for r in range(1, ws.max_row + 1)}
    cols = {ws.cell(1, c).value: c for c in range(2, ws.max_column + 1)}
    return rows, cols


def test_workbook_matches_python(root, solved):
    from openpyxl.utils import get_column_letter
    rows, cols = _label_rows(root)
    py = pd.read_csv(root / "data/processed/roi.csv")
    checked = 0
    for _, r in py.iterrows():
        col = get_column_letter(cols[f"{r['codigo']} · {r['escenario']}"])
        for label, field, scale in [("Beneficio monetario año 1", "beneficio_monetario_anio1", 1),
                                    ("Costos totales año 1", "costos_totales_anio1", 1),
                                    ("Beneficio neto año 1", "beneficio_neto_anio1", 1),
                                    ("ROI año 1 (%)", "roi_anio1_pct", 100),
                                    ("Valor de capacidad liberada (no caja)", "valor_capacidad_liberada", 1)]:
            v = solved[("ROI", f"{col}{rows[label]}")]
            assert float(v) * scale == pytest.approx(r[field], rel=1e-6, abs=0.01), (r["codigo"], r["escenario"], label)
            checked += 1
    assert checked == 45


def test_prioritization_sheet(root, solved):
    from openpyxl import load_workbook
    ws = load_workbook(root / XLSX)["Priorizacion"]
    idx_row = [r for r in range(1, ws.max_row + 1) if str(ws.cell(r, 1).value).startswith("Índice")][0]
    vals = {ws.cell(1, c).value: float(solved[("PRIORIZACION", f"{chr(64 + c)}{idx_row}")]) for c in range(3, 6)}
    prio = pd.read_csv(root / "data/processed/prioritization.csv").set_index("codigo")["indice_prioridad"]
    for code, v in vals.items():
        assert v == pytest.approx(prio[code], abs=0.01)
