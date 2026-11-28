"""Genera las visualizaciones propias del proyecto (PNG) en assets/figures.

Son visualizaciones creadas por código a partir de data/processed y src/taranis/content.py;
no son capturas de pantalla de ninguna aplicación.
Uso: .venv\\Scripts\\python scripts\\build_figures.py
"""
from __future__ import annotations

import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from taranis import content as C  # noqa: E402

OUT = ROOT / "assets" / "figures"
DATA = ROOT / "data" / "processed"

# Paleta validada (scripts de la skill dataviz): teal / naranja / violeta; gris neutro para presupuesto
TEAL, ORANGE, VIOLET = "#00939f", "#dd5a26", "#6250d6"
GRAY, INK, INK2, MUTED, GRID = "#9aa3ab", "#0f1c24", "#3d4a54", "#6b7780", "#e3e7ea"
PETROL = "#12495a"
CRIT = "#b3261e"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight", "axes.titleweight": "bold",
    "axes.titlesize": 12, "axes.titlecolor": INK, "axes.titlelocation": "left",
})
FOOT = "Fuente: kit de datos simulados Taranis Black (empresa ficticia). Visualización propia generada con Python."


def usd_m(v, _=None):
    return f"{v / 1e6:,.1f} M".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_usd(v):
    s = f"{abs(v):,.0f}".replace(",", ".")
    return ("−" if v < 0 else "") + "USD " + s


def foot(fig, text=FOOT):
    fig.text(0.01, -0.02, text, fontsize=7.5, color=MUTED, ha="left")


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, facecolor="white")
    plt.close(fig)
    print("  ✓", name)


# --------------------------------------------------------------------------- financieros
def fig_revenue(pl):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8), sharey=False)
    for ax, key, title in [(axes[0], "ing_b2b", "Ingresos canal B2B"), (axes[1], "ing_d2c", "Ingresos canal D2C")]:
        r = pl.loc[key]
        q = ["T1", "T2", "T3", "T4"]
        x = range(4)
        b = [r[f"{t}_ppto"] for t in q]
        a = [r[f"{t}_real"] for t in q]
        ax.bar([i - 0.2 for i in x], b, width=0.38, color=GRAY, label="Presupuesto")
        ax.bar([i + 0.2 for i in x], a, width=0.38, color=TEAL, label="Real")
        for i, (bb, aa) in enumerate(zip(b, a)):
            d = (aa - bb) / bb
            ax.text(i + 0.2, aa * 1.01, f"{d:+.1%}".replace(".", ","), ha="center", va="bottom", fontsize=8,
                    color=INK2)
        ax.set_xticks(list(x), q)
        ax.yaxis.set_major_formatter(usd_m)
        ax.set_ylabel("USD")
        ax.set_title(title)
        ax.grid(axis="x", visible=False)
        ax.set_ylim(0, max(max(a), max(b)) * 1.15)
    axes[0].legend(frameon=False, loc="upper left")
    fig.suptitle("B2B pasa de superar el presupuesto (T1–T2) a quedar bajo él (T3–T4); D2C lo supera desde T2",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout()
    foot(fig)
    save(fig, "fin_01_ingresos_trimestrales.png")


def fig_bridge(bridge):
    df = bridge.copy()
    labels = {"ebitda_ppto": "EBITDA\npresup.", "ing_b2b": "Ingresos\nB2B", "ing_d2c": "Ingresos\nD2C",
              "impuestos": "Impuestos\nventas", "cancelaciones": "Cancela-\nciones", "cmv_mp": "Materia\nprima",
              "cmv_mo": "Mano de\nobra", "gx_comercial": "Gastos\ncomerc.", "gx_fletes": "Fletes",
              "gx_reentregas": "Reentregas", "gx_admin": "Admin. y\nsistemas", "gx_pdd": "Provisión\nPDD",
              "gx_marketing": "Marketing", "ebitda_real": "EBITDA\nreal"}
    fig, ax = plt.subplots(figsize=(12, 4.6))
    cum = 0
    for i, r in df.iterrows():
        k, v = r["key"], r["valor"]
        if k in ("ebitda_ppto", "ebitda_real"):
            ax.bar(i, v, color=PETROL, width=0.62)
            ax.text(i, v * 1.01, usd_m(v), ha="center", va="bottom", fontsize=8.5, color=INK, fontweight="bold")
            cum = v
            continue
        start = cum
        cum += v
        color = TEAL if v >= 0 else ORANGE
        ax.bar(i, v, bottom=start, color=color, width=0.62)
        if abs(v) >= 1:
            ax.text(i, max(start, cum) + 60_000, f"{v / 1e3:+,.0f} mil".replace(",", ".").replace("-", "−"), ha="center",
                    va="bottom", fontsize=7.5, color=INK2)
    ax.set_xticks(range(len(df)), [labels[k] for k in df["key"]], fontsize=8)
    ax.yaxis.set_major_formatter(usd_m)
    ax.set_ylabel("USD")
    ax.set_ylim(0, 11.2e6)
    ax.grid(axis="x", visible=False)
    ax.set_title("Puente EBITDA anual: de USD 9,85 M presupuestados a USD 5,77 M reales (−41 %)")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=TEAL, label="Desviación favorable"), Patch(color=ORANGE, label="Desviación desfavorable"),
                       Patch(color=PETROL, label="EBITDA")], frameon=False, loc="upper right", fontsize=8)
    fig.tight_layout()
    foot(fig)
    save(fig, "fin_02_puente_ebitda.png")


