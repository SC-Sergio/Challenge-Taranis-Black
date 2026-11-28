"""Taranis Black — AI Business Intelligence (dashboard Streamlit).

Empresa ficticia. Muestra cálculos sobre los datos simulados del kit oficial. El panel NO ejecuta
modelos de IA en tiempo real: presenta análisis calculados con Python y resultados preparados con
asistencia de IA y revisados. Ejecutar:  run_dashboard.bat  (o)  streamlit run dashboard/app.py
"""
from __future__ import annotations

import sys
from dataclasses import asdict
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from taranis import content as C  # noqa: E402
from taranis import finance as F  # noqa: E402
from taranis import roi as R  # noqa: E402
from taranis.processed import MissingDataError, load_finance_processed, load_json, load_table  # noqa: E402

st.set_page_config(page_title="Taranis Black — AI Business Intelligence", page_icon="📊", layout="wide")

# Paleta validada para superficie oscura (skill dataviz): teal / naranja / violeta + gris de referencia
TEAL, ORANGE, VIOLET, GRAY = "#1aa3ad", "#e06a32", "#9085e9", "#8a96a0"
BG, CARD, INK, MUTED = "#0f171d", "#16222a", "#e8eef1", "#9fb0ba"

st.markdown(f"""
<style>
.stApp {{ background: {BG}; }}
section[data-testid="stSidebar"] {{ background: #0b1216; }}
h1, h2, h3, h4, p, li, label, .stMarkdown {{ color: {INK}; }}
.kpi {{ background: {CARD}; border: 1px solid #22323c; border-radius: 10px; padding: 14px 16px; height: 100%; }}
.kpi .t {{ color: {MUTED}; font-size: 0.80rem; text-transform: uppercase; letter-spacing: .04em; }}
.kpi .v {{ color: {INK}; font-size: 1.55rem; font-weight: 700; margin-top: 4px; }}
.kpi .d {{ font-size: 0.85rem; margin-top: 2px; }}
.bad {{ color: #ff9b73; }} .good {{ color: #5fd3da; }} .neutral {{ color: {MUTED}; }}
.note {{ background: #13262d; border-left: 3px solid {TEAL}; padding: 10px 14px; border-radius: 6px; color: {INK}; font-size: .9rem; }}
.warn {{ background: #2a1d14; border-left: 3px solid {ORANGE}; padding: 10px 14px; border-radius: 6px; color: {INK}; font-size: .9rem; }}
</style>""", unsafe_allow_html=True)


def usd(v: float, dec: int = 0) -> str:
    if v is None or pd.isna(v):
        return "n/d"
    s = f"{abs(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" if v < 0 else "") + "USD " + s


def usd_m(v: float) -> str:
    if v is None or pd.isna(v):
        return "n/d"
    return ("−" if v < 0 else "") + f"USD {abs(v) / 1e6:,.2f} M".replace(".", ",")


def pct(v: float, dec: int = 1) -> str:
    if v is None or pd.isna(v):
        return "n/d"
    return f"{v * 100:+.{dec}f} %".replace(".", ",").replace("-", "−")


def kpi(col, title: str, value: str, delta: str = "", cls: str = "neutral") -> None:
    col.markdown(f'<div class="kpi"><div class="t">{title}</div><div class="v">{value}</div>'
                 f'<div class="d {cls}">{delta}</div></div>', unsafe_allow_html=True)


def layout(fig: go.Figure, title: str, height: int = 360) -> go.Figure:
    fig.update_layout(title=dict(text=title, x=0, font=dict(size=15, color=INK)), height=height,
                      paper_bgcolor=CARD, plot_bgcolor=CARD, font=dict(color=INK, family="Segoe UI, Arial"),
                      margin=dict(l=10, r=10, t=50, b=10), legend=dict(orientation="h", y=-0.15, x=0),
                      hoverlabel=dict(bgcolor="#0b1216", font_color=INK), separators=",.")
    fig.update_xaxes(gridcolor="#22323c", zerolinecolor="#3a4a54")
    fig.update_yaxes(gridcolor="#22323c", zerolinecolor="#3a4a54")
    return fig


