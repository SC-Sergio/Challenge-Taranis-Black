"""Genera la documentación Markdown derivada de content.py y data/processed, y el índice de evidencias."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from taranis import content as C  # noqa: E402
from taranis import roi as R  # noqa: E402

DATA = ROOT / "data" / "processed"
REPO = "https://github.com/SC-Sergio/Challenge-Taranis-Black"
BLOB = REPO + "/blob/main/"
TODAY = date.today().isoformat()


def usd(v):
    if pd.isna(v):
        return "n/d"
    return ("−" if v < 0 else "") + "USD " + f"{abs(v):,.0f}".replace(",", ".")


def pct(v, d=1):
    if pd.isna(v):
        return "n/d"
    return f"{v * 100:+.{d}f} %".replace(".", ",").replace("-", "−")


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in r) + " |")
    return "\n".join(out)


def write(rel: str, text: str):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("  ✓", rel)


HEADER = "> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el {d}.\n\n"


def canvas_doc():
    fields = [("Nombre", "nombre"), ("Tipo de IA", "tipo_ia"), ("Problema empresarial", "problema"), ("Justificación", "justificacion"),
              ("Usuarios y partes interesadas", "usuarios"), ("Propuesta de valor", "propuesta_valor"), ("Datos necesarios", "datos"),
              ("Entradas", "entradas"), ("Procesamiento", "procesamiento"), ("Resultados esperados", "resultados"),
              ("Justificación de la tecnología", "justificacion_tecnologia"), ("Alternativas sin IA", "alternativas_sin_ia"),
              ("Requisitos técnicos", "requisitos"), ("Riesgos", "riesgos"), ("Supervisión humana", "supervision"),
              ("Indicadores de éxito", "kpis"), ("Responsables", "responsables"), ("Criterios de aceptación", "aceptacion"),
              ("Dependencias", "dependencias"), ("Limitaciones", "limitaciones")]
    parts = ["# AI Canvas — tres casos de uso (Ruta 0 · Etapa 1)", HEADER.format(d=TODAY),
             "Los casos se validaron contra el kit. El alcance inicial propuesto (A: pedidos y documentos; B: anomalías y conciliación; C: copiloto comercial) "
             "se mantuvo con un ajuste: la iniciativa A incorpora la **precalificación crediticia y la matriz de alzada**, porque la espera de aprobación (24–48 h) "
             "es el mayor tiempo conocido del proceso y la mayor bolsa de pérdida estimada (USD 1,25 M/año). La iniciativa C se orienta a **validar las propuestas en origen**, "
             "porque las propuestas incompletas son una causa raíz del Ishikawa.\n",
             "## Clasificación por tipo de IA\n",
             md_table(["Caso", "Tipo de IA", "Componente de IA", "Componente tradicional (no IA)"], [
                 ["IA-1", "Generativa + visión (OCR)", "Extracción de campos de PDF variables; resumen del expediente", "Reglas de validación, matriz de alzada, importación controlada al ERP"],
                 ["IA-2", "Predictiva (anomalías) + generativa", "Puntuación de atípicos (fase 2, con datos transaccionales); explicación preliminar", "Emparejamiento por reglas, umbrales de materialidad"],
                 ["IA-3", "Generativa", "Estructurar notas, redactar borradores, sugerir respuestas a objeciones", "Campos obligatorios y validación contra catálogo"]]),
             "\nVersiones visuales: `assets/figures/r0_01_ai_canvas_IA-*.png`.\n"]
    for cv in C.CANVASES:
        parts.append(f"\n## {cv['codigo']} — {cv['nombre']}\n")
        parts.append(f"![AI Canvas {cv['codigo']}](../../../assets/figures/r0_01_ai_canvas_{cv['codigo']}.png)\n")
        parts.append(md_table(["Campo", "Contenido"], [[f"**{a}**", cv[b]] for a, b in fields]))
    write("docs/ruta-0/ai-canvas/AI_Canvas.md", "\n".join(parts))


def roi_doc():
    roi = pd.read_csv(DATA / "roi.csv")
    prio = pd.read_csv(DATA / "prioritization.csv")
    rates = json.loads((DATA / "cost_rates.json").read_text(encoding="utf-8"))
    inis = R.default_initiatives(rates["costo_hora_finanzas"], rates["costo_hora_comercial"], rates["comercial_n"])
    rows = []
    for _, r in roi.iterrows():
        rows.append([r["codigo"], r["escenario"], usd(r["inversion_inicial"]), usd(r["costo_recurrente_anio1"]), usd(r["capacitacion"]),
                     f"{r['adopcion']:.0%}", int(r["meses_operacion"]), usd(r["beneficio_monetario_anio1"]), usd(r["beneficio_neto_anio1"]),
                     f"{r['roi_anio1_pct']:.1f} %".replace(".", ","), "No se recupera" if pd.isna(r["payback_meses"]) else f"{r['payback_meses']:.1f}".replace(".", ","),
                     f"{r['horas_liberadas_anio1']:,.0f}".replace(",", "."), usd(r["valor_capacidad_liberada"])])
    crit_i = md_table(["Criterio de impacto", "Peso", "IA-1", "IA-2", "IA-3"],
                      [[k, f"{w:.0%}", R.SCORES["IA-1"]["impacto"][k], R.SCORES["IA-2"]["impacto"][k], R.SCORES["IA-3"]["impacto"][k]] for k, w in R.IMPACT_CRITERIA.items()])
    crit_e = md_table(["Criterio de esfuerzo", "Peso", "IA-1", "IA-2", "IA-3"],
                      [[k, f"{w:.0%}", R.SCORES["IA-1"]["esfuerzo"][k], R.SCORES["IA-2"]["esfuerzo"][k], R.SCORES["IA-3"]["esfuerzo"][k]] for k, w in R.EFFORT_CRITERIA.items()])
    justif = """