def fig_trends(pl):
    keys = [("gx_fletes", "Fletes"), ("gx_reentregas", "Reentregas"), ("gx_pdd", "Provisión PDD"),
            ("cancelaciones", "Cancelaciones"), ("gx_admin", "Admin. y sistemas")]
    fig, axes = plt.subplots(1, 5, figsize=(13, 3.2), sharey=False)
    for ax, (k, name) in zip(axes, keys):
        r = pl.loc[k]
        real = [-r[f"{q}_real"] / 1e3 for q in ["T1", "T2", "T3", "T4"]]
        bud = [-r[f"{q}_ppto"] / 1e3 for q in ["T1", "T2", "T3", "T4"]]
        ax.plot(range(4), bud, color=GRAY, lw=2, marker="o", ms=5, label="Presupuesto")
        ax.plot(range(4), real, color=ORANGE, lw=2, marker="o", ms=5, label="Real")
        ax.set_xticks(range(4), ["T1", "T2", "T3", "T4"])
        ax.set_title(name, fontsize=10)
        ax.text(3, real[-1], f" {real[-1]:,.0f}".replace(",", "."), va="center", fontsize=8, color=INK)
        ax.set_ylim(0, max(real) * 1.2)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Gasto trimestral (USD miles)")
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("Cinco líneas operativas empeoran su desviación en cada trimestre (T1 → T4)", x=0.01, ha="left",
                 fontsize=11, color=INK)
    fig.tight_layout()
    foot(fig)
    save(fig, "fin_03_tendencias_deterioro.png")


def fig_ops(ops):
    fig, axes = plt.subplots(1, 5, figsize=(13, 3.1))
    names = {"cierre_contable": "Cierre contable\n(días hábiles)", "homologacion_credito": "Homologación de\ncrédito (horas)",
             "fletes_emergencia": "Fletes de emergencia\n(% facturación)", "divergencia_facturacion": "Divergencias de\nfacturación (% NF-e)",
             "morosidad_90": "Morosidad > 90 días\n(% ingresos)"}
    for ax, (k, r) in zip(axes, ops.iterrows()):
        ax.barh([1, 0], [r["meta"], r["actual"]], color=[GRAY, ORANGE], height=0.55)
        ax.set_yticks([1, 0], ["Meta", "Actual"])
        for y, v in [(1, r["meta"]), (0, r["actual"])]:
            ax.text(v, y, f" {v:g}".replace(".", ","), va="center", fontsize=9, color=INK)
        ax.set_title(names[k], fontsize=9.5)
        ax.set_xlim(0, r["actual"] * 1.35)
        ax.grid(axis="y", visible=False)
        mult = r["actual"] / r["meta"]
        ax.set_xlabel(f"{mult:.1f}× la meta".replace(".", ","), fontsize=8.5, color=CRIT)
    fig.suptitle("Los cinco indicadores operativos están entre 2,8× y 13,6× por encima de su meta", x=0.01, ha="left",
                 fontsize=11, color=INK)
    fig.tight_layout()
    foot(fig)
    save(fig, "ops_01_indicadores_vs_meta.png")