@st.cache_data
def load():
    fd = load_finance_processed()
    return {
        "fd": fd, "long": load_table("pl_long.csv"), "an": load_table("anomalies.csv"),
        "ops": load_table("operations.csv"), "prod": load_table("products.csv"), "bridge": load_table("ebitda_bridge.csv"),
        "margins": load_table("margins.csv"), "qi": load_table("quality_issues.csv"), "roi": load_table("roi.csv"),
        "prio": load_table("prioritization.csv"), "rates": load_json("cost_rates.json"), "summary": load_json("summary.json"),
    }


try:
    D = load()
except MissingDataError as e:
    st.error(f"No se encontraron los datos procesados. {e}")
    st.stop()

fd = D["fd"]
pl = fd.pl
QS = ["T1", "T2", "T3", "T4"]

st.sidebar.markdown("## 📊 Taranis Black\n**AI Business Intelligence**")
st.sidebar.caption("Identidad visual conceptual · empresa ficticia del Challenge ONE AI for Business G11")
VIEWS = ["1 · Resumen ejecutivo", "2 · Análisis financiero", "3 · Operaciones", "4 · Anomalías",
         "5 · Escenarios y proyección", "6 · Simulador de ROI", "7 · Gobernanza y metodología"]
try:  # permite abrir una vista directamente: ?vista=4
    _start = min(max(int(st.query_params.get("vista", 1)) - 1, 0), len(VIEWS) - 1)
except (TypeError, ValueError):
    _start = 0
view = st.sidebar.radio("Vista", VIEWS, index=_start)
st.sidebar.markdown("---")
st.sidebar.caption(f"Datos: kit simulado oficial · verificados {D['summary']['controles_ok']}/{D['summary']['controles_verificacion']} controles · USD")

