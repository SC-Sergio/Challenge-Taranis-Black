"""Completa la plantilla oficial de la Ruta 4 (DOCX) y genera el informe para importar a Google Docs.

- NO modifica la plantilla original (se lee desde private/source y se guarda una copia nueva).
- El informe con datos personales se guarda en private/entrega (excluido del repositorio).
- Uso: .venv\\Scripts\\python scripts\\build_report.py [--email correo] [--video URL]
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402
from docx import Document  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm, Pt, RGBColor  # noqa: E402

from taranis import content as C  # noqa: E402

TEMPLATE = ROOT / "private" / "source" / "Plantilla_Ruta_4_finanzas_ES.docx"
OUT_DIR = ROOT / "private" / "entrega"
STUDENT_FILE = OUT_DIR / "datos_estudiante.json"  # privado: {"nombre": "...", "correo": "...", "cohorte": "..."}
REPO = "https://github.com/SC-Sergio/Challenge-Taranis-Black"
BLOB = REPO + "/blob/main/"
FIG = ROOT / "assets" / "figures"
CAP = ROOT / "evidencias" / "capturas"
DATA = ROOT / "data" / "processed"

INK = RGBColor(0x1F, 0x2A, 0x33)
MUTED = RGBColor(0x55, 0x60, 0x68)
HEAD_FILL = "12495A"
SUB_FILL = "E6F4F5"
BODY_PT = 9


# ============================================================ utilidades de formato
def usd(v: float) -> str:
    s = f"{abs(v):,.0f}".replace(",", ".")
    return ("−" if v < 0 else "") + "USD " + s


def usd_m(v: float, d: int = 2) -> str:
    return ("−" if v < 0 else "") + f"USD {abs(v) / 1e6:.{d}f} M".replace(".", ",")


def pct(v: float, d: int = 1, sign: bool = True) -> str:
    s = f"{v * 100:+.{d}f}" if sign else f"{v * 100:.{d}f}"
    return s.replace(".", ",").replace("-", "−") + " %"


def shade(cell, fill: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def borders(table, color: str = "C9D2D8", size: int = 4) -> None:
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(size))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        b.append(e)
    tblPr.append(b)


def clear_cell(cell) -> None:
    for p in cell.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p = cell.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    for child in list(p._p):
        if child.tag in (qn("w:hyperlink"),):
            p._p.remove(child)


def _fmt_run(run, size=BODY_PT, bold=False, italic=False, color=INK):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def add_rich(paragraph, text: str, size=BODY_PT, color=INK) -> None:
    """Texto con **negritas** simples."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if part:
            _fmt_run(paragraph.add_run(part), size=size, bold=(i % 2 == 1), color=color)


def para(cell, text: str = "", size=BODY_PT, first=False, bullet=False, color=INK, space_after=2, align=None):
    p = cell.paragraphs[0] if first else cell.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    if align:
        p.alignment = align
    if bullet:
        p.paragraph_format.left_indent = Cm(0.35)
        p.paragraph_format.first_line_indent = Cm(-0.3)
        text = "• " + text
    add_rich(p, text, size=size, color=color)
    return p


def add_hyperlink(paragraph, url: str, text: str, size=BODY_PT) -> None:
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    c = OxmlElement("w:color")
    c.set(qn("w:val"), "0B6E78")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    rPr.extend([c, u, sz])
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    h.append(r)
    paragraph._p.append(h)


def link_para(cell, label: str, url: str, text: str, size=8.5):
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    if label:
        _fmt_run(p.add_run(label), size=size, color=MUTED)
    add_hyperlink(p, url, text, size)
    return p


def picture(cell, path: Path, width_cm: float, caption: str | None = None):
    width_cm = min(width_cm, CONTENT_W - 0.3)
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    if caption:
        para(cell, caption, size=7.5, color=MUTED, align=WD_ALIGN_PARAGRAPH.CENTER)


CONTENT_W = 12.1  # ancho útil (cm) de la columna de contenido tras ajustar la plantilla


def set_col_widths(table, widths_cm: list[float]) -> None:
    """Ajusta tblGrid, tcW y diseño fijo para que Word y Google Docs respeten los anchos."""
    tbl = table._tbl
    tblPr = tbl.tblPr
    for old in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(int(sum(widths_cm) * 567)))
    tw.set(qn("w:type"), "dxa")
    tblPr.append(tw)
    grid = tbl.tblGrid
    cols = grid.findall(qn("w:gridCol"))
    for gc, w in zip(cols, widths_cm):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in table.rows:
        tcs = row._tr.findall(qn("w:tc"))
        ci = 0
        for tc in tcs:
            tcPr = tc.get_or_add_tcPr()
            span = tcPr.find(qn("w:gridSpan"))
            n = int(span.get(qn("w:val"))) if span is not None else 1
            w = sum(widths_cm[ci:ci + n])
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcw = OxmlElement("w:tcW")
            tcw.set(qn("w:w"), str(int(w * 567)))
            tcw.set(qn("w:type"), "dxa")
            tcPr.insert(0, tcw)
            ci += n