def fig_projection(proj, pl):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    sc = proj["escenario"].tolist()
    colors = [ORANGE, TEAL, VIOLET]
    ax = axes[0]
    vals = proj["ingresos_brutos"].tolist()
    ax.bar(range(3), vals, color=colors, width=0.55)
    ax.axhline(pl.loc["ing_bruto", "T4_real"], color=INK2, lw=1.2, ls="--")
    ax.text(2.35, pl.loc["ing_bruto", "T4_real"], "T4 real", va="bottom", ha="right", fontsize=8, color=INK2)
    for i, v in enumerate(vals):
        ax.text(i, v * 1.01, usd_m(v), ha="center", va="bottom", fontsize=9)
    ax.set_xticks(range(3), sc)
    ax.yaxis.set_major_formatter(usd_m)
    ax.set_title("Ingresos brutos proyectados (próximo trimestre)", fontsize=10.5)
    ax.set_ylim(0, max(vals) * 1.18)
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    vals = proj["ebitda"].tolist()
    ax.bar(range(3), vals, color=colors, width=0.55)
    ax.axhline(pl.loc["ebitda", "T4_real"], color=INK2, lw=1.2, ls="--")
    ax.text(2.35, pl.loc["ebitda", "T4_real"], "T4 real", va="bottom", ha="right", fontsize=8, color=INK2)
    for i, (v, m) in enumerate(zip(vals, proj["margen_ebitda_s_brutos"])):
        ax.text(i, v * 1.01, f"{usd_m(v)}\n({m:.1%})".replace(".", ","), ha="center", va="bottom", fontsize=8.5)
    ax.set_xticks(range(3), sc)
    ax.yaxis.set_major_formatter(usd_m)
    ax.set_title("EBITDA proyectado y margen sobre ingresos brutos", fontsize=10.5)
    ax.set_ylim(0, max(vals) * 1.3)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    foot(fig, FOOT + " Escenarios con supuestos explícitos; no es un pronóstico estadístico.")
    save(fig, "fin_04_proyeccion_escenarios.png")


# --------------------------------------------------------------------------- Ruta 0
def fig_matrix(prio):
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    ax.axhline(3, color=GRAY, lw=1)
    ax.axvline(3, color=GRAY, lw=1)
    ax.set_xlim(1, 5)
    ax.set_ylim(1, 5)
    ax.set_ylim(1, 5.4)
    for (x, y, t) in [(1.1, 5.35, "VICTORIAS RÁPIDAS"), (4.9, 5.35, "PROYECTOS ESTRATÉGICOS"),
                      (1.1, 1.1, "MEJORAS INCREMENTALES"), (4.9, 1.1, "RECONSIDERAR")]:
        ax.text(x, y, t, fontsize=8, color=MUTED, va="top" if y > 3 else "bottom", ha="right" if x > 3 else "left", fontweight="bold")
    names = {c["codigo"]: c["nombre"] for c in C.CANVASES}
    colors = {"IA-1": TEAL, "IA-2": ORANGE, "IA-3": VIOLET}
    for _, r in prio.iterrows():
        ax.scatter(r["esfuerzo"], r["impacto"], s=260, color=colors[r["codigo"]], edgecolor="white", linewidth=2, zorder=3)
        short = {"IA-1": "Pedidos y precalificación crediticia", "IA-2": "Anomalías y conciliación",
                 "IA-3": "Copiloto comercial B2B"}.get(r["codigo"], names[r["codigo"]])
        label = f"{r['codigo']} · {short}\nImpacto {r['impacto']:.2f} · Esfuerzo {r['esfuerzo']:.2f}".replace(".", ",")
        off = {"IA-2": (14, -26), "IA-3": (-14, 26)}.get(r["codigo"], (14, -2))
        ax.annotate(label, (r["esfuerzo"], r["impacto"]), xytext=off, textcoords="offset points",
                    ha="right" if off[0] < 0 else "left", fontsize=8.4, color=INK, va="center",
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GRID))
    ax.set_xlabel("Esfuerzo ponderado (1 = bajo · 5 = alto)")
    ax.set_ylabel("Impacto ponderado (1 = bajo · 5 = alto)")
    ax.set_title("Matriz Esfuerzo × Impacto")
    ax.grid(False)
    order = " → ".join(prio["codigo"])
    fig.text(0.01, -0.04, f"Orden de implementación: {order}. Puntajes 1–5 asignados por criterio con pesos explícitos (juicio experto, no mediciones).",
             fontsize=7.5, color=MUTED)
    save(fig, "r0_02_matriz_esfuerzo_impacto.png")