# ====================================================================== 1. Resumen ejecutivo
if view.startswith("1"):
    st.title("Resumen ejecutivo")
    st.caption("Año completo (T1–T4), valores reales frente a presupuesto. Fuente: 05_Finanzas_Presupuesto_vs_Real.xlsx (ficticio).")
    cols = st.columns(4)
    for col, (k, t) in zip(cols, [("ing_bruto", "Ingresos brutos"), ("ing_neto", "Ingresos netos"), ("ebitda", "EBITDA"),
                                  ("lucro_liquido", "Resultado líquido")]):
        b, a = pl.loc[k, "anual_ppto"], pl.loc[k, "anual_real"]
        dv, dp = F.variance(b, a)
        kpi(col, t, usd_m(a), f"{pct(dp)} vs presupuesto ({usd_m(b)})", "bad" if dv < 0 else "good")
    st.write("")
    cols = st.columns(5)
    ops = D["ops"].set_index("key")
    names = {"cierre_contable": ("Cierre contable", "días"), "homologacion_credito": ("Homologación crédito", "h"),
             "fletes_emergencia": ("Fletes emergencia", "%"), "divergencia_facturacion": ("Divergencia facturación", "%"),
             "morosidad_90": ("Morosidad > 90 días", "%")}
    for col, (k, (t, u)) in zip(cols, names.items()):
        r = ops.loc[k]
        kpi(col, t, f"{r['actual']:g} {u}".replace(".", ","), f"Meta {r['meta']:g} {u} · {r['actual'] / r['meta']:.1f}× la meta".replace(".", ","), "bad")
    st.write("")
    c1, c2 = st.columns([3, 2])
    with c1:
        b = D["bridge"]
        measure = ["absolute"] + ["relative"] * (len(b) - 2) + ["total"]
        short = {"ebitda_ppto": "EBITDA ppto.", "ing_b2b": "Ingresos B2B", "ing_d2c": "Ingresos D2C", "impuestos": "Impuestos",
                 "cancelaciones": "Cancelaciones", "cmv_mp": "Materia prima", "cmv_mo": "Mano de obra", "gx_comercial": "G. comerciales",
                 "gx_fletes": "Fletes", "gx_reentregas": "Reentregas", "gx_admin": "Admin./sistemas", "gx_pdd": "Provisión PDD",
                 "gx_marketing": "Marketing", "ebitda_real": "EBITDA real"}
        fig = go.Figure(go.Waterfall(x=[short.get(k, k) for k in b["key"]], y=b["valor"], measure=measure,
                                     increasing=dict(marker_color=TEAL), decreasing=dict(marker_color=ORANGE),
                                     totals=dict(marker_color="#2f6f80"), connector=dict(line=dict(color="#3a4a54")),
                                     hovertemplate="%{x}<br>USD %{y:,.0f}<extra></extra>"))
        fig.update_xaxes(tickangle=-40)
        st.plotly_chart(layout(fig, "Puente EBITDA anual: presupuesto → real", 430), width="stretch")
    with c2:
        st.markdown("#### Principales alertas")
        an = D["an"]
        top = an[(an.periodo == "anual") & (an.clase.str.contains("partida")) & (an.direccion == "Desfavorable")].head(6)
        for _, r in top.iterrows():
            st.markdown(f"🔴 **{r['severidad']} · {r['partida']}** — {usd(r['desviacion_usd'])} ({pct(r['desviacion_pct'], 0)})")
        st.markdown("#### Hallazgos")
        st.markdown(
            "- El EBITDA real (USD 5,77 M) queda **41 % bajo** el presupuesto aunque los ingresos brutos solo caen 0,2 %.\n"
            "- La brecha se explica por fletes (−USD 1,36 M), cancelaciones (−USD 675 mil), provisión PDD (−USD 670 mil) y reentregas (−USD 515 mil).\n"
            "- Esas líneas **empeoran en cada trimestre**: el problema es operativo y creciente, no comercial.\n"
            "- Prioridad recomendada: matriz de alzada + ingreso validado de pedidos (IA-1).")