**Justificación de los puntajes (juicio experto documentado, no mediciones):**
- **IA-1** obtiene el máximo impacto porque actúa sobre las tres bolsas de pérdida más grandes asignables (pedidos cancelados, fletes duplicados, errores de facturación) y sobre el indicador más alejado de su meta (crédito: 12× la meta). Su esfuerzo es alto por la complejidad (OCR + modelo de lenguaje + reglas + RPA) y por la integración con un ERP sin API.
- **IA-2** tiene impacto medio-alto en tiempo y errores del cierre, pero poco efecto directo en clientes. Su esfuerzo es alto porque el kit no trae datos transaccionales (disponibilidad de datos = 4) y depende de la estructuración que produce IA-1.
- **IA-3** tiene impacto medio (sobre todo capacidad comercial y calidad de propuestas) y el menor esfuerzo: usa herramientas generativas estándar y datos ya disponibles.
"""
    metrics = md_table(["Iniciativa", "Métrica", "Línea base", "Objetivo", "Fórmula", "Frecuencia", "Fuente", "Responsable"], [list(m) for m in C.METRICS])
    sup = "\n".join(f"- **{i.codigo}:** " + " ".join(i.supuestos) for i in inis)
    pools = md_table(["Bolsa de pérdida", "USD/año", "Tipo", "Fuente", "Asignada a"],
                     [[k, usd(v["usd"]), v["tipo"], v["fuente"], {"horas_extras_auditorias": "IA-2", "exceso_pdd": "IA-2"}.get(k, "IA-1")] for k, v in R.LOSS_POOLS.items()])
    text = f"""
# Priorización, ROI y métricas (Ruta 0 · Etapa 2)
{HEADER.format(d=TODAY)}
## 1. Matriz Esfuerzo × Impacto

![Matriz](../../../assets/figures/r0_02_matriz_esfuerzo_impacto.png)

{md_table(["Orden", "Iniciativa", "Impacto", "Esfuerzo", "Índice (I − E)", "Cuadrante"], [[r.codigo, next(c['nombre'] for c in C.CANVASES if c['codigo'] == r.codigo), r.impacto, r.esfuerzo, r.indice_prioridad, r.cuadrante] for r in prio.itertuples()])}

Escala 1–5 (1 = bajo, 5 = alto). En esfuerzo, "Disponibilidad de datos (inversa)" puntúa alto cuando faltan datos.

{crit_i}

{crit_e}
{justif}
**Orden de implementación y dependencias:** IA-1 (fase 0 sin IA: matriz de alzada, formulario y SLA; luego piloto) → IA-3 (piloto paralelo de bajo costo que mejora la calidad de las propuestas que entran a IA-1) → IA-2 (requiere los datos estructurados de IA-1 y una fuente única de precios y catálogo).

**Plan gradual:** meses 0–1 estandarización; meses 2–3 piloto IA-1 en una línea de producto y piloto IA-3 con 6–8 vendedores; meses 4–6 ampliación de IA-1 e importación controlada al ERP; meses 6–9 IA-2 fase 1 (reglas) y fase 2 (modelo de anomalías) cuando exista historial transaccional.

## 2. Modelo de ROI (tres escenarios)

Fórmulas: **ROI (%) = (Beneficios − Costos) / Costos × 100**; **Beneficio neto = Beneficios − Costos**; **Recuperación (meses) = (inversión inicial + capacitación) / flujo neto mensual con adopción plena**.

Beneficio monetario = bolsa de pérdida × captura × adopción × meses en operación / 12. Las ventas perdidas se convierten con un margen de contribución del {R.CONTRIBUTION_MARGIN:.0%} (utilidad bruta / ingresos brutos reales). Costo hora (salario promedio agregado / 176 h, sin cargas): finanzas USD {rates['costo_hora_finanzas']:.2f}; comercial USD {rates['costo_hora_comercial']:.2f}.

{pools}