def fig_roi(roi):
    fig, ax = plt.subplots(figsize=(10, 4))
    inis = ["IA-1", "IA-2", "IA-3"]
    sc = ["Conservador", "Base", "Optimista"]
    cols = [ORANGE, TEAL, VIOLET]
    for j, (s, c) in enumerate(zip(sc, cols)):
        vals = [roi[(roi.codigo == i) & (roi.escenario == s)]["beneficio_neto_anio1"].iloc[0] for i in inis]
        xs = [i + (j - 1) * 0.26 for i in range(3)]
        ax.bar(xs, vals, width=0.24, color=c, label=s)
        for x, v in zip(xs, vals):
            ax.text(x, v + (8000 if v >= 0 else -8000), f"{v / 1e3:,.0f}".replace(",", "."), ha="center",
                    va="bottom" if v >= 0 else "top", fontsize=7.5, color=INK2)
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(range(3), [f"{i}" for i in inis])
    ax.set_ylabel("Beneficio neto monetario año 1 (USD miles)")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1e3:,.0f}".replace(",", "."))
    ax.set_title("Beneficio neto monetario del año 1 por iniciativa y escenario")
    ax.legend(frameon=False, ncol=3, loc="upper right", fontsize=8.5)
    ax.grid(axis="x", visible=False)
    foot(fig, "Modelo propio con supuestos explícitos (data/processed/roi_assumptions.json). IA-3 no tiene beneficio monetario modelado: su valor es capacidad liberada, no ahorro de caja.")
    save(fig, "r0_03_roi_escenarios.png")


def fig_canvas(cv):
    fields = [("Problema", "problema"), ("Propuesta de valor", "propuesta_valor"), ("Usuarios y partes interesadas", "usuarios"),
              ("Datos necesarios", "datos"), ("Procesamiento", "procesamiento"), ("Resultados esperados", "resultados"),
              ("Tipo de IA y justificación", "justificacion_tecnologia"), ("Alternativa sin IA", "alternativas_sin_ia"),
              ("Riesgos", "riesgos"), ("Supervisión humana", "supervision"), ("Indicadores de éxito", "kpis"),
              ("Criterios de aceptación", "aceptacion")]
    fig = plt.figure(figsize=(16, 11.5))
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.set_xlim(0, 4)
    ax.set_ylim(0, 3.35)
    ax.add_patch(FancyBboxPatch((0.03, 3.05), 3.94, 0.26, boxstyle="round,pad=0.005,rounding_size=0.02", fc=PETROL, ec="none"))
    ax.text(0.08, 3.21, f"AI CANVAS · {cv['codigo']} — {cv['nombre']}", color="white", fontsize=15, fontweight="bold", va="center")
    ax.text(0.08, 3.11, f"Tipo de IA: {cv['tipo_ia']}", color="#cfe9ec", fontsize=9.5, va="center")
    for idx, (title, key) in enumerate(fields):
        col, row = idx % 4, idx // 4
        x0, y0 = 0.03 + col * 0.99, 2.03 - row * 0.99
        hl = key == "supervision"
        ax.add_patch(FancyBboxPatch((x0, y0), 0.95, 0.95, boxstyle="round,pad=0.005,rounding_size=0.02",
                                    fc="#e6f4f5" if hl else "#f5f7f8", ec=TEAL if hl else GRID, lw=1.6 if hl else 1))
        ax.text(x0 + 0.03, y0 + 0.91, title.upper(), fontsize=8.6, fontweight="bold", color=TEAL if hl else PETROL, va="top")
        tl = textwrap.wrap(cv[key], 44)
        if len(tl) > 16:
            tl = tl[:15] + [tl[15][:40] + "…"]
        ax.text(x0 + 0.03, y0 + 0.84, "\n".join(tl), fontsize=9.6, color=INK, va="top", linespacing=1.22)
    ax.text(0.03, 0.0, "Visualización propia del proyecto Taranis Black (empresa ficticia). Versión textual completa: docs/ruta-0/ai-canvas/.",
            fontsize=7.5, color=MUTED, va="bottom")
    save(fig, f"r0_01_ai_canvas_{cv['codigo']}.png")