# ====================================================================== 2. Análisis financiero
elif view.startswith("2"):
    st.title("Análisis financiero")
    lp = D["long"]
    lines = pl[pl.tipo != "subtotal"]["etiqueta"].tolist() + pl[pl.tipo == "subtotal"]["etiqueta"].tolist()
    c1, c2 = st.columns([2, 1])
    sel = c1.multiselect("Partidas", lines, default=["Ingresos brutos totales", "EBITDA", "Fletes y logística de entrega (CD)"])
    per = c2.multiselect("Trimestres", QS, default=QS)
    if not sel or not per:
        st.warning("Selecciona al menos una partida y un trimestre.")
    else:
        df = lp[lp.etiqueta.isin(sel) & lp.periodo.isin(per)]
        for name in sel:
            d = df[df.etiqueta == name]
            fig = go.Figure()
            fig.add_bar(x=d["periodo"], y=d["presupuesto"].abs(), name="Presupuesto", marker_color=GRAY,
                        hovertemplate="Presupuesto %{x}: USD %{y:,.0f}<extra></extra>")
            fig.add_bar(x=d["periodo"], y=d["real"].abs(), name="Real", marker_color=TEAL,
                        customdata=d["desv_pct"] * 100, hovertemplate="Real %{x}: USD %{y:,.0f}<br>Desviación %{customdata:+.1f} %<extra></extra>")
            fig.update_layout(barmode="group", bargap=0.35)
            st.plotly_chart(layout(fig, f"{name} (valor absoluto, USD)", 300), width="stretch")
        tab = df[["etiqueta", "periodo", "presupuesto", "real", "desv_abs", "desv_pct"]].copy()
        tab.columns = ["Partida", "Período", "Presupuesto (USD)", "Real (USD)", "Desviación (USD)", "Desviación (%)"]
        tab["Desviación (%)"] = (tab["Desviación (%)"] * 100).round(1)
        st.dataframe(tab, width="stretch", hide_index=True)
    st.markdown("#### Ingresos por canal y por producto")
    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        for k, n, col in [("ing_b2b", "B2B", TEAL), ("ing_d2c", "D2C", VIOLET)]:
            fig.add_scatter(x=QS, y=[pl.loc[k, f"{q}_real"] for q in QS], name=f"{n} real", line=dict(color=col, width=2), mode="lines+markers")
            fig.add_scatter(x=QS, y=[pl.loc[k, f"{q}_ppto"] for q in QS], name=f"{n} presupuesto", line=dict(color=col, width=1.5, dash="dot"), mode="lines")
        st.plotly_chart(layout(fig, "Ingresos trimestrales por canal (USD)", 330), width="stretch")
    with c2:
        pr = D["prod"]
        pr = pr[pr.key != "total"]
        fig = go.Figure()
        fig.add_bar(y=pr["producto"], x=pr["ppto_anual"], name="Presupuesto", orientation="h", marker_color=GRAY)
        fig.add_bar(y=pr["producto"], x=pr["real_anual"], name="Real", orientation="h", marker_color=TEAL,
                    customdata=pr["var_pct_excel"] * 100, hovertemplate="%{y}: USD %{x:,.0f} (%{customdata:+.1f} %)<extra></extra>")
        fig.update_layout(barmode="group")
        st.plotly_chart(layout(fig, "Ingresos anuales por línea de producto (USD)", 330), width="stretch")
        st.markdown('<div class="warn">La hoja por producto suma USD 47,4 M reales frente a USD 48,5 M del estado de resultados: alcances distintos (ver incidencia DQ-01). No se mezclan.</div>', unsafe_allow_html=True)
    st.markdown("#### Márgenes")
    m = D["margins"]
    m = m[m.periodo.isin(QS)]
    fig = go.Figure()
    for esc, col, dash in [("Presupuesto", GRAY, "dot"), ("Real", TEAL, "solid")]:
        d = m[m.escenario == esc]
        fig.add_scatter(x=d["periodo"], y=d["margen_ebitda_s_brutos"] * 100, name=f"Margen EBITDA {esc.lower()}", line=dict(color=col, dash=dash, width=2))
    fig.update_yaxes(ticksuffix=" %")
    st.plotly_chart(layout(fig, "Margen EBITDA sobre ingresos brutos", 300), width="stretch")

# ====================================================================== 3. Operaciones
elif view.startswith("3"):
    st.title("Operaciones")
    ops = D["ops"]
    for _, r in ops.iterrows():
        c1, c2 = st.columns([2, 3])
        with c1:
            fig = go.Figure()
            fig.add_bar(y=["Actual", "Meta"], x=[r["actual"], r["meta"]], orientation="h", marker_color=[ORANGE, GRAY],
                        hovertemplate="%{y}: %{x}<extra></extra>")
            st.plotly_chart(layout(fig, r["metrica"], 190), width="stretch")
        with c2:
            st.markdown(f"**Actual:** {r['actual_texto']} · **Meta:** {r['meta_texto']} · **Desviación:** {r['desviacion_texto']}")
            st.markdown(f"**Impacto anual estimado (dato del kit):** {r['impacto_texto']}")
            st.markdown(f"**Causa identificada en el kit:** {r['causa_raiz']}")
    st.markdown('<div class="warn">Los impactos anuales son estimaciones de la hoja Cuellos_de_botella_y_costos y <b>no son aditivos</b>: incluyen ventas perdidas (no utilidad) y la provisión total de morosidad (no el exceso).</div>', unsafe_allow_html=True)
    st.markdown("#### Proceso AS-IS: principales cuellos de botella")
    st.dataframe(pd.DataFrame(C.AS_IS).rename(columns=str.capitalize), width="stretch", hide_index=True)
    st.markdown("#### Tres causas raíz prioritarias")
    for rc in C.ROOT_CAUSES:
        st.markdown(f"**{rc['n']}. {rc['causa']}** — {rc['evidencia']}")