{md_table(["Caso", "Escenario", "Inversión", "Recurrente año 1", "Capacitación", "Adopción", "Meses", "Beneficio monetario", "Beneficio neto", "ROI año 1", "Recuperación (meses)", "Horas liberadas", "Valor capacidad (no caja)"], rows)}

![ROI](../../../assets/figures/r0_03_roi_escenarios.png)

**Supuestos por iniciativa** (todos los costos de implementación, licencias, capturas y adopción son supuestos académicos):
{sup}

**Lectura honesta:** en el escenario conservador ninguna iniciativa recupera su costo en el año 1; IA-1 es la única con ROI positivo en el escenario base. IA-3 no tiene beneficio monetario modelado: su justificación es capacidad (≈ {usd(roi[(roi.codigo == 'IA-3') & (roi.escenario == 'Base')]['valor_capacidad_liberada'].iloc[0])} de horas valorizadas en el escenario base) y calidad de propuestas, que deben medirse en el piloto antes de ampliar.

**Sensibilidad:** el simulador del dashboard (vista 6) y la hoja `Modelo_ROI_Taranis_Black.xlsx` permiten cambiar inversión, costos, adopción, meses y capturas. La variable más sensible de IA-1 es la captura de la bolsa de fletes duplicados (USD 960 mil/año).

## 3. Plan de métricas por iniciativa

{metrics}
"""
    write("docs/ruta-0/priorizacion-roi/priorizacion_roi_metricas.md", text)


def change_doc():
    plan = "\n\n".join(f"### {f} — {foco}\n" + "\n".join(f"- {a}" for a in acts) for f, foco, acts in C.CHANGE_PLAN)
    text = f"""
# Plan de gestión del cambio 30-60-90 días (Ruta 0 · Etapa 2)
{HEADER.format(d=TODAY)}
**Metodología:** {C.CHANGE_METHOD} Se eligió ADKAR porque el principal riesgo es individual (asistentes financieros, aprobadores y vendedores que deben cambiar su forma de trabajar) y el modelo permite diagnosticar en qué etapa se traba cada grupo.

**Patrocinio ejecutivo:** directora ejecutiva (patrocinadora visible) y Dirección de Finanzas (dueña de IA-1 e IA-2); Dirección Comercial para IA-3.

{plan}

## Gestión de la resistencia
{md_table(["Fuente de resistencia", "Respuesta"], [list(x) for x in C.CHANGE_RESISTANCE])}

## Comunicación y retroalimentación
- Mensaje mensual de la directora ejecutiva con avances y métricas.
- Reunión semanal de 30 minutos de campeones (Finanzas, Comercial, CD Joinville).
- Canal único para reportar errores de la IA; cada reporte se responde en 48 h.
- Encuesta de satisfacción de usuarios a los 30, 60 y 90 días.

## Capacitación
| Rol | Horas | Contenido |
|---|---|---|
| Asistentes financieros y analistas de crédito | 4 | Nuevo flujo, revisión de excepciones, verificación de extracciones, política de IA |
| Vendedores | 2 | Formulario estándar, copiloto, revisión obligatoria antes de enviar |
| Aprobadores (gerencia) | 1 | Matriz de alzada, bandeja única, SLA |
| Todo el personal | 1 (anual) | Política de IA responsable y protección de datos |

## Criterios para ampliar, corregir o detener
{md_table(["Decisión", "Criterio"], [list(x) for x in C.GO_NO_GO])}

**Responsables:** dueño de cada proceso (decisión operativa), Comité de IA (decisión final), Gente y Cultura (capacitación y clima).
"""
    write("docs/ruta-0/gestion-del-cambio/plan_gestion_cambio.md", text)


def risk_doc():
    rows = []
    for r in C.RISKS:
        inh, res = r[1] * r[2], r[6] * r[7]
        lvl = lambda v: "Alto" if v >= 15 else ("Medio" if v >= 8 else "Bajo")  # noqa: E731
        rows.append([r[0], r[1], r[2], f"{inh} ({lvl(inh)})", r[3], r[4], r[5], f"{res} ({lvl(res)})", r[8]])
    text = f"""
# Matriz de riesgos de IA (Ruta 0 · Etapa 3)
{HEADER.format(d=TODAY)}
Escala: probabilidad e impacto de 1 a 5; nivel = probabilidad × impacto (1–7 bajo, 8–14 medio, 15–25 alto). El riesgo residual supone los controles implementados y verificados.

{md_table(["Riesgo", "Prob.", "Impacto", "Nivel inherente", "Medidas preventivas", "Control", "Responsable", "Riesgo residual", "Seguimiento"], rows)}
"""
    write("docs/ruta-0/gobernanza/matriz_riesgos.md", text)


def ruta4_docs():
    write("docs/ruta-4/sipoc/sipoc.md", f"""