# --------------------------------------------------------------------------- Ruta 4
def fig_ishikawa():
    fig, ax = plt.subplots(figsize=(16, 8.2))
    ax.axis("off")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 8.9)
    spine_y = 4.1
    ax.annotate("", xy=(12.2, spine_y), xytext=(0.4, spine_y), arrowprops=dict(arrowstyle="-|>", color=PETROL, lw=3))
    ax.add_patch(FancyBboxPatch((12.3, 2.9), 3.55, 2.4, boxstyle="round,pad=0.02,rounding_size=0.12", fc=PETROL, ec="none"))
    ax.text(14.07, 4.1, "\n".join(textwrap.wrap(C.ISHIKAWA_PROBLEM, 30)), color="white", fontsize=9.6, fontweight="bold",
            ha="center", va="center", linespacing=1.3)
    cats = list(C.ISHIKAWA.items())
    xs = [2.4, 6.2, 10.0]
    for i, (cat, causes) in enumerate(cats):
        top = i < 3
        x = xs[i % 3]
        y_end = 7.4 if top else 0.8
        ax.plot([x, x + 1.6], [y_end, spine_y], color=TEAL, lw=2)
        ax.add_patch(FancyBboxPatch((x - 1.05, y_end + (0.05 if top else -0.5)), 2.1, 0.45,
                                    boxstyle="round,pad=0.02,rounding_size=0.08", fc=TEAL, ec="none"))
        ax.text(x, y_end + (0.27 if top else -0.28), cat.upper(), color="white", fontsize=10, fontweight="bold", ha="center", va="center")
        n = len(causes)
        for j, cause in enumerate(causes):
            t = (j + 1) / (n + 1)
            cy = y_end + (spine_y - y_end) * t
            cx = x + 1.6 * t
            ax.plot([cx - 0.35, cx], [cy, cy], color=GRAY, lw=1)
            ax.text(cx - 0.4, cy, "\n".join(textwrap.wrap(cause, 34)), fontsize=7.8, color=INK, ha="right", va="center", linespacing=1.15)
    ax.text(0.2, 8.85, "Diagrama de Ishikawa (6M) — Aprobación de pedidos, facturación y despacho B2B", fontsize=13, fontweight="bold", color=INK, va="top")
    ax.text(0.2, 0.05, "Causas: evidencias oficiales del documento 06_Descripcion_del_proceso_operativo_SIPOC (auditorías internas simuladas). Visualización propia.",
            fontsize=7.5, color=MUTED)
    save(fig, "r4_02_ishikawa.png")


def fig_sipoc():
    heads = ["S · Proveedores", "I · Entradas", "P · Proceso", "O · Salidas", "C · Clientes"]
    fig, ax = plt.subplots(figsize=(16, 6.6))
    ax.axis("off")
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 6.6)
    ax.text(0.02, 6.5, "Matriz SIPOC — Aprobación de pedidos, facturación y despacho B2B", fontsize=13, fontweight="bold", color=INK, va="top")
    ax.text(0.02, 6.12, "Alcance: " + C.SIPOC_SCOPE, fontsize=9, color=INK2, va="top")
    for j, h in enumerate(heads):
        ax.add_patch(FancyBboxPatch((j + 0.02, 5.25), 0.96, 0.5, boxstyle="round,pad=0.005,rounding_size=0.04",
                                    fc=TEAL if j == 2 else PETROL, ec="none"))
        ax.text(j + 0.5, 5.5, h, color="white", fontweight="bold", ha="center", va="center", fontsize=10.5)
    for i, row in enumerate(C.SIPOC):
        y = 4.25 - i * 1.0
        for j, cell in enumerate(row):
            ax.add_patch(FancyBboxPatch((j + 0.02, y), 0.96, 0.9, boxstyle="round,pad=0.005,rounding_size=0.03",
                                        fc="#e6f4f5" if j == 2 else "#f5f7f8", ec=GRID))
            ax.text(j + 0.5, y + 0.45, "\n".join(textwrap.wrap(cell, 30)), ha="center", va="center", fontsize=8.6, color=INK)
    ax.text(0.02, 0.05, "Contenido basado en la matriz oficial del kit (normalizada al español). Visualización propia.", fontsize=7.5, color=MUTED)
    save(fig, "r4_01_sipoc.png")