# ====================================================================== 4. Anomalías
elif view.startswith("4"):
    st.title("Anomalías financieras")
    st.markdown('<div class="note"><b>Criterios de materialidad.</b> Anual: |Δ| ≥ USD 250 mil (≈0,5 % de ingresos y ≈4 % del EBITDA real) o |Δ%| ≥ 25 % con |Δ| ≥ USD 100 mil. '
                'Trimestral: |Δ| ≥ USD 100 mil y |Δ%| ≥ 20 %. Severidad: Crítica si |Δ| ≥ USD 500 mil anual (250 mil trimestral) o Δ% ≤ −100 % con monto relevante; Alta si |Δ| ≥ USD 250 mil (150 mil) o Δ% ≤ −100 %.</div>', unsafe_allow_html=True)
    an = D["an"]
    c1, c2, c3 = st.columns(3)
    sev = c1.multiselect("Severidad", an.severidad.unique().tolist(), default=[s for s in an.severidad.unique() if s != "Informativa (favorable)"])
    per = c2.multiselect("Período", ["anual"] + QS, default=["anual"] + QS)
    cls = c3.multiselect("Clase", an.clase.unique().tolist(), default=[c for c in an.clase.unique() if "partida" in c])
    f = an[an.severidad.isin(sev) & an.periodo.isin(per) & an.clase.isin(cls)]
    st.caption(f"{len(f)} de {len(an)} anomalías")
    if f.empty:
        st.info("No hay anomalías con los filtros seleccionados.")
    else:
        show = f[["id", "partida", "periodo", "presupuesto_usd", "real_usd", "desviacion_usd", "desviacion_pct", "severidad", "interpretacion", "posible_causa", "confianza", "accion"]].copy()
        show["desviacion_pct"] = (show["desviacion_pct"] * 100).round(1)
        show.columns = ["ID", "Partida", "Período", "Presupuesto (USD)", "Real (USD)", "Desviación (USD)", "Desviación (%)", "Severidad", "Interpretación", "Posible causa", "Confianza", "Acción recomendada"]
        st.dataframe(show, width="stretch", hide_index=True, height=420)
    st.markdown("#### Errores y limitaciones de calidad de datos (no son anomalías financieras)")
    st.dataframe(D["qi"][["id", "incidencia", "detalle", "tratamiento", "relevancia"]], width="stretch", hide_index=True)