# Matriz SIPOC — Aprobación de pedidos, facturación y despacho B2B
{HEADER.format(d=TODAY)}
**Alcance:** {C.SIPOC_SCOPE}
**Volumen:** 180–220 pedidos corporativos facturados al mes (~70 % de los ingresos, USD 33,6 M/año). **Meta directiva:** ≤ 24 horas hábiles entre firma y expedición. **Situación actual:** > 5 días hábiles.

{md_table(["S · Proveedores", "I · Entradas", "P · Proceso", "O · Salidas", "C · Clientes"], [list(r) for r in C.SIPOC])}

![SIPOC](../../../assets/figures/r4_01_sipoc.png)

Fuente: matriz oficial del documento 06 del kit, conservada y normalizada al español ("Datos cadastrales" → "Datos de registro"; "Dosis y dictamen" → "Expediente y dictamen").
""")
    causes = "\n".join(f"### {cat}\n" + "\n".join(f"- {c}" for c in cs) for cat, cs in C.ISHIKAWA.items())
    rc = "\n\n".join(f"### {r['n']}. {r['causa']}\n- **Categorías:** {r['categorias']}\n- **Evidencia oficial:** {r['evidencia']}\n- **Impacto operativo:** {r['impacto_op']}\n- **Impacto financiero:** {r['impacto_fin']}\n- **Factibilidad de intervención:** {r['factibilidad']}" for r in C.ROOT_CAUSES)
    write("docs/ruta-4/ishikawa/ishikawa.md", f"""
# Diagrama de Ishikawa (6M) y causas raíz
{HEADER.format(d=TODAY)}
**Problema central:** {C.ISHIKAWA_PROBLEM}.

Manifestación **operativa**: ciclo pedido–despacho > 5 días hábiles. Manifestación **contable**: cierre mensual de 7 días (5 días de retraso sobre la meta de 2). Son indicadores distintos que comparten causas.

![Ishikawa](../../../assets/figures/r4_02_ishikawa.png)

{causes}

## Tres causas raíz prioritarias
Criterios de selección: evidencia oficial, impacto operativo, impacto financiero estimado, factibilidad y relación con otras causas. No hay datos de frecuencia por pedido en el kit, por lo que la priorización es cualitativa y **no demuestra causalidad empírica**.

{rc}

## Síntomas, consecuencias e hipótesis
{md_table(["Elemento", "Clasificación"], [list(x) for x in C.SYMPTOMS_VS_CAUSES])}
""")
    asis = md_table(["Paso", "Responsable", "Entrada", "Salida", "Sistema", "Tiempo conocido", "Espera", "Retrabajo", "Riesgo", "Punto de control"],
                    [[s["paso"], s["responsable"], s["entrada"], s["salida"], s["sistema"], s["tiempo"], s["espera"], s["retrabajo"], s["riesgo"], s["control"]] for s in C.AS_IS])
    tobe = md_table(["#", "Etapa", "Descripción", "Tipo de componente"], [list(x) for x in C.TO_BE])
    pi = C.PRIORITY_INTERVENTION
    write("docs/ruta-4/procesos/procesos_as_is_to_be.md", f"""
# Procesos AS-IS y TO-BE e intervención prioritaria
{HEADER.format(d=TODAY)}
## AS-IS (actual)
![AS-IS](../../../assets/figures/r4_03_proceso_as_is.png)

{asis}

Tiempos: solo se informan los presentes en el kit (40 min de revisión; 24–48 h de espera de aprobación; > 5 días hábiles en total). El resto figura como "No disponible en el kit".

## Intervención prioritaria
**{pi['titulo']}.**

{pi['por_que']}

{chr(10).join('- ' + f for f in pi['fases'])}

**Alternativas evaluadas para el ERP sin API:** importación controlada de archivos estructurados (preferida: auditable y de bajo riesgo), RPA supervisada (si el ERP no admite importación), capa intermedia de validación (base de datos de pedidos que actúa como fuente única antes del ERP) y modernización progresiva del ERP (largo plazo). {pi['no_hacer']}

## TO-BE (propuesta futura, no implementada)
![TO-BE](../../../assets/figures/r4_04_proceso_to_be.png)

{tobe}