def nested_table(cell, header: list[str], rows: list[list[str]], widths_cm: list[float] | None = None, size=7.8):
    widths_cm = widths_cm or [CONTENT_W / len(header)] * len(header)
    scale = min(1.0, (CONTENT_W - 0.2) / sum(widths_cm))
    widths_cm = [w * scale for w in widths_cm]
    t = cell.add_table(rows=1 + len(rows), cols=len(header))
    borders(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        c = t.rows[0].cells[j]
        shade(c, HEAD_FILL)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        _fmt_run(p.add_run(h), size=size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    for i, row in enumerate(rows, 1):
        for j, val in enumerate(row):
            c = t.rows[i].cells[j]
            if i % 2 == 0:
                shade(c, "F4F7F8")
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            add_rich(p, str(val), size=size)
    # repetir encabezado y evitar filas partidas
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    for r in t.rows:
        cs = OxmlElement("w:cantSplit")
        cs.set(qn("w:val"), "true")
        r._tr.get_or_add_trPr().append(cs)
    set_col_widths(t, widths_cm)
    cell.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def fill(cell, builder) -> None:
    clear_cell(cell)
    builder(cell)
    # elimina un párrafo vacío final si existe
    ps = cell.paragraphs
    if len(ps) > 1 and not ps[-1].text.strip() and not ps[-1]._p.xpath(".//w:drawing"):
        ps[-1]._p.getparent().remove(ps[-1]._p)


# ============================================================ datos
def load():
    pl = pd.read_csv(DATA / "pl_wide.csv").set_index("key")
    return {
        "pl": pl, "ops": pd.read_csv(DATA / "operations.csv").set_index("key"),
        "an": pd.read_csv(DATA / "anomalies.csv"), "proj": pd.read_csv(DATA / "projection.csv"),
        "roi": pd.read_csv(DATA / "roi.csv"), "prio": pd.read_csv(DATA / "prioritization.csv"),
        "summary": json.loads((DATA / "summary.json").read_text(encoding="utf-8")),
        "scen": json.loads((DATA / "projection_assumptions.json").read_text(encoding="utf-8")),
        "sens": pd.read_csv(DATA / "sensitivity.csv"),
    }


# ============================================================ contenido de cada sección
def executive_summary(D) -> list[str]:
    pl, roi = D["pl"], D["roi"]
    b = roi[(roi.codigo == "IA-1") & (roi.escenario == "Base")].iloc[0]
    return [
        "**Para:** Directora ejecutiva · **Asunto:** diagnóstico y plan de IA para Finanzas y Operaciones",
        f"Cerramos el año con ingresos brutos de {usd_m(pl.loc['ing_bruto', 'anual_real'], 1)}, casi en línea con el presupuesto (−0,2 %).",
        f"Sin embargo, el EBITDA fue de {usd_m(pl.loc['ebitda', 'anual_real'])}: 41 % menos de lo previsto. La brecha es operativa, no comercial.",
        "Fletes, cancelaciones, morosidad y reentregas restaron USD 3,2 M y empeoraron en cada trimestre.",
        "Causa común: pedidos en PDF por correo, 40 minutos de revisión manual y datos copiados a mano",
        "entre tres planillas y un ERP sin API; además, el crédito tarda 48 h (meta: 4 h) y lo aprueba una sola persona.",
        "Resultado: más de 5 días hábiles de la firma al despacho (meta: 24 h) y un cierre contable de 7 días (meta: 2).",
        "Recomiendo tres iniciativas, en este orden: (1) procesamiento inteligente de pedidos y crédito,",
        "(2) un copiloto comercial que valide propuestas en origen y (3) conciliación asistida con alertas de anomalías.",
        "El primer paso no requiere IA: matriz de aprobación por monto y riesgo, formulario estándar y SLA de 4 horas.",
        f"En el escenario base, la iniciativa 1 reduciría pérdidas en ≈ {usd(round(b['beneficio_monetario_anio1'], -3))} el primer año (ROI {b['roi_anio1_pct']:.0f} %).",
        "Son estimaciones con supuestos explícitos; un piloto validará las cifras antes de ampliar la inversión.",
        "Crédito, facturación y mensajes a clientes seguirán decididos por personas, bajo una política de IA y un comité.",
        "Propongo un piloto de 90 días en una línea de producto, con métricas de ciclo, errores y adopción semanales.",
    ]


def build(args) -> Path:
    D = load()
    doc = Document(str(TEMPLATE))
    student = json.loads(STUDENT_FILE.read_text(encoding="utf-8")) if STUDENT_FILE.exists() else {}
    nombre = student.get("nombre", "[COMPLETAR: nombre completo]")
    out = OUT_DIR / ("Reto_Taranis_Black_Ruta4_" + "_".join(nombre.split()) + ".docx")
    T = doc.tables
    names = {c["codigo"]: c["nombre"] for c in C.CANVASES}
    for idx in (10, 11, 12, 14, 15):
        set_col_widths(T[idx], [3.6, CONTENT_W + 0.3])

    # ---------------- identificación
    idt = T[2]
    fill(idt.rows[0].cells[1], lambda c: para(c, nombre, first=True, size=10))
    email = args.email or student.get("correo") or "[COMPLETAR: correo registrado en Alura]"
    fill(idt.rows[1].cells[1], lambda c: para(c, email, first=True, size=10))
    fill(idt.rows[2].cells[1], lambda c: para(c, student.get("cohorte", args.cohort), first=True, size=10))
    # ruta elegida: marcar Ruta 4
    for p in T[3].rows[0].cells[0].paragraphs:
        if p.text.strip().startswith("[ ]  Ruta 4"):
            p.runs[0].text = p.runs[0].text.replace("[ ]", "[X]")
            p.runs[0].font.bold = True

    # ---------------- resumen ejecutivo (14 filas de la plantilla, máximo 15 líneas)
    lines = executive_summary(D)
    for row, line in zip(T[7].rows, lines):
        fill(row.cells[0], lambda c, line=line: para(c, line, first=True, size=9, space_after=0))

    # ---------------- Ruta 0 · Etapa 1
    t = T[10]

    def casos(c):
        para(c, "Tres casos de uso validados contra el kit (alcance ajustado a la Ruta 4; IA-3 conecta con Ventas porque las propuestas incompletas son una causa raíz del retraso):", first=True)
        rows = [
            ["**IA-1** Procesamiento inteligente de pedidos y precalificación crediticia",
             "Ciclo firma→despacho > 5 días hábiles; 40 min/pedido; crédito 48 h; 6,8 % de NF-e con divergencias",
             "OCR + modelo de lenguaje extraen los campos del PDF; reglas validan catálogo, precios, cliente y límite; matriz de alzada asigna aprobador; resumen del expediente para quien decide",
             "Ciclo ≤ 24 h hábiles; crédito ≤ 4 h"],
            ["**IA-2** Detección de anomalías y conciliación asistida",
             "Cierre contable de 7 días (meta 2) con conciliación manual de 3 planillas + ERP; desviaciones detectadas tarde",
             "Reglas de emparejamiento concilian lo exacto; modelo de anomalías prioriza lo atípico (fase 2, con datos transaccionales); explicación preliminar redactada por IA",
             "Cierre ≤ 4 días (mes 6); ≥ 70 % conciliación automática"],
            ["**IA-3** Copiloto comercial B2B con validación en origen",
             "> 40 % del tiempo comercial en tareas manuales (contexto del caso, no del kit de datos); propuestas incompletas que generan retrabajo en Finanzas",
             "Asistente generativo estructura notas en el CRM, verifica la propuesta contra catálogo y campos obligatorios y redacta borradores que el vendedor revisa",
             "≥ 90 % propuestas completas al primer envío"],
        ]
        nested_table(c, ["Caso", "Problema (dato del kit o del caso)", "Cómo funciona", "Indicador clave"], rows, [3.0, 3.6, 5.2, 2.6])
        link_para(c, "AI Canvas completos (20 campos por caso): ", BLOB + "docs/ruta-0/ai-canvas/AI_Canvas.md", "docs/ruta-0/ai-canvas/AI_Canvas.md")

    fill(t.rows[1].cells[1], casos)

    def tipos(c):
        rows = [
            ["IA-1", "**Generativa** (extracción y resumen) + visión/OCR", "Reglas deterministas de validación y matriz de alzada; importación controlada al ERP",
             "Los PDF tienen formatos variables (difícil para reglas fijas). No se usa IA predictiva de crédito: el kit no tiene historial de pagos por cliente para entrenarla."],
            ["IA-2", "**Aprendizaje automático no supervisado** (detección de anomalías, fase 2) + generativa para explicar; fase 1 = automatización tradicional", "Conciliación por reglas y umbrales de materialidad",
             "Emparejar registros idénticos es tradicional; encontrar atípicos entre miles de transacciones sí requiere un modelo. Con 4 trimestres agregados el modelo no se entrena: fase 1 = reglas."],
            ["IA-3", "**Generativa** (asistente de redacción y registro)", "Campos obligatorios y listas de validación",
             "Estructurar notas libres y redactar borradores es tarea de lenguaje natural."],
        ]
        para(c, "No se presentan reglas ni fórmulas como IA: cada caso separa el componente de IA del componente tradicional.", first=True)
        nested_table(c, ["Caso", "Tipo de IA", "Componente tradicional", "Justificación"], rows, [1.3, 3.6, 3.6, 5.9])

    fill(t.rows[2].cells[1], tipos)

    def hitl(c):
        para(c, "**Las tres iniciativas requieren supervisión humana (Human-in-the-Loop)**, porque afectan dinero, crédito o clientes:", first=True)
        para(c, "**IA-1:** el sistema propone y la persona decide. Ninguna factura se emite ni crédito se aprueba sin un responsable registrado; excepciones y montos sobre el umbral siempre al gerente financiero; muestreo semanal de pedidos validados.", bullet=True)
        para(c, "**IA-2:** cada alerta la revisa un analista; ningún asiento se registra ni corrige automáticamente; el controller aprueba los ajustes.", bullet=True)
        para(c, "**IA-3:** ningún mensaje sale al cliente sin que el vendedor lo revise y envíe; descuentos y plazos fuera de política requieren aprobación.", bullet=True)
        para(c, "Motivo: los errores tendrían impacto financiero o reputacional, el modelo puede equivocarse (extracción, alucinaciones) y la LGPD (art. 20) reconoce el derecho a revisar decisiones automatizadas.", color=MUTED, size=8.5)

    fill(t.rows[3].cells[1], hitl)

    # ---------------- Ruta 0 · Etapa 2
    t = T[11]
    prio = D["prio"]

    def matriz(c):
        picture(c, FIG / "r0_02_matriz_esfuerzo_impacto.png", 10.5)
        rows = [[r["codigo"], names[r["codigo"]], f"{r['impacto']:.2f}".replace(".", ","), f"{r['esfuerzo']:.2f}".replace(".", ","),
                 f"{r['indice_prioridad']:.2f}".replace(".", ","), r["cuadrante"].split(" (")[0]] for _, r in prio.iterrows()]
        nested_table(c, ["Orden", "Iniciativa", "Impacto", "Esfuerzo", "Índice", "Cuadrante"], rows, [1.4, 5.6, 1.5, 1.5, 1.4, 3.0])
        para(c, "**Escala 1–5 ponderada.** Impacto: costos 25 %, errores 20 %, clientes 20 %, tiempo 15 %, productividad 10 %, alineación 10 %. Esfuerzo: complejidad 20 %, datos 20 %, integración 20 %, costo 15 %, capacitación 10 %, riesgo 10 %, dependencias 5 %. Los puntajes son juicio experto documentado, no mediciones.")
        para(c, "**Orden: IA-1 → IA-3 → IA-2.** IA-1 ataca el cuello de botella de mayor impacto; IA-3 es de bajo esfuerzo y mejora la calidad de las propuestas que alimentan IA-1; IA-2 depende de los datos estructurados que genera IA-1.")

    fill(t.rows[1].cells[1], matriz)

    def metricas(c):
        roi = D["roi"]
        rows = []
        for code in ["IA-1", "IA-2", "IA-3"]:
            g = roi[roi.codigo == code].set_index("escenario")
            bse = g.loc["Base"]
            rows.append([code, usd(bse["costos_totales_anio1"]), usd(bse["beneficio_monetario_anio1"]), usd(bse["beneficio_neto_anio1"]),
                         f"{g.loc['Conservador', 'roi_anio1_pct']:.0f} / {bse['roi_anio1_pct']:.0f} / {g.loc['Optimista', 'roi_anio1_pct']:.0f} %".replace("-", "−"),
                         "No se recupera" if pd.isna(bse["payback_meses"]) else f"{bse['payback_meses']:.1f} meses".replace(".", ","),
                         f"{bse['horas_liberadas_anio1']:,.0f} h".replace(",", ".")])
        para(c, "**ROI del año 1 (escenario base; ROI en escenarios conservador / base / optimista):**", first=True)
        nested_table(c, ["Caso", "Costos año 1", "Beneficio monetario", "Beneficio neto", "ROI C / B / O", "Recuperación", "Horas liberadas"], rows,
                     [1.2, 2.1, 2.3, 2.1, 2.5, 2.0, 2.0])
        para(c, "ROI = (beneficios − costos) / costos × 100. Los beneficios monetarios provienen solo de pérdidas estimadas en el kit, asignando cada pérdida a una sola iniciativa (sin doble conteo), con tasas de captura parciales y adopción progresiva; las ventas perdidas se convierten con un margen de contribución del 38 %. **Las horas liberadas son capacidad, no ahorro salarial**: no entran en el ROI. IA-3 no tiene beneficio monetario modelado (el aumento de conversión no es estimable con el kit). **La recuperación se calcula con el flujo mensual a adopción plena y excluye la rampa del año 1**: por eso IA-2 muestra ROI del año 1 negativo y recuperación menor a 12 meses.", size=8.3, color=MUTED)
        rows2 = [[m[0], m[1], m[2], m[3]] for m in C.METRICS if m[1] in ("Ciclo firma → despacho", "Homologación de crédito", "Precisión de extracción", "Adopción", "Días de cierre contable", "Precisión de alertas", "Propuestas completas al primer envío", "Satisfacción de usuarios")]
        para(c, "**Métricas de éxito y metas de adopción (selección):**")
        nested_table(c, ["Caso", "Métrica", "Línea base", "Meta"], rows2, [1.2, 5.0, 3.6, 4.6])
        link_para(c, "Modelo con fórmulas editables: ", BLOB + "docs/ruta-0/priorizacion-roi/Modelo_ROI_Taranis_Black.xlsx", "Modelo_ROI_Taranis_Black.xlsx")
        link_para(c, "Plan completo de métricas (fórmula, frecuencia, fuente, responsable): ", BLOB + "docs/ruta-0/priorizacion-roi/priorizacion_roi_metricas.md", "priorizacion_roi_metricas.md")

    fill(t.rows[2].cells[1], metricas)

    def cambio(c):
        para(c, "Metodología: **modelo ADKAR de Prosci** (Conciencia, Deseo, Conocimiento, Habilidad, Refuerzo; Hiatt, 2006).", first=True)
        rows = [[fase, foco, " ".join(f"• {a}" for a in acts[:3])] for fase, foco, acts in C.CHANGE_PLAN]
        nested_table(c, ["Período", "Foco ADKAR", "Acciones principales"], rows, [2.0, 2.6, 9.8])
        para(c, "**Resistencia:** " + " · ".join(f"{a}: {b}" for a, b in C.CHANGE_RESISTANCE[:3]), size=8.5)
        para(c, "**Criterios a los 90 días:** " + " · ".join(f"**{a}** si {b[0].lower() + b[1:]}" for a, b in C.GO_NO_GO), size=8.5)
        link_para(c, "Plan detallado: ", BLOB + "docs/ruta-0/gestion-del-cambio/plan_gestion_cambio.md", "plan_gestion_cambio.md")

    fill(t.rows[3].cells[1], cambio)

    # ---------------- Ruta 0 · Etapa 3
    t = T[12]

    def politica(c):
        para(c, "Propuesta académica de **Política Corporativa de IA Responsable de Taranis Black** (no es una certificación de cumplimiento jurídico).", first=True)
        para(c, "**Principios:** supervisión humana, legalidad y finalidad, minimización de datos, transparencia, no discriminación, seguridad, trazabilidad y responsabilidad (alineados con LGPD art. 6 y NIST AI RMF: Gobernar, Mapear, Medir, Gestionar).", bullet=True)
        para(c, "**Herramientas autorizadas:** solo cuentas empresariales de Claude, ChatGPT o Gemini con contrato que excluya el uso de datos para entrenamiento, más las soluciones aprobadas por el comité. Prohibidas las cuentas personales para información de la empresa.", bullet=True)
        para(c, "**Clasificación de la información:** pública · interna · confidencial (finanzas, precios, crédito) · restringida (datos personales y sensibles). Confidencial y restringida solo en herramientas aprobadas para ese nivel, minimizadas o seudonimizadas.", bullet=True)
        para(c, "**Se permite:** " + " ".join(f"({i}) {e}" for i, e in enumerate(C.ALLOWED_EXAMPLES[:3], 1)), bullet=True)
        para(c, "**Se prohíbe:** " + " ".join(f"({i}) {e}" for i, e in enumerate(C.PROHIBITED_EXAMPLES, 1)), bullet=True)
        para(c, "**Controles:** registro de decisiones asistidas por IA, verificación humana contra la fuente (prevención de alucinaciones), retención mínima, gestión de proveedores, respuesta a incidentes y capacitación anual obligatoria.", bullet=True)
        link_para(c, "Política completa (26 secciones): ", BLOB + "docs/ruta-0/gobernanza/politica_ia_responsable.md", "politica_ia_responsable.md")

    fill(t.rows[1].cells[1], politica)

    def riesgos(c):
        para(c, "**Marco legal considerado (verificado en los textos oficiales de BCN y Planalto al 28-11-2026):**", first=True)
        para(c, "**Brasil — LGPD (Ley 13.709/2018):** aplica a las operaciones de Taranis Black en Brasil (art. 3). Bases legales (art. 7), derechos de titulares (art. 18), revisión de decisiones automatizadas (art. 20), transferencia internacional (art. 33), encarregado (art. 41), seguridad (art. 46) e incidentes (art. 48; la ANPD exige comunicar en 3 días hábiles, Res. CD/ANPD 15/2024). Multas de hasta 2 % de la facturación, con tope de R$ 50 millones por infracción (art. 52). El PL 2338/2023 sobre IA aún no es ley.", bullet=True)
        para(c, "**Chile (país del estudiante):** hoy rige la **Ley 19.628**. La **Ley 21.719** (nueva ley de datos y Agencia de Protección de Datos) fue publicada en 2024 y, tras la **Ley 21.855** (D.O. 23-11-2026), entra en vigencia el **15-10-2027**: es una obligación futura, no vigente. Solo aplicaría si Taranis Black tratara datos en Chile.", bullet=True)
        rows = []
        for r in C.RISKS[:6]:
            rows.append([r[0], f"{r[1] * r[2]}", r[3], r[5], f"{r[6] * r[7]}"])
        nested_table(c, ["Riesgo", "Nivel inherente (P×I)", "Mitigación", "Responsable", "Nivel residual"], rows, [4.0, 1.6, 5.4, 2.0, 1.4], size=7.5)
        para(c, "**Sesgo:** las reglas de crédito usan solo variables financieras objetivas, nunca datos sensibles ni sus aproximaciones; auditoría semestral de aprobaciones y rechazos por segmento.", size=8.5)
        link_para(c, "Matriz completa de riesgos (9 riesgos): ", BLOB + "docs/ruta-0/gobernanza/matriz_riesgos.md", "matriz_riesgos.md")

    fill(t.rows[2].cells[1], riesgos)

    def comite(c):
        para(c, "**Comité de Gobernanza de IA** (8 integrantes):", first=True)
        nested_table(c, ["Rol", "Integrante", "Responsabilidad"], [list(x) for x in C.COMMITTEE], [3.0, 4.2, 7.2], size=7.5)
        para(c, "**Frecuencia:** reunión mensual durante pilotos y trimestral en operación; **auditoría interna semestral** (muestreo de decisiones asistidas, sesgo, accesos y proveedores); auditoría externa anual recomendada; revisión anual de la política o ante cambios regulatorios (p. ej., entrada en vigencia de la Ley 21.719 o aprobación del PL 2338/2023). Incidentes graves: convocatoria en 24 horas.", size=8.5)

    fill(t.rows[3].cells[1], comite)

    # ---------------- Ruta 4 · Etapa 1
    t = T[14]

    def sipoc(c):
        para(c, f"**Proceso:** aprobación de pedidos, facturación y despacho B2B (180–220 pedidos/mes; ~70 % de los ingresos). **Alcance:** {C.SIPOC_SCOPE}", first=True)
        nested_table(c, ["S · Proveedores", "I · Entradas", "P · Proceso", "O · Salidas", "C · Clientes"], [list(r) for r in C.SIPOC], [2.9, 2.9, 2.9, 2.9, 2.9], size=7.5)
        para(c, "Tiempo actual: > 5 días hábiles entre firma y despacho (meta 24 h hábiles). Indicador distinto del retraso de 5 días del cierre contable.", size=8.3, color=MUTED)
        link_para(c, "Mapeo AS-IS detallado (responsables, sistemas, esperas, retrabajos): ", BLOB + "docs/ruta-4/procesos/procesos_as_is_to_be.md", "procesos_as_is_to_be.md")

    fill(t.rows[1].cells[1], sipoc)

    def ishikawa(c):
        para(c, "**Problema central:** " + C.ISHIKAWA_PROBLEM + ".", first=True)
        picture(c, FIG / "r4_02_ishikawa.png", 14.2, "Diagrama de Ishikawa 6M (visualización propia a partir de las evidencias oficiales del kit)")
        for cat, causes in C.ISHIKAWA.items():
            para(c, f"**{cat}:** " + "; ".join(causes) + ".", size=8.2, bullet=True)

    fill(t.rows[2].cells[1], ishikawa)

    def causas(c):
        for i, rc in enumerate(C.ROOT_CAUSES):
            para(c, f"**{rc['n']}. {rc['causa']}** ({rc['categorias']})", first=(i == 0))
            para(c, f"Evidencia: {rc['evidencia']} Impacto financiero estimado: {rc['impacto_fin']}", size=8.3, bullet=True)
        para(c, "**Síntomas vs causas:** el ciclo > 5 días y el cierre de 7 días son síntomas; cancelaciones, reentregas y fletes son consecuencias. Que la lentitud explique la caída del B2B en T3–T4 es una **hipótesis**: los datos son descriptivos y no prueban causalidad.", size=8.3, color=MUTED)

    fill(t.rows[3].cells[1], causas)

    def intervencion(c):
        pi = C.PRIORITY_INTERVENTION
        para(c, f"**{pi['titulo']}.**", first=True)
        para(c, pi["por_que"])
        for f_ in pi["fases"]:
            para(c, f_, bullet=True, size=8.5)
        picture(c, FIG / "r4_04_proceso_to_be.png", 14.2, "Proceso TO-BE propuesto (no implementado). Teal = IA · violeta = decisión humana · petróleo = automatización/reglas")
        para(c, pi["no_hacer"], size=8.3, color=MUTED)

    fill(t.rows[4].cells[1], intervencion)

    # ---------------- Ruta 4 · Etapa 2
    t = T[15]

    def prompts(c):
        para(c, "**Herramienta y modelo realmente usados:** Claude Code (Anthropic) con el modelo Claude Opus 5.5, que leyó el Excel con Python (pandas/openpyxl), recalculó 205 controles y generó el análisis. No se usó la interfaz web de claude.ai ni Live Artifacts: la evidencia es el código y los resultados reproducibles.", first=True)
        prompts_ = [
            ("Limpieza", "Lee las tres hojas de 05_Finanzas_Presupuesto_vs_Real.xlsx sin modificarlo. Normaliza etiquetas, convierte porcentajes en texto, valida el esquema y documenta incidencias de calidad y alcance sin ajustar datos."),
            ("Auditoría de cálculos", "Recalcula todos los subtotales, totales anuales y variaciones (Real − Presupuesto)/|Presupuesto| y compáralos con los valores del Excel; reporta cualquier diferencia mayor a USD 0,5."),
            ("Anomalías", "Identifica desviaciones materiales con umbrales explícitos (anual ≥ USD 250 mil o ≥ 25 % con ≥ USD 100 mil; trimestral ≥ USD 100 mil y ≥ 20 %). Para cada una: partida, período, presupuesto, real, desviación, interpretación, causa posible, evidencia, confianza y acción."),
            ("Proyección", "Con solo 4 trimestres, no entrenes modelos. Proyecta el próximo trimestre en USD con escenarios conservador, base y optimista a partir del T4 real y supuestos explícitos; agrega sensibilidad y limitaciones."),
        ]
        nested_table(c, ["Etapa", "Instrucción operativa (reformulación del prompt maestro)"], [[a, b] for a, b in prompts_], [2.6, 11.8], size=7.6)
        para(c, "El estudiante entregó a Claude Code un prompt maestro con el alcance y las restricciones; las instrucciones de la tabla son su desglose operativo, reformulado (no son textos literales tecleados por el estudiante).", size=8.0, color=MUTED)
        para(c, "**Errores detectados y corregidos con revisión:** severidad inicial demasiado amplia (se recalibró); suma de impactos de la hoja 3 descartada como ahorro (superposición); fecha de vigencia de la Ley 21.719 corregida tras verificar la Ley 21.855; en la auditoría independiente final, el CMV de la proyección pasó a la proporción de T4 para que el escenario conservador no superara al T4 real.", size=8.3)
        para(c, "**Supervisión humana de este trabajo:** el estudiante definió alcance y restricciones, aprobó las decisiones de alcance, confirmó sus datos de identificación y revisa el informe antes de enviarlo. Los controles automáticos (205 recálculos y pruebas) no sustituyen esa revisión.", size=8.3)
        link_para(c, "Registro completo de prompts, entradas, salidas y correcciones: ", BLOB + "prompts/registro_prompts.md", "prompts/registro_prompts.md")

    fill(t.rows[1].cells[1], prompts)

    def panel(c):
        para(c, "**Taranis Black — AI Business Intelligence**: aplicación funcional en Python (Streamlit + Plotly) con 7 vistas: resumen ejecutivo, análisis financiero con filtros, operaciones, anomalías, escenarios con supuestos editables, simulador de ROI y gobernanza. Verificada con pruebas automatizadas de la app (streamlit.testing) y capturas reales en 1920×1080, 1366×768 y móvil.", first=True)
        picture(c, CAP / "dashboard_1_resumen_1920x1080.png", 14.2, "Captura real del dashboard en ejecución local (vista 1, 1920×1080)")
        para(c, "El panel muestra cálculos deterministas; **no ejecuta IA en tiempo real**.", size=8.3, color=MUTED)
        link_para(c, "Código e instrucciones (run_dashboard.bat): ", REPO, REPO.replace("https://", ""))

    fill(t.rows[2].cells[1], panel)

    def anomalias(c):
        an = D["an"]
        sel = an[(an.clase.str.contains("partida")) & (an.direccion == "Desfavorable") & (an.periodo.isin(["anual"]))]
        rows = [[r["partida"], usd(r["presupuesto_usd"]), usd(r["real_usd"]), usd(r["desviacion_usd"]), pct(r["desviacion_pct"], 0), r["severidad"]]
                for _, r in sel.iterrows()]
        para(c, f"**{len(an)} desviaciones materiales** detectadas con criterios explícitos ({(an.severidad == 'Crítica').sum()} críticas). Partidas anuales desfavorables (costos en negativo):", first=True)
        nested_table(c, ["Partida", "Presupuesto", "Real", "Desviación", "%", "Severidad"], rows, [4.4, 2.2, 2.2, 2.2, 1.3, 1.6], size=7.4)
        para(c, "**Lectura:** fletes, reentregas, provisión PDD, cancelaciones y gastos administrativos **empeoran en cada trimestre en USD y frente al presupuesto** (p. ej., desviación de reentregas: −144 % en T1 a −333 % en T4); gastos comerciales, marketing y mano de obra se mantienen cerca del presupuesto. Explican la caída del EBITDA (−USD 4,08 M; −41 %). El impuesto a la renta menor (+USD 1,47 M) es un efecto mecánico, no una mejora.", size=8.3)
        para(c, "**Calidad de datos (no son anomalías financieras):** ingresos por producto (USD 47,4 M) ≠ estado de resultados (USD 48,5 M); los USD 1,11 M de morosidad son la provisión total y no el exceso (USD 670 mil); los impactos de la hoja 3 no son aditivos. 17 incidencias documentadas.", size=8.3, color=MUTED)
        link_para(c, "Tabla completa de anomalías e incidencias: ", BLOB + "docs/ruta-4/analisis-financiero/anomalias_y_calidad.md", "anomalias_y_calidad.md")

    fill(t.rows[3].cells[1], anomalias)

    def proyeccion(c):
        pj = D["proj"].set_index("escenario")
        pl = D["pl"]
        cmv_t4 = -(pl.loc["cmv_mp", "T4_real"] + pl.loc["cmv_mo", "T4_real"]) / pl.loc["ing_bruto", "T4_real"]
        rows = []
        for k, lab in [("ingresos_brutos", "Ingresos brutos"), ("ingresos_netos", "Ingresos netos"), ("costos_totales", "Deducciones, costos y gastos"),
                       ("ebitda", "EBITDA"), ("margen_ebitda_s_brutos", "Margen EBITDA / ingresos brutos")]:
            vals = [pct(pj.loc[s, k], 1, sign=False) if "margen" in k else usd_m(pj.loc[s, k]) for s in ["Conservador", "Base", "Optimista"]]
            ref = {"ingresos_brutos": usd_m(pl.loc["ing_bruto", "T4_real"]), "ingresos_netos": usd_m(pl.loc["ing_neto", "T4_real"]),
                   "ebitda": usd_m(pl.loc["ebitda", "T4_real"]), "margen_ebitda_s_brutos": pct(pl.loc["ebitda", "T4_real"] / pl.loc["ing_bruto", "T4_real"], 1, False),
                   "costos_totales": usd_m(pl.loc["ing_bruto", "T4_real"] - pl.loc["ebitda", "T4_real"])}[k]
            rows.append([lab, ref] + vals)
        para(c, "**Próximo trimestre (T1 del año siguiente), en USD:**", first=True)
        nested_table(c, ["Concepto", "T4 real", "Conservador", "Base", "Optimista"], rows, [4.4, 2.5, 2.5, 2.5, 2.5], size=7.6)
        for s in D["scen"]:
            para(c, f"**{s['nombre']}:** " + " ".join(s["notas"]), size=8.0, bullet=True)
        para(c, f"**Supuestos comunes:** impuestos sobre ventas 17 % (observado); CMV en la proporción real de T4 ({cmv_t4 * 100:.1f} %)".replace(".", ",") + "; gastos administrativos y de marketing al nivel de T4. **Sensibilidad:** ±1 p.p. en fletes o CMV mueve el EBITDA en ±USD 144 mil por trimestre. **Limitaciones:** un solo año de datos (sin estacionalidad estimable), sin datos por pedido; no es un pronóstico estadístico.", size=8.0)
        picture(c, FIG / "fin_04_proyeccion_escenarios.png", 13.0)

    fill(t.rows[4].cells[1], proyeccion)

    # ---------------- Anexo de evidencias
    ev = json.loads((ROOT / "evidencias" / "indice_evidencias.json").read_text(encoding="utf-8"))
    tbl = T[18]
    template_row = copy.deepcopy(tbl.rows[1]._tr)
    while len(tbl.rows) - 1 < len(ev):
        tbl._tbl.append(copy.deepcopy(template_row))
    for row, e in zip(tbl.rows[1:], ev):
        fill(row.cells[0], lambda c, e=e: para(c, f"**{e['id']}** {e['entregable']}", first=True, size=8))
        fill(row.cells[1], lambda c, e=e: para(c, e["descripcion"], first=True, size=7.8))

        def link_cell(c, e=e):
            p = c.paragraphs[0]
            add_hyperlink(p, e["enlace"], "Abrir", 8)

        fill(row.cells[2], link_cell)

        def cap_cell(c, e=e):
            p = c.paragraphs[0]
            if e.get("captura"):
                add_hyperlink(p, e["captura"], "Ver imagen", 8)
            else:
                _fmt_run(p.add_run("—"), size=8)

        fill(row.cells[3], cap_cell)
        fill(row.cells[4], lambda c, e=e: para(c, e["nota"], first=True, size=7.8))

    # ---------------- video (opcional)
    fill(T[21].rows[0].cells[1], lambda c: para(c, args.video or "No se presenta video (componente opcional).", first=True, size=9.5))

    # ---------------- declaración de uso de IA al final (antes de "Cómo entregar")
    note = T[22]._tbl
    p = OxmlElement("w:p")
    note.addprevious(p)
    from docx.text.paragraph import Paragraph
    par = Paragraph(p, doc._body)
    add_rich(par, "**Declaración de uso de IA y limitaciones.** Este informe, el análisis y el dashboard se elaboraron con asistencia de Claude (Anthropic) en Claude Code. "
                  "Los cálculos se verificaron con pruebas automatizadas reproducibles. Taranis Black es una empresa ficticia; las cifras provienen del kit simulado del desafío, "
                  "y los escenarios, costos y beneficios son supuestos académicos explícitos, no promesas de ahorro. La política propuesta no constituye asesoría jurídica.", size=8.5, color=MUTED)
    par.paragraph_format.space_before = Pt(8)
    par.paragraph_format.space_after = Pt(8)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--email", default=None)
    ap.add_argument("--cohort", default="ONE — AI for Business G11 (Oracle Next Education + Alura Latam)")
    ap.add_argument("--video", default=None)
    a = ap.parse_args()
    print("✓", build(a))