# ====================================================================== 5. Escenarios
elif view.startswith("5"):
    st.title("Escenarios y proyección del próximo trimestre")
    st.markdown('<div class="warn">Con solo cuatro trimestres no se entrena un modelo de series temporales ni se afirma precisión estadística. '
                'La proyección parte del T4 real y aplica supuestos explícitos y editables. No incorpora estacionalidad (no estimable con un año).</div>', unsafe_allow_html=True)
    scen = F.default_scenarios(fd)
    names = [s.nombre for s in scen]
    choice = st.radio("Escenario de partida", names, index=1, horizontal=True)
    s0 = scen[names.index(choice)]
    c1, c2, c3, c4 = st.columns(4)
    g_b2b = c1.slider("Crecimiento B2B vs T4 (%)", -15.0, 15.0, round(s0.crec_b2b * 100, 1), 0.5) / 100
    g_d2c = c2.slider("Crecimiento D2C vs T4 (%)", -15.0, 25.0, round(s0.crec_d2c * 100, 1), 0.5) / 100
    rec = c3.slider("Recuperación de la brecha operativa (%)", 0, 100, int(s0.recuperacion_operativa * 100), 5) / 100
    tax = c4.slider("Impuestos sobre ventas (% ingresos)", 10.0, 25.0, 17.0, 0.5) / 100
    custom = F.ProjectionAssumptions("Personalizado", crec_b2b=g_b2b, crec_d2c=g_d2c, recuperacion_operativa=rec, tasa_impuestos_ventas=tax)
    res = F.project_next_quarter(fd, custom)
    cols = st.columns(4)
    kpi(cols[0], "Ingresos brutos", usd_m(res["ingresos_brutos"]), f"T4 real {usd_m(pl.loc['ing_bruto', 'T4_real'])}")
    kpi(cols[1], "Costos totales", usd_m(res["costos_totales"]), "Deducciones + CMV + OPEX")
    kpi(cols[2], "EBITDA", usd_m(res["ebitda"]), f"T4 real {usd_m(pl.loc['ebitda', 'T4_real'])}", "good" if res["ebitda"] >= pl.loc["ebitda", "T4_real"] else "bad")
    kpi(cols[3], "Margen EBITDA", f"{res['margen_ebitda_s_brutos'] * 100:.1f} %".replace(".", ","), "sobre ingresos brutos")
    tbl = F.projection_table(fd, scen + [custom])
    fig = go.Figure()
    fig.add_bar(x=tbl["escenario"], y=tbl["ebitda"], marker_color=[ORANGE, TEAL, VIOLET, GRAY],
                hovertemplate="%{x}: USD %{y:,.0f}<extra></extra>")
    fig.add_hline(y=pl.loc["ebitda", "T4_real"], line_dash="dash", line_color=MUTED, annotation_text="T4 real")
    st.plotly_chart(layout(fig, "EBITDA proyectado por escenario (USD)", 320), width="stretch")
    t = tbl.set_index("escenario")[["ingresos_brutos", "ingresos_netos", "utilidad_bruta", "fletes", "provision_pdd", "opex_total", "ebitda", "margen_ebitda_s_brutos"]].T
    st.dataframe(t.style.format(lambda v: f"{v:,.0f}" if abs(v) > 1 else f"{v:.1%}"), width="stretch")
    with st.expander("Supuestos de los escenarios predefinidos"):
        for s in scen:
            st.markdown(f"**{s.nombre}**")
            for n in s.notas:
                st.markdown(f"- {n}")
    st.markdown("#### Sensibilidad del EBITDA (escenario base)")
    sens = F.sensitivity(fd)
    fig = go.Figure()
    fig.add_bar(y=sens["supuesto"], x=sens["impacto_ebitda_menos"], orientation="h", name="Supuesto −", marker_color=ORANGE)
    fig.add_bar(y=sens["supuesto"], x=sens["impacto_ebitda_mas"], orientation="h", name="Supuesto +", marker_color=TEAL)
    fig.update_layout(barmode="overlay")
    st.plotly_chart(layout(fig, "Cambio en EBITDA trimestral (USD)", 300), width="stretch")

