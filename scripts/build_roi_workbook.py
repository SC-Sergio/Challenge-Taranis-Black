"""Genera docs/ruta-0/priorizacion-roi/Modelo_ROI_Taranis_Black.xlsx con FÓRMULAS vivas y supuestos editables.

La hoja reproduce el modelo de src/taranis/roi.py. tests/test_roi_workbook.py verifica que las fórmulas,
recalculadas con un evaluador independiente, coinciden con el cálculo en Python.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

from taranis import roi as R  # noqa: E402

OUT = ROOT / "docs" / "ruta-0" / "priorizacion-roi" / "Modelo_ROI_Taranis_Black.xlsx"
HEAD = PatternFill("solid", fgColor="12495A")
INPUT = PatternFill("solid", fgColor="FFF4D6")
CALC = PatternFill("solid", fgColor="E6F4F5")
WHITE = Font(color="FFFFFF", bold=True)
B = Font(bold=True)
thin = Side(style="thin", color="D0D6DA")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
USD = '"USD" #,##0;[Red]-"USD" #,##0'
PCT = "0.0%"

POOLS = list(R.LOSS_POOLS)


def main() -> None:
    rates = json.loads((ROOT / "data" / "processed" / "cost_rates.json").read_text(encoding="utf-8"))
    inis = R.default_initiatives(rates["costo_hora_finanzas"], rates["costo_hora_comercial"], rates["comercial_n"])
    wb = Workbook()

    # ------------------------------------------------------------ Hoja Léeme
    ws = wb.active
    ws.title = "Leeme"
    lines = [
        ("Modelo de ROI — Taranis Black (empresa ficticia, ONE AI for Business G11)", B),
        ("Celdas amarillas = supuestos editables. Celdas celestes = fórmulas. Moneda: USD.", None),
        ("ROI (%) = (Beneficios totales − Costos totales) / Costos totales × 100", None),
        ("Beneficio neto = Beneficios totales − Costos totales", None),
        ("Período de recuperación (meses) = (Inversión inicial + capacitación) / flujo neto mensual con adopción plena", None),
        ("Beneficio monetario = bolsa de pérdida × captura × adopción × (meses en operación / 12); pedidos cancelados × margen de contribución.", None),
        ("El valor de capacidad liberada (horas × costo hora) NO es ahorro de caja y no entra en el ROI principal.", None),
        ("Las bolsas de pérdida provienen de la hoja Cuellos_de_botella_y_costos del kit; cada una se asigna a una sola iniciativa.", None),
        ("Todos los parámetros que no provienen del kit son supuestos académicos y deben validarse con datos reales.", None),
    ]
    for i, (t, f) in enumerate(lines, 1):
        ws.cell(i, 1, t).font = f or Font()
    ws.column_dimensions["A"].width = 130

    # ------------------------------------------------------------ Hoja Supuestos globales
    g = wb.create_sheet("Supuestos")
    g["A1"], g["B1"], g["C1"] = "Parámetro", "Valor", "Fuente / tipo"
    for c in "ABC":
        g[f"{c}1"].fill, g[f"{c}1"].font = HEAD, WHITE
    rows = [("Margen de contribución sobre ventas perdidas", R.CONTRIBUTION_MARGIN, "Supuesto: utilidad bruta / ingresos brutos reales (38,0 %)", PCT)]
    for k, v in R.LOSS_POOLS.items():
        rows.append((f"Bolsa: {k}", v["usd"], v["fuente"], USD))
    rows += [("Costo hora finanzas", rates["costo_hora_finanzas"], "Salario promedio agregado / 176 h (kit RR. HH.)", '"USD" #,##0.00'),
             ("Costo hora comercial", rates["costo_hora_comercial"], "Salario promedio agregado / 176 h (kit RR. HH.)", '"USD" #,##0.00')]
    for i, (a, b, c, fmt) in enumerate(rows, 2):
        g.cell(i, 1, a)
        cell = g.cell(i, 2, b)
        cell.fill, cell.number_format = INPUT, fmt
        g.cell(i, 3, c)
    g.column_dimensions["A"].width = 46
    g.column_dimensions["B"].width = 18
    g.column_dimensions["C"].width = 80
    pool_ref = {k: f"Supuestos!$B${3 + i}" for i, k in enumerate(POOLS)}
    margin_ref = "Supuestos!$B$2"

    # ------------------------------------------------------------ Hoja ROI (una columna por iniciativa×escenario)
    ws = wb.create_sheet("ROI")
    labels = ["Iniciativa", "Escenario", "Inversión inicial", "Costo recurrente anual", "Capacitación", "Adopción",
              "Meses en operación (año 1)", "Horas ahorradas anuales (adopción plena)", "Costo hora"]
    labels += [f"Captura: {p}" for p in POOLS]
    labels += ["— Cálculos —"]
    labels += [f"Beneficio año 1: {p}" for p in POOLS]
    labels += ["Beneficio monetario año 1", "Costo recurrente año 1", "Costos totales año 1", "Beneficio neto año 1",
               "ROI año 1 (%)", "Beneficio monetario anual pleno", "Flujo neto mensual pleno", "Período de recuperación (meses)",
               "Horas liberadas año 1", "Valor de capacidad liberada (no caja)", "ROI ampliado con capacidad (%)"]
    ws.cell(1, 1, "Concepto").fill = HEAD
    ws.cell(1, 1).font = WHITE
    for i, lab in enumerate(labels, 2):
        ws.cell(i, 1, lab).border = BOX
    row = {lab: i for i, lab in enumerate(labels, 2)}
    col = 2
    for ini in inis:
        for s in ini.escenarios:
            L = get_column_letter(col)
            ws.cell(1, col, f"{ini.codigo} · {s.nombre}").fill = HEAD
            ws.cell(1, col).font = WHITE
            vals = {"Iniciativa": ini.codigo, "Escenario": s.nombre, "Inversión inicial": s.inversion_inicial,
                    "Costo recurrente anual": s.costo_recurrente_anual, "Capacitación": s.capacitacion,
                    "Adopción": s.adopcion, "Meses en operación (año 1)": s.meses_operacion_anio1,
                    "Horas ahorradas anuales (adopción plena)": round(s.horas_ahorradas_anuales, 2)}
            for k, v in vals.items():
                c = ws.cell(row[k], col, v)
                if k not in ("Iniciativa", "Escenario"):
                    c.fill = INPUT
                c.number_format = PCT if k == "Adopción" else (USD if k in ("Inversión inicial", "Costo recurrente anual", "Capacitación") else "#,##0.##")
            hour_ref = "Supuestos!$B$" + str(3 + len(POOLS) + (0 if ini.codigo != "IA-3" else 1))
            ws.cell(row["Costo hora"], col, f"={hour_ref}").number_format = '"USD" #,##0.00'
            for p in POOLS:
                c = ws.cell(row[f"Captura: {p}"], col, s.captura.get(p, 0))
                c.fill, c.number_format = INPUT, PCT
            r = lambda k: f"{L}{row[k]}"  # noqa: E731
            for p in POOLS:
                mult = f"*{margin_ref}" if R.LOSS_POOLS[p]["tipo"] == "ingreso" else ""
                f = f"={pool_ref[p]}*{r('Captura: ' + p)}{mult}*{r('Adopción')}*{r('Meses en operación (año 1)')}/12"
                c = ws.cell(row[f"Beneficio año 1: {p}"], col, f)
                c.fill, c.number_format = CALC, USD
            first, last = row[f"Beneficio año 1: {POOLS[0]}"], row[f"Beneficio año 1: {POOLS[-1]}"]
            formulas = {
                "Beneficio monetario año 1": f"=SUM({L}{first}:{L}{last})",
                "Costo recurrente año 1": f"={r('Costo recurrente anual')}*{r('Meses en operación (año 1)')}/12",
                "Costos totales año 1": f"={r('Inversión inicial')}+{r('Capacitación')}+{r('Costo recurrente año 1')}",
                "Beneficio neto año 1": f"={r('Beneficio monetario año 1')}-{r('Costos totales año 1')}",
                "ROI año 1 (%)": f"=IF({r('Costos totales año 1')}=0,\"n/d\",{r('Beneficio neto año 1')}/{r('Costos totales año 1')})",
                "Beneficio monetario anual pleno": f"=IF({r('Meses en operación (año 1)')}=0,0,{r('Beneficio monetario año 1')}*12/{r('Meses en operación (año 1)')})",
                "Flujo neto mensual pleno": f"=({r('Beneficio monetario anual pleno')}-{r('Costo recurrente anual')})/12",
                "Período de recuperación (meses)": f"=IF({r('Flujo neto mensual pleno')}>0,({r('Inversión inicial')}+{r('Capacitación')})/{r('Flujo neto mensual pleno')},\"No se recupera con beneficios monetarios\")",
                "Horas liberadas año 1": f"={r('Horas ahorradas anuales (adopción plena)')}*{r('Adopción')}*{r('Meses en operación (año 1)')}/12",
                "Valor de capacidad liberada (no caja)": f"={r('Horas liberadas año 1')}*{r('Costo hora')}",
                "ROI ampliado con capacidad (%)": f"=IF({r('Costos totales año 1')}=0,\"n/d\",({r('Beneficio monetario año 1')}+{r('Valor de capacidad liberada (no caja)')}-{r('Costos totales año 1')})/{r('Costos totales año 1')})",
            }
            for k, f in formulas.items():
                c = ws.cell(row[k], col, f)
                c.fill = CALC
                c.number_format = PCT if "(%)" in k else ("#,##0.0" if k in ("Período de recuperación (meses)", "Horas liberadas año 1") else USD)
            ws.column_dimensions[L].width = 22
            col += 1
    ws.column_dimensions["A"].width = 46
    ws.freeze_panes = "B2"
    for rr in ws.iter_rows(min_row=1, max_row=ws.max_row):
        for c in rr:
            c.alignment = Alignment(vertical="center", wrap_text=True)

    # ------------------------------------------------------------ Hoja Priorización
    p = wb.create_sheet("Priorizacion")
    p["A1"] = "Criterio"
    p["B1"] = "Peso"
    codes = list(R.SCORES)
    for j, code in enumerate(codes):
        p.cell(1, 3 + j, code)
    for c in range(1, 3 + len(codes)):
        p.cell(1, c).fill, p.cell(1, c).font = HEAD, WHITE
    rr = 2
    blocks = {}
    for kind, crit in (("impacto", R.IMPACT_CRITERIA), ("esfuerzo", R.EFFORT_CRITERIA)):
        p.cell(rr, 1, kind.upper()).font = B
        rr += 1
        start = rr
        for name, w in crit.items():
            p.cell(rr, 1, name)
            p.cell(rr, 2, w).fill = INPUT
            p.cell(rr, 2).number_format = "0%"
            for j, code in enumerate(codes):
                p.cell(rr, 3 + j, R.SCORES[code][kind][name]).fill = INPUT
            rr += 1
        end = rr - 1
        p.cell(rr, 1, f"Puntaje ponderado de {kind}").font = B
        for j in range(len(codes)):
            L = get_column_letter(3 + j)
            c = p.cell(rr, 3 + j, f"=SUMPRODUCT($B${start}:$B${end},{L}{start}:{L}{end})")
            c.fill, c.number_format = CALC, "0.00"
        blocks[kind] = rr
        rr += 2
    p.cell(rr, 1, "Índice de prioridad (impacto − esfuerzo)").font = B
    for j in range(len(codes)):
        L = get_column_letter(3 + j)
        c = p.cell(rr, 3 + j, f"={L}{blocks['impacto']}-{L}{blocks['esfuerzo']}")
        c.fill, c.number_format = CALC, "0.00"
    p.column_dimensions["A"].width = 44
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print("✓", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