### Puntos de supervisión humana (Human-in-the-Loop)
- Resolución de excepciones (paso 3), aprobación según matriz de alzada (pasos 5–6) y confirmación de emisión de NF-e y boletos (paso 7).
- Auditoría mensual por muestreo de pedidos aprobados por reglas (paso 10).
- Ninguna operación se ejecuta sobre un ERP real, banco o buró: esta es una propuesta de diseño para una empresa ficticia.
""")


def finance_docs():
    pl = pd.read_csv(DATA / "pl_wide.csv").set_index("key")
    an = pd.read_csv(DATA / "anomalies.csv")
    qi = pd.read_csv(DATA / "quality_issues.csv")
    pj = pd.read_csv(DATA / "projection.csv")
    sens = pd.read_csv(DATA / "sensitivity.csv")
    mg = pd.read_csv(DATA / "margins.csv")
    ver = pd.read_csv(DATA / "verification.csv")
    scen = json.loads((DATA / "projection_assumptions.json").read_text(encoding="utf-8"))
    rows = []
    for k, r in pl.iterrows():
        dv = r["anual_real"] - r["anual_ppto"]
        rows.append([r["etiqueta"], usd(r["anual_ppto"]), usd(r["anual_real"]), usd(dv), pct(dv / abs(r["anual_ppto"]))])
    q = []
    for qq in ["T1", "T2", "T3", "T4"]:
        q.append([qq, usd(pl.loc["ing_bruto", f"{qq}_ppto"]), usd(pl.loc["ing_bruto", f"{qq}_real"]), usd(pl.loc["ebitda", f"{qq}_ppto"]), usd(pl.loc["ebitda", f"{qq}_real"]),
                  pct(pl.loc["ebitda", f"{qq}_real"] / pl.loc["ebitda", f"{qq}_ppto"] - 1)])
    m = mg[mg.periodo == "anual"].set_index("escenario")
    marg = md_table(["Indicador", "Presupuesto", "Real"], [[lab, f"{m.loc['Presupuesto', k] * 100:.1f} %".replace(".", ","), f"{m.loc['Real', k] * 100:.1f} %".replace(".", ",")]
                                                          for lab, k in [("Margen bruto / ingresos netos", "margen_bruto_s_netos"), ("Margen bruto / ingresos brutos", "margen_bruto_s_brutos"),
                                                                         ("Margen EBITDA / ingresos brutos", "margen_ebitda_s_brutos"), ("Margen EBITDA / ingresos netos", "margen_ebitda_s_netos"),
                                                                         ("Margen neto / ingresos brutos", "margen_neto_s_brutos"), ("Fletes / ingresos brutos", "fletes_pct_brutos"),
                                                                         ("Reentregas / ingresos brutos", "reentregas_pct_brutos"), ("Provisión PDD / ingresos brutos", "pdd_pct_brutos"),
                                                                         ("Cancelaciones / ingresos brutos", "cancelaciones_pct_brutos"), ("Gastos administrativos / ingresos brutos", "admin_pct_brutos")]])
    write("docs/ruta-4/analisis-financiero/informe_financiero.md", f"""
# Análisis financiero — presupuesto vs real
{HEADER.format(d=TODAY)}
**Fuente:** `05_Finanzas_Presupuesto_vs_Real.xlsx` (3 hojas). **Verificación:** {int(ver['ok'].sum())} de {len(ver)} controles recalculados coinciden con el Excel (subtotales, totales anuales, variaciones %, tasa implícita de IR/CSLL del 34 % y variaciones por producto). El archivo no contiene fórmulas: todos los valores son fijos.

**Convención:** costos con signo negativo; variación % = (Real − Presupuesto) / |Presupuesto|; positivo = favorable.

## Estado de resultados anual
{md_table(["Partida", "Presupuesto", "Real", "Desviación", "Desviación %"], rows)}

## Evolución trimestral
{md_table(["Trimestre", "Ingresos brutos ppto.", "Ingresos brutos real", "EBITDA ppto.", "EBITDA real", "Δ EBITDA"], q)}

![Ingresos](../../../assets/figures/fin_01_ingresos_trimestrales.png)
![Puente EBITDA](../../../assets/figures/fin_02_puente_ebitda.png)
![Tendencias](../../../assets/figures/fin_03_tendencias_deterioro.png)

## Márgenes (año completo)
{marg}

## Indicadores operativos
![Indicadores](../../../assets/figures/ops_01_indicadores_vs_meta.png)

## Hallazgos principales
1. Los ingresos brutos reales (USD 48,5 M) quedan solo 0,2 % bajo el presupuesto, pero el EBITDA cae 41 % (USD 9,85 M → 5,77 M) y el resultado líquido 48 %.
2. Cinco líneas explican la mayor parte de la brecha y empeoran en cada trimestre: fletes (−USD 1,36 M), cancelaciones (−USD 675 mil), provisión PDD (−USD 670 mil), reentregas (−USD 515 mil) y gastos administrativos (−USD 260 mil).
3. El canal B2B supera el presupuesto en T1–T2 y queda bajo él en T3–T4 (−3,4 % y −5,7 %); D2C lo supera desde T2.
4. Por producto: SmartDesk (−4,2 %) y Silence (−5,8 %) bajo presupuesto; ErgoPro (+1,5 %) y Accesorios (+3,7 %) sobre él (hoja con alcance distinto: USD 47,4 M).
5. El margen EBITDA real sobre ingresos brutos es 11,9 % frente a 20,3 % presupuestado; en T4 cae a 7,5 %.