# ====================================================================== 6. ROI
elif view.startswith("6"):
    st.title("Simulador de ROI")
    st.markdown('<div class="warn">Todos los valores son <b>supuestos académicos</b>. El ROI principal usa solo beneficios monetarios (reducción de pérdidas del kit). '
                'Las horas liberadas son capacidad, no ahorro salarial garantizado.</div>', unsafe_allow_html=True)
    rates = D["rates"]
    inis = R.default_initiatives(rates["costo_hora_finanzas"], rates["costo_hora_comercial"], rates["comercial_n"])
    c1, c2 = st.columns(2)
    code = c1.selectbox("Iniciativa", [f"{i.codigo} · {i.nombre}" for i in inis])
    ini = inis[[i.codigo for i in inis].index(code.split(" · ")[0])]
    sc_name = c2.radio("Escenario base", [s.nombre for s in ini.escenarios], index=1, horizontal=True)
    s = ini.escenarios[[x.nombre for x in ini.escenarios].index(sc_name)]
    c1, c2, c3 = st.columns(3)
    inv = c1.number_input("Inversión inicial (USD)", 0.0, 2_000_000.0, float(s.inversion_inicial), 5_000.0)
    rec = c2.number_input("Costo recurrente anual (USD)", 0.0, 1_000_000.0, float(s.costo_recurrente_anual), 1_000.0)
    cap = c3.number_input("Capacitación (USD)", 0.0, 200_000.0, float(s.capacitacion), 1_000.0)
    c1, c2, c3 = st.columns(3)
    adop = c1.slider("Adopción (%)", 0, 100, int(s.adopcion * 100), 5) / 100
    months = c2.slider("Meses en operación en el año 1", 0, 12, s.meses_operacion_anio1)
    hours = c3.number_input("Horas ahorradas anuales (adopción plena)", 0.0, 100_000.0, float(round(s.horas_ahorradas_anuales)), 50.0)
    captura = {}
    if s.captura:
        st.markdown("**Captura de cada bolsa de pérdida (con adopción plena)**")
        cols = st.columns(len(s.captura))
        for col, (p, v) in zip(cols, s.captura.items()):
            captura[p] = col.slider(f"{p} ({usd(R.LOSS_POOLS[p]['usd'])}/año)", 0, 100, int(v * 100), 5) / 100
    s2 = R.Scenario(sc_name, inv, rec, cap, adop, months, captura, hours, s.costo_hora)
    r = R.evaluate(s2)
    cols = st.columns(4)
    kpi(cols[0], "Beneficio monetario año 1", usd(r["beneficio_monetario_anio1"]))
    kpi(cols[1], "Beneficio neto año 1", usd(r["beneficio_neto_anio1"]), "", "good" if r["beneficio_neto_anio1"] >= 0 else "bad")
    kpi(cols[2], "ROI año 1", "n/d" if pd.isna(r["roi_anio1_pct"]) else f"{r['roi_anio1_pct']:.1f} %".replace(".", ","), "", "good" if r["roi_anio1_pct"] >= 0 else "bad")
    kpi(cols[3], "Recuperación", "No se recupera" if pd.isna(r["payback_meses"]) else f"{r['payback_meses']:.1f} meses".replace(".", ","), "a adopción plena; excluye la rampa del año 1")
    st.write("")
    cols = st.columns(3)
    kpi(cols[0], "Horas liberadas año 1", f"{r['horas_liberadas_anio1']:,.0f} h".replace(",", "."))
    kpi(cols[1], "Valor de capacidad (no caja)", usd(r["valor_capacidad_liberada"]))
    kpi(cols[2], "ROI ampliado con capacidad", "n/d" if pd.isna(r["roi_ampliado_con_capacidad_pct"]) else f"{r['roi_ampliado_con_capacidad_pct']:.1f} %".replace(".", ","), "indicativo: puede solapar el ahorro de horas extras")
    if not s.captura:
        st.info("Esta iniciativa no tiene beneficio monetario modelado (el aumento de conversión no es estimable con el kit): su ROI monetario es −100 % por definición; su valor es capacidad liberada.")
    with st.expander("Supuestos de la iniciativa"):
        for n in ini.supuestos:
            st.markdown(f"- {n}")
    st.markdown("#### Comparación de escenarios predefinidos")
    roi = D["roi"]
    st.dataframe(roi[["codigo", "escenario", "costos_totales_anio1", "beneficio_monetario_anio1", "beneficio_neto_anio1", "roi_anio1_pct", "payback_meses", "valor_capacidad_liberada"]].round(1),
                 width="stretch", hide_index=True)
    st.markdown("#### Matriz Esfuerzo × Impacto")
    pr = D["prio"]
    fig = go.Figure()
    for (_, row), col in zip(pr.iterrows(), [TEAL, VIOLET, ORANGE]):
        fig.add_scatter(x=[row["esfuerzo"]], y=[row["impacto"]], mode="markers+text", text=[row["codigo"]], textposition="top center",
                        marker=dict(size=18, color=col), name=f"{row['codigo']} · {row['cuadrante']}")
    fig.add_hline(y=3, line_color=MUTED)
    fig.add_vline(x=3, line_color=MUTED)
    fig.update_xaxes(range=[1, 5], title="Esfuerzo ponderado")
    fig.update_yaxes(range=[1, 5.2], title="Impacto ponderado")
    st.plotly_chart(layout(fig, "Priorización (puntajes 1–5 ponderados; juicio experto)", 380), width="stretch")

