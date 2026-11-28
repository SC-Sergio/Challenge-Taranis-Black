"""Lectura y validación de esquema del archivo 05_Finanzas_Presupuesto_vs_Real.xlsx.

El archivo original NO se modifica. Se lee en modo solo lectura y se transforma a tablas
"tidy" con claves estables para el análisis.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_KIT_DIR = ROOT / "private" / "source" / "kit"
FIN_FILE = "05_Finanzas_Presupuesto_vs_Real.xlsx"
QUARTERS = ["T1", "T2", "T3", "T4"]

SHEETS = ["Resultados_trimestrales", "Ingresos_por_producto", "Cuellos_de_botella_y_costos"]

# (clave, fila Excel, palabra clave esperada en la etiqueta, tipo, etiqueta en español normalizado)
PL_LINES = [
    ("ing_b2b", 3, "B2B", "ingreso", "Ingresos canal B2B corporativo"),
    ("ing_d2c", 4, "D2C", "ingreso", "Ingresos canal D2C / e-commerce"),
    ("ing_bruto", 5, "TOTAL DE INGRESOS", "subtotal", "Ingresos brutos totales"),
    ("impuestos", 7, "Impuestos", "deduccion", "Impuestos sobre ventas (ICMS, PIS, COFINS)"),
    ("cancelaciones", 8, "Cancelaciones", "deduccion", "Cancelaciones y descartes por retraso logístico"),
    ("ing_neto", 9, "NETOS", "subtotal", "Ingresos operativos netos"),
    ("cmv_mp", 11, "Materia prima", "costo", "Materia prima y componentes"),
    ("cmv_mo", 12, "Mano de Obra", "costo", "Mano de obra fabril y montaje directo"),
    ("lucro_bruto", 13, "LUCRO BRUTO", "subtotal", "Utilidad bruta operacional"),
    ("gx_comercial", 15, "comerciales", "gasto", "Gastos comerciales (comisiones y SDR)"),
    ("gx_fletes", 16, "Fretes", "gasto", "Fletes y logística de entrega (CD)"),
    ("gx_reentregas", 17, "Reentregas", "gasto", "Reentregas y multas por divergencia de pedido"),
    ("gx_admin", 18, "administrativos", "gasto", "Gastos administrativos y sistemas heredados"),
    ("gx_pdd", 19, "Provisi", "gasto", "Provisión para deudores dudosos (morosidad B2B)"),
    ("gx_marketing", 20, "Marketing", "gasto", "Marketing institucional y generación de demanda"),
    ("ebitda", 21, "EBITDA", "subtotal", "EBITDA"),
    ("gx_financieros", 22, "financieros", "financiero", "Gastos financieros netos e intereses"),
    ("ir_csll", 23, "IRPJ", "impuesto_renta", "IRPJ y CSLL provisionados"),
    ("lucro_liquido", 24, "LUCRO L", "subtotal", "Resultado líquido del ejercicio"),
]

# Definición de subtotales: clave -> lista de componentes (los costos ya vienen con signo negativo)
SUBTOTALS = {
    "ing_bruto": ["ing_b2b", "ing_d2c"],
    "ing_neto": ["ing_bruto", "impuestos", "cancelaciones"],
    "lucro_bruto": ["ing_neto", "cmv_mp", "cmv_mo"],
    "ebitda": ["lucro_bruto", "gx_comercial", "gx_fletes", "gx_reentregas", "gx_admin", "gx_pdd", "gx_marketing"],
    "lucro_liquido": ["ebitda", "gx_financieros", "ir_csll"],
}

PRODUCT_KEYS = [
    ("ergopro", "ErgoPro"),
    ("smartdesk", "SmartDesk"),
    ("silence", "Silence"),
    ("accesorios", "Accesorios"),
    ("total", "TOTAL"),
]


class SchemaError(ValueError):
    """El archivo no tiene la estructura esperada."""


@dataclass
class FinanceData:
    pl: pd.DataFrame            # una fila por línea; columnas T1_ppto, T1_real, ..., anual_ppto, anual_real (valores del Excel)
    pl_excel_var: pd.DataFrame  # variaciones % tal como vienen en el Excel
    products: pd.DataFrame
    operations: pd.DataFrame
    source: Path


def kit_dir() -> Path:
    return Path(os.environ.get("TARANIS_KIT_DIR", DEFAULT_KIT_DIR))


def _num(v) -> float:
    if v is None or (isinstance(v, str) and not v.strip()):
        return float("nan")
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("%", "")
    try:
        return float(s)
    except ValueError:
        return float("nan")


def _pct_text(v) -> float:
    """'48.5%' -> 0.485 ; 0.015 -> 0.015."""
    if isinstance(v, str) and v.strip().endswith("%"):
        return float(v.strip().rstrip("%")) / 100.0
    return _num(v)


def parse_number_unit(text: str) -> float:
    """Extrae el primer número de un texto como '7 días laborables' o '< 0.5 % de las NF-e'.

    Reconoce separadores de miles con punto (USD 1.250.000) y decimales con punto (2.8%).
    """
    if text is None:
        return float("nan")
    s = str(text)
    m = re.search(r"USD\s*([\d.]+)", s)
    if m:
        return float(m.group(1).replace(".", ""))
    m = re.search(r"[-+]?\d+(?:[.,]\d+)?", s)
    if not m:
        return float("nan")
    return float(m.group(0).replace(",", "."))


def load_finance(path: str | Path | None = None) -> FinanceData:
    path = Path(path) if path else kit_dir() / FIN_FILE
    if not path.exists():
        raise FileNotFoundError(
            f"No se encontró {path}. Copia el kit oficial en private/source/kit o define TARANIS_KIT_DIR."
        )
    wb = load_workbook(path, read_only=True, data_only=False)
    missing = [s for s in SHEETS if s not in wb.sheetnames]
    if missing:
        raise SchemaError(f"Faltan hojas: {missing}")

    # --- Hoja 1: estado de resultados
    ws = wb["Resultados_trimestrales"]
    rows = {i + 1: list(r) for i, r in enumerate(ws.iter_rows(values_only=True))}
    header = rows[1]
    expected_header = ["T1 Presupuestado", "T1 Real", "Var T1", "T2 Presupuestado", "T2 Real", "Var T2",
                       "T3 Presupuestado", "T3 Real", "Var T3", "T4 Presupuestado", "T4 Real", "Var T4",
                       "TOTAL ANUAL PRESUPUESTO", "TOTAL ANUAL REALIZADO", "VAR ANUAL"]
    for exp, got in zip(expected_header, header[1:16]):
        if got is None or exp.lower() not in str(got).lower():
            raise SchemaError(f"Encabezado inesperado: se esperaba '{exp}' y se encontró '{got}'")

    recs, vrecs = [], []
    for key, row, kw, kind, label in PL_LINES:
        r = rows.get(row)
        if r is None or r[0] is None or kw.lower() not in str(r[0]).lower():
            raise SchemaError(f"Fila {row}: se esperaba una etiqueta con '{kw}', se encontró '{r[0] if r else None}'")
        rec = {"key": key, "fila_excel": row, "etiqueta_original": str(r[0]).strip(), "etiqueta": label, "tipo": kind}
        vrec = {"key": key}
        for qi, q in enumerate(QUARTERS):
            b, a, v = r[1 + qi * 3], r[2 + qi * 3], r[3 + qi * 3]
            rec[f"{q}_ppto"], rec[f"{q}_real"] = _num(b), _num(a)
            vrec[f"{q}_var"] = _num(v)
        rec["anual_ppto"], rec["anual_real"] = _num(r[13]), _num(r[14])
        vrec["anual_var"] = _num(r[15])
        recs.append(rec)
        vrecs.append(vrec)
    pl = pd.DataFrame(recs).set_index("key")
    pl_var = pd.DataFrame(vrecs).set_index("key")

    # --- Hoja 2: ingresos por producto
    ws2 = wb["Ingresos_por_producto"]
    prow = list(ws2.iter_rows(values_only=True))
    if len(prow) < 6 or "producto" not in str(prow[0][0]).lower():
        raise SchemaError("Hoja Ingresos_por_producto con estructura inesperada")
    precs = []
    for (key, kw), r in zip(PRODUCT_KEYS, prow[1:6]):
        if kw.lower() not in str(r[0]).lower():
            raise SchemaError(f"Producto inesperado: {r[0]} (se esperaba {kw})")
        precs.append({
            "key": key, "producto": str(r[0]).strip(),
            "participacion_declarada": _pct_text(r[1]),
            "ppto_anual": _num(r[2]), "real_anual": _num(r[3]),
            "var_usd_excel": _num(r[4]), "var_pct_excel": _num(r[5]),
            "margen_bruto_declarado": _pct_text(r[6]),
            "cuello_botella": str(r[7]).strip() if r[7] else "",
        })
    products = pd.DataFrame(precs).set_index("key")

    # --- Hoja 3: cuellos de botella
    ws3 = wb["Cuellos_de_botella_y_costos"]
    orows = list(ws3.iter_rows(values_only=True))
    okeys = ["cierre_contable", "homologacion_credito", "fletes_emergencia", "divergencia_facturacion", "morosidad_90"]
    units = ["días hábiles", "horas", "% de la facturación", "% de las NF-e", "% de la receta"]
    orecs = []
    for key, unit, r in zip(okeys, units, orows[1:6]):
        orecs.append({
            "key": key, "metrica": str(r[0]).strip(), "meta_texto": str(r[1]).strip(),
            "actual_texto": str(r[2]).strip(), "desviacion_texto": str(r[3]).strip(),
            "impacto_texto": str(r[4]).strip(), "causa_raiz": str(r[5]).strip(),
            "meta": parse_number_unit(r[1]), "actual": parse_number_unit(r[2]),
            "impacto_anual_usd": parse_number_unit(r[4]), "unidad": unit,
        })
    operations = pd.DataFrame(orecs).set_index("key")
    wb.close()
    return FinanceData(pl=pl, pl_excel_var=pl_var, products=products, operations=operations, source=path)


def count_formulas(path: str | Path | None = None) -> dict[str, int]:
    """Cuenta celdas con fórmulas en cada hoja (para el informe de calidad)."""
    path = Path(path) if path else kit_dir() / FIN_FILE
    wb = load_workbook(path, read_only=True, data_only=False)
    out = {}
    for ws in wb.worksheets:
        n = 0
        for row in ws.iter_rows(values_only=True):
            n += sum(1 for v in row if isinstance(v, str) and v.startswith("="))
        out[ws.title] = n
    wb.close()
    return out