Detalle de anomalías y calidad de datos: [anomalias_y_calidad.md](anomalias_y_calidad.md). Proyección: [proyeccion.md](proyeccion.md).
""")
    arows = [[r["id"], r["partida"], r["periodo"], usd(r["presupuesto_usd"]), usd(r["real_usd"]), usd(r["desviacion_usd"]), pct(r["desviacion_pct"]), r["severidad"], r["clase"],
              r["interpretacion"], r["posible_causa"], r["evidencia"], r["confianza"], r["accion"]] for _, r in an.iterrows()]
    write("docs/ruta-4/analisis-financiero/anomalias_y_calidad.md", f"""
# Anomalías financieras y calidad de datos
{HEADER.format(d=TODAY)}
## Criterios de materialidad
- **Anual:** |Δ| ≥ USD 250.000 (≈ 0,5 % de los ingresos brutos reales y ≈ 4,3 % del EBITDA real), o |Δ%| ≥ 25 % con |Δ| ≥ USD 100.000 (evita marcar desviaciones porcentuales grandes en partidas pequeñas).
- **Trimestral:** |Δ| ≥ USD 100.000 y |Δ%| ≥ 20 %.
- **Severidad (solo desviaciones desfavorables):** Crítica si |Δ| ≥ USD 500 mil anual (250 mil trimestral) o Δ% ≤ −100 % con monto ≥ umbral alto; Alta si |Δ| ≥ USD 250 mil (150 mil) o Δ% ≤ −100 %; Media en el resto. Las favorables se marcan como informativas.
- Los subtotales (EBITDA, resultado) se clasifican como **indicadores de resultado**, para no duplicar el conteo de las partidas que los explican.

## Tabla de anomalías ({len(an)})
{md_table(["ID", "Partida", "Período", "Presupuesto", "Real", "Desviación", "%", "Severidad", "Clase", "Interpretación", "Posible causa", "Evidencia", "Confianza", "Acción recomendada"], arows)}

## Registro de incidencias y limitaciones de los datos ({len(qi)})
Estas son **diferencias de alcance, definición o formato**, no anomalías financieras. No se modificó ningún dato para "cuadrar" las fuentes.

{md_table(["ID", "Categoría", "Incidencia", "Detalle", "Tratamiento", "Relevancia"], qi.values.tolist())}
""")
    prow = []
    for k, lab in [("ingresos_b2b", "Ingresos B2B"), ("ingresos_d2c", "Ingresos D2C"), ("ingresos_brutos", "Ingresos brutos"), ("impuestos_ventas", "Impuestos sobre ventas"),
                   ("cancelaciones", "Cancelaciones"), ("ingresos_netos", "Ingresos netos"), ("cmv", "CMV"), ("utilidad_bruta", "Utilidad bruta"), ("fletes", "Fletes"),
                   ("reentregas", "Reentregas"), ("provision_pdd", "Provisión PDD"), ("opex_total", "OPEX total"), ("costos_totales", "Deducciones, costos y gastos"), ("ebitda", "EBITDA")]:
        prow.append([lab] + [usd(v) for v in pj[k]])
    prow.append(["Margen EBITDA / ingresos brutos"] + [f"{v * 100:.1f} %".replace(".", ",") for v in pj["margen_ebitda_s_brutos"]])
    notes = "\n".join(f"- **{s['nombre']}:** " + " ".join(s["notas"]) for s in scen)
    write("docs/ruta-4/analisis-financiero/proyeccion.md", f"""
# Proyección del próximo trimestre (T1 del año siguiente)
{HEADER.format(d=TODAY)}
**Método:** con solo cuatro observaciones trimestrales no se entrena ningún modelo de series temporales ni se afirma precisión estadística. Se parte del **T4 real** y se aplican tasas de crecimiento descriptivas y proporciones de costo explícitas. No se modela estacionalidad (no es estimable con un año).

{md_table(["Concepto (USD)"] + pj["escenario"].tolist(), prow)}

Referencia T4 real: ingresos brutos {usd(pl.loc['ing_bruto', 'T4_real'])}; EBITDA {usd(pl.loc['ebitda', 'T4_real'])} (margen 7,5 %).

## Supuestos
{notes}
- Comunes: impuestos sobre ventas 17,0 % de los ingresos brutos (observado en los 4 trimestres); CMV (materia prima + mano de obra) en la proporción real de T4 (43,5 %); gastos comerciales en la proporción de T4; gastos administrativos y marketing al monto de T4.

![Proyección](../../../assets/figures/fin_04_proyeccion_escenarios.png)

## Sensibilidad (escenario base, impacto en EBITDA trimestral)
{md_table(["Supuesto", "Impacto (−)", "Impacto (+)"], [[r.supuesto, usd(r.impacto_ebitda_menos), usd(r.impacto_ebitda_mas)] for r in sens.itertuples()])}

## Riesgos y limitaciones
- Si la tendencia de deterioro de T1→T4 continúa, el escenario base sería optimista: fletes y provisiones crecieron más rápido que los ingresos.
- El escenario optimista supone medidas rápidas sin IA (matriz de alzada, validación de despacho); no supone beneficios de IA en el trimestre.
- No hay datos por pedido, cliente ni mes; tampoco estacionalidad. Los montos en USD de impuestos brasileños son propios del caso simulado.
""")
    dd = pd.read_csv(DATA / "data_dictionary.csv")
    write("docs/ruta-4/analisis-financiero/diccionario_datos.md", f"""