# ====================================================================== 7. Gobernanza
else:
    st.title("Gobernanza y metodología")
    st.markdown(f"""
<div class="note"><b>Declaración.</b> Taranis Black es una <b>empresa ficticia</b> creada para el Challenge ONE AI for Business G11 (Oracle Next Education + Alura Latam).
La identidad visual de este panel es conceptual y no representa ninguna marca real.</div>""", unsafe_allow_html=True)
    st.markdown("""
#### Procedencia de los datos
- `05_Finanzas_Presupuesto_vs_Real.xlsx`: estado de resultados trimestral, ingresos por producto e indicadores operativos.
- `06_Descripcion_del_proceso_operativo_SIPOC.docx`: proceso AS-IS, SIPOC y evidencias 6M.
- `04_Base_de_colaboradores_People_Analytics.xlsx`: solo salarios **agregados** para estimar costo por hora.

#### Observado vs estimado vs supuesto
| Tipo | Ejemplos |
|---|---|
| **Observado** (dato del kit) | Ingresos, EBITDA, gastos por línea, indicadores operativos actuales y metas |
| **Estimación del kit** | Impactos anuales de la hoja 3 (USD 1,25 M pedidos cancelados, USD 960 mil fletes…) |
| **Cálculo propio** | Variaciones, márgenes, puente EBITDA, anomalías (con criterios explícitos) |
| **Supuesto propio** | Escenarios de proyección, costos de implementación, tasas de captura, adopción |

#### Definiciones
- **Variación %** = (Real − Presupuesto) / |Presupuesto|; positivo = favorable (también en costos, que tienen signo negativo).
- **Margen EBITDA** = EBITDA / ingresos brutos (también se informa sobre ingresos netos).
- **ROI** = (Beneficios − Costos) / Costos × 100; **período de recuperación** = inversión inicial / flujo neto mensual positivo.

#### Uso de IA
- El análisis, el código y los textos fueron elaborados con asistencia de **Claude (Anthropic) en Claude Code**, con revisión y verificación automatizada de cálculos (pruebas `pytest`).
- Este panel **no ejecuta IA en tiempo real**: muestra cálculos deterministas en Python sobre datos procesados.
- Las decisiones de crédito, facturación, pagos o comunicaciones externas requieren siempre aprobación humana.

#### Limitaciones
- Solo 4 trimestres agregados: no hay datos transaccionales ni por cliente.
- Diferencias de alcance entre hojas (ver tabla de incidencias en la vista 4).
- Los escenarios y el ROI son ilustrativos y académicos; no constituyen asesoría financiera ni un pronóstico.
""")
    st.markdown("#### Riesgos principales de IA y controles")
    risks = pd.DataFrame(C.RISKS, columns=["Riesgo", "Prob.", "Impacto", "Medidas preventivas", "Control", "Responsable", "Prob. res.", "Imp. res.", "Seguimiento"])
    risks.insert(3, "Nivel inherente", risks["Prob."] * risks["Impacto"])
    risks.insert(9, "Nivel residual", risks["Prob. res."] * risks["Imp. res."])
    st.dataframe(risks, width="stretch", hide_index=True)
    st.caption(f"Fecha de elaboración: {D['summary']['generado']} · Panel generado el {date.today().isoformat()}")