def _flow(steps, title, name, colors, sub, foot_text):
    n = len(steps)
    cols = 5
    rows = (n + cols - 1) // cols
    fig, ax = plt.subplots(figsize=(16, 2.9 * rows + 1.2))
    ax.axis("off")
    H = 2.9 * rows + 1.2
    ax.set_xlim(0, 16)
    ax.set_ylim(0, H)
    ax.text(0.1, H - 0.15, title, fontsize=13, fontweight="bold", color=INK, va="top")
    ax.text(0.1, H - 0.6, sub, fontsize=9, color=INK2, va="top")
    w, h = 2.85, 2.25
    for i, (head, body, tag) in enumerate(steps):
        r, c = divmod(i, cols)
        x = 0.15 + c * 3.17
        y = H - 1.15 - (r + 1) * 2.7 + 0.2
        col = colors.get(tag, TEAL)
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#f5f7f8", ec=col, lw=1.6))
        ax.add_patch(FancyBboxPatch((x, y + h - 0.5), w, 0.5, boxstyle="round,pad=0.02,rounding_size=0.1", fc=col, ec=col))
        ax.text(x + 0.1, y + h - 0.25, "\n".join(textwrap.wrap(head, 32)), color="white", fontsize=8.2,
                fontweight="bold", va="center", linespacing=1.05)
        ax.text(x + 0.1, y + h - 0.62, "\n".join(textwrap.wrap(body, 38)[:11]), fontsize=7.0, color=INK, va="top",
                linespacing=1.18)
        if tag:
            ax.text(x + w - 0.08, y + 0.1, tag, fontsize=7, color=col, ha="right", va="bottom", fontweight="bold")
        if c < cols - 1 and i < n - 1:
            ax.annotate("", xy=(x + w + 0.3, y + h / 2), xytext=(x + w + 0.02, y + h / 2),
                        arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1.4))
    ax.text(0.1, 0.05, foot_text, fontsize=7.5, color=MUTED)
    save(fig, name)


def fig_as_is():
    steps = []
    for s in C.AS_IS:
        body = (f"Responsable: {s['responsable']}. Sistema: {s['sistema']}. Tiempo: {s['tiempo']}. "
                f"Espera: {s['espera']}. Retrabajo: {s['retrabajo']}. Riesgo: {s['riesgo']}.")
        steps.append((s["paso"], body, "Control: " + s["control"]))
    _flow(steps, "Proceso AS-IS (actual): propuesta firmada → despacho", "r4_03_proceso_as_is.png", {},
          "Tiempo total actual > 5 días hábiles (meta directiva: 24 horas hábiles). Solo se indican tiempos presentes en el kit.",
          "Fuente: documento 06 del kit (proceso descrito por la empresa ficticia). 'No disponible en el kit' = sin medición oficial; no se inventan duraciones.")


def fig_to_be():
    colors = {"IA + regla": TEAL, "IA + persona": TEAL, "Regla + IA": TEAL, "Persona": VIOLET, "Regla + persona": VIOLET,
              "Automatización + persona": VIOLET, "Persona + tablero": VIOLET, "Automatización + regla": PETROL, "Automatización": PETROL}
    steps = [(f"{n}. {h}", b, t) for n, h, b, t in C.TO_BE]
    _flow(steps, "Proceso TO-BE (propuesta futura, no implementada)", "r4_04_proceso_to_be.png", colors,
          "Color: teal = componente de IA; violeta = decisión o control humano; petróleo = automatización tradicional o reglas.",
          "Diseño propuesto para Taranis Black (empresa ficticia). El ERP heredado no tiene API: la carga es por archivo validado o RPA supervisada.")


def main():
    pl = pd.read_csv(DATA / "pl_wide.csv").set_index("key")
    fig_revenue(pl)
    fig_bridge(pd.read_csv(DATA / "ebitda_bridge.csv"))
    fig_trends(pl)
    fig_ops(pd.read_csv(DATA / "operations.csv").set_index("key"))
    fig_projection(pd.read_csv(DATA / "projection.csv"), pl)
    fig_matrix(pd.read_csv(DATA / "prioritization.csv"))
    fig_roi(pd.read_csv(DATA / "roi.csv"))
    for cv in C.CANVASES:
        fig_canvas(cv)
    fig_ishikawa()
    fig_sipoc()
    fig_as_is()
    fig_to_be()


if __name__ == "__main__":
    main()