# Diccionario de datos
{HEADER.format(d=TODAY)}
## Archivo fuente: 05_Finanzas_Presupuesto_vs_Real.xlsx
| Hoja | Filas × columnas útiles | Contenido | Tipos |
|---|---|---|---|
| Resultados_trimestrales | 19 líneas × 16 columnas | Estado de resultados por trimestre (presupuesto, real, variación %) y total anual | Números (USD) y proporciones; costos negativos |
| Ingresos_por_producto | 5 filas × 8 columnas | Ingresos anuales por línea de producto, margen bruto y cuello de botella | Montos numéricos; participación y margen como texto con "%" |
| Cuellos_de_botella_y_costos | 5 filas × 6 columnas | Indicadores operativos: meta, actual, desviación, impacto anual y causa | Texto con unidades (se extraen números) |

Valores faltantes: ninguno en las celdas de datos. Duplicados: ninguno. Fórmulas: 0.

## Archivos procesados (data/processed)
{md_table(["Archivo", "Campo", "Unidad", "Descripción"], dd.values.tolist())}
""")


EVIDENCE = [
    ("EV-001", "AI Canvas de los 3 casos de uso", "Versión textual (20 campos por caso) y visual de los AI Canvas", "docs/ruta-0/ai-canvas/AI_Canvas.md", "assets/figures/r0_01_ai_canvas_IA-1.png", "Python (matplotlib) + redacción asistida por Claude", "Ruta 0 · E1", "Revisar los supuestos de cada canvas"),
    ("EV-002", "Matriz Esfuerzo × Impacto", "Puntajes 1–5 ponderados con pesos explícitos, orden de implementación y dependencias", "docs/ruta-0/priorizacion-roi/priorizacion_roi_metricas.md", "assets/figures/r0_02_matriz_esfuerzo_impacto.png", "Python (src/taranis/roi.py)", "Ruta 0 · E2", "Puntajes = juicio experto, no mediciones"),
    ("EV-003", "Modelo de ROI con fórmulas", "Hoja Excel con supuestos editables y fórmulas vivas (3 iniciativas × 3 escenarios)", "docs/ruta-0/priorizacion-roi/Modelo_ROI_Taranis_Black.xlsx", "assets/figures/r0_03_roi_escenarios.png", "openpyxl; fórmulas recalculadas por motor independiente en pruebas", "Ruta 0 · E2", "Descargar y editar celdas amarillas"),
    ("EV-004", "Plan de métricas y gestión del cambio", "Métricas con línea base, meta, fórmula y responsable; plan ADKAR 30-60-90", "docs/ruta-0/gestion-del-cambio/plan_gestion_cambio.md", None, "Redacción asistida por Claude", "Ruta 0 · E2", "Criterios para ampliar, corregir o detener"),
    ("EV-005", "Política de IA responsable", "Política corporativa propuesta (LGPD, Ley 19.628, Ley 21.719, NIST AI RMF)", "docs/ruta-0/gobernanza/politica_ia_responsable.md", None, "Investigación de fuentes oficiales + Claude", "Ruta 0 · E3", "Propuesta académica, no asesoría jurídica"),
    ("EV-006", "Matriz de riesgos de IA", "9 riesgos con nivel inherente, controles, responsable y riesgo residual", "docs/ruta-0/gobernanza/matriz_riesgos.md", None, "Redacción asistida por Claude", "Ruta 0 · E3", "Escala probabilidad × impacto"),
    ("EV-007", "Matriz SIPOC", "SIPOC del flujo aprobación–facturación–despacho", "docs/ruta-4/sipoc/sipoc.md", "assets/figures/r4_01_sipoc.png", "Python (matplotlib)", "Ruta 4 · E1", "Basada en la matriz oficial del kit"),
    ("EV-008", "Diagrama de Ishikawa y 3 causas raíz", "6M con evidencias oficiales y priorización justificada", "docs/ruta-4/ishikawa/ishikawa.md", "assets/figures/r4_02_ishikawa.png", "Python (matplotlib)", "Ruta 4 · E1", "Distingue síntomas, causas e hipótesis"),
    ("EV-009", "Procesos AS-IS y TO-BE", "Mapeo actual con tiempos oficiales y flujo futuro con puntos de supervisión humana", "docs/ruta-4/procesos/procesos_as_is_to_be.md", "assets/figures/r4_04_proceso_to_be.png", "Python (matplotlib)", "Ruta 4 · E1", "TO-BE = propuesta, no implementada"),
    ("EV-010", "Análisis financiero verificado", "Estado de resultados, márgenes y puente EBITDA; 205/205 controles", "docs/ruta-4/analisis-financiero/informe_financiero.md", "assets/figures/fin_02_puente_ebitda.png", "Python (pandas) en Claude Code", "Ruta 4 · E2", "Cifras en USD del caso ficticio"),
    ("EV-011", "Anomalías e incidencias de datos", "35 desviaciones materiales con criterios y 17 incidencias de calidad/alcance", "docs/ruta-4/analisis-financiero/anomalias_y_calidad.md", "assets/figures/fin_03_tendencias_deterioro.png", "Python (src/taranis/finance.py)", "Ruta 4 · E2", "Anomalías ≠ errores de datos"),
    ("EV-012", "Proyección del próximo trimestre", "Escenarios conservador/base/optimista en USD con supuestos y sensibilidad", "docs/ruta-4/analisis-financiero/proyeccion.md", "assets/figures/fin_04_proyeccion_escenarios.png", "Python", "Ruta 4 · E2", "No es un pronóstico estadístico"),
    ("EV-013", "Dashboard funcional (7 vistas)", "Streamlit + Plotly ejecutado localmente; captura real", "dashboard/app.py", "evidencias/capturas/dashboard_1_resumen_1920x1080.png", "Streamlit; captura con Microsoft Edge (Playwright)", "Ruta 4 · E2", "Ejecutar run_dashboard.bat"),
    ("EV-014", "Simulador de ROI y escenarios", "Supuestos editables que recalculan ROI y proyección (capturas reales)", "dashboard/app.py", "evidencias/capturas/dashboard_6_roi_1366x768.png", "Streamlit", "Ruta 0 · E2 / Ruta 4 · E2", "Vistas 5 y 6 del dashboard"),
    ("EV-015", "Registro de prompts y uso de IA", "Prompt maestro, instrucciones operativas, modelo/herramienta, entradas, salidas, errores y correcciones", "prompts/registro_prompts.md", None, "Claude Code (Claude Opus 5.5)", "Ruta 4 · E2", "Declara qué se hizo y qué no"),
    ("EV-016", "Pruebas automatizadas e informe QA", "Pruebas pytest de datos, cálculos, ROI, Excel, dashboard y privacidad", "docs/qa/informe_qa.md", None, "pytest + Playwright", "Calidad", "Resultados reales de ejecución"),
    ("EV-017", "Supervisión humana (Human-in-the-Loop)", "Puntos de control humano en cada iniciativa y en el TO-BE", "docs/ruta-4/procesos/procesos_as_is_to_be.md#puntos-de-supervisión-humana-human-in-the-loop", "assets/figures/r4_04_proceso_to_be.png", "Diseño propio", "Ruta 0 · E1 / Ruta 4 · E1", "Diseño propuesto (violeta = decisión humana); la revisión del informe la hace el estudiante"),
    ("EV-018", "Repositorio reproducible", "Código, datos procesados, documentación y continuidad", "README.md", None, "Git + GitHub", "Todas", "Materiales originales del curso excluidos"),
]


def evidence_index():
    items = []
    for e in EVIDENCE:
        items.append({"id": e[0], "entregable": e[1], "descripcion": e[2], "archivo": e[3], "enlace": BLOB + e[3] if e[3] != "README.md" else REPO,
                      "captura": (BLOB + e[4]) if e[4] else None, "fecha": TODAY, "herramienta": e[5], "requisito": e[6], "nota": e[7],
                      "verificacion": "Archivo generado y verificado localmente; enlace público válido tras publicar en GitHub"})
    (ROOT / "evidencias").mkdir(exist_ok=True)
    (ROOT / "evidencias" / "indice_evidencias.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = [[i["id"], i["entregable"], i["descripcion"], f"[{i['archivo']}](../{i['archivo'].split('#')[0]})", i["fecha"], i["herramienta"],
             f"[ver](../{i['captura'].replace(BLOB, '')})" if i["captura"] else "—", i["nota"], i["requisito"], i["verificacion"]] for i in items]
    write("evidencias/INDICE_EVIDENCIAS.md", f"""
# Índice de evidencias
{HEADER.format(d=TODAY)}
Las visualizaciones `assets/figures/*` son **gráficos y diagramas propios generados por código**, no capturas de aplicaciones. Las imágenes `evidencias/capturas/*` son **capturas reales** del dashboard en ejecución local (Microsoft Edge vía Playwright, {TODAY}); su verificación automática está en `evidencias/capturas/verificacion_visual.json`.

{md_table(["ID", "Entregable", "Descripción", "Archivo", "Fecha", "Herramienta", "Captura", "Nota de uso", "Requisito", "Verificación"], rows)}

Distinción importante: el dashboard es una **demostración** con datos simulados; las iniciativas de IA son **propuestas** y no están implementadas en ninguna empresa real.
""")


def main():
    canvas_doc()
    roi_doc()
    change_doc()
    risk_doc()
    ruta4_docs()
    finance_docs()
    evidence_index()


if __name__ == "__main__":
    main()
