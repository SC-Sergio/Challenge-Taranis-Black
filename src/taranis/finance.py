"""Cálculos financieros: variaciones, verificación de subtotales, márgenes, anomalías y proyección.

Convención de signos (idéntica a la del Excel original, verificada):
- Los costos y deducciones se registran con signo negativo.
- Variación absoluta = Real − Presupuesto.
- Variación % = (Real − Presupuesto) / |Presupuesto|.
- Una variación positiva es FAVORABLE al resultado; negativa es DESFAVORABLE (también en costos).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict

import pandas as pd

from .data import QUARTERS, SUBTOTALS, FinanceData

PERIODS = QUARTERS + ["anual"]


# ---------------------------------------------------------------- utilidades básicas
def safe_div(num: float, den: float) -> float:
    """División segura: devuelve NaN si el denominador es 0 o NaN."""
    if den is None or num is None:
        return float("nan")
    try:
        if den == 0 or math.isnan(den) or math.isnan(num):
            return float("nan")
    except TypeError:
        return float("nan")
    return num / den


def variance(budget: float, actual: float) -> tuple[float, float]:
    """Devuelve (variación absoluta, variación %) con la convención del Excel."""
    return actual - budget, safe_div(actual - budget, abs(budget))


# ---------------------------------------------------------------- tablas derivadas
def long_pl(fd: FinanceData) -> pd.DataFrame:
    """Estado de resultados en formato largo: una fila por línea y período."""
    out = []
    for key, r in fd.pl.iterrows():
        for p in PERIODS:
            b, a = r[f"{p}_ppto"], r[f"{p}_real"]
            dv, dp = variance(b, a)
            out.append({"key": key, "etiqueta": r["etiqueta"], "tipo": r["tipo"], "periodo": p,
                        "presupuesto": b, "real": a, "desv_abs": dv, "desv_pct": dp})
    return pd.DataFrame(out)


@dataclass
class CheckResult:
    control: str
    linea: str
    periodo: str
    esperado: float
    calculado: float
    diferencia: float
    ok: bool


def verify_workbook(fd: FinanceData, tol_abs: float = 0.5, tol_pct: float = 1e-9) -> pd.DataFrame:
    """Recalcula subtotales, totales anuales y variaciones % y los compara con el Excel."""
    pl = fd.pl
    checks: list[CheckResult] = []
    for col_kind in ("ppto", "real"):
        # subtotales por trimestre y anual
        for p in PERIODS:
            col = f"{p}_{col_kind}"
            for sub, comps in SUBTOTALS.items():
                calc = float(sum(pl.loc[c, col] for c in comps))
                exp = float(pl.loc[sub, col])
                checks.append(CheckResult("subtotal", sub, col, exp, calc, calc - exp, abs(calc - exp) <= tol_abs))
        # total anual = suma trimestral
        for key in pl.index:
            calc = float(sum(pl.loc[key, f"{q}_{col_kind}"] for q in QUARTERS))
            exp = float(pl.loc[key, f"anual_{col_kind}"])
            checks.append(CheckResult("total_anual", key, col_kind, exp, calc, calc - exp, abs(calc - exp) <= tol_abs))
    # variaciones %
    for key in pl.index:
        for p in PERIODS:
            _, calc = variance(pl.loc[key, f"{p}_ppto"], pl.loc[key, f"{p}_real"])
            exp = float(fd.pl_excel_var.loc[key, f"{p}_var"])
            ok = (math.isnan(calc) and math.isnan(exp)) or abs(calc - exp) <= tol_pct
            checks.append(CheckResult("variacion_pct", key, p, exp, calc, calc - exp, ok))
    # impuesto a la renta implícito (34 % sobre resultado antes de impuestos)
    for p in PERIODS:
        for k in ("ppto", "real"):
            ebt = pl.loc["ebitda", f"{p}_{k}"] + pl.loc["gx_financieros", f"{p}_{k}"]
            rate = safe_div(-pl.loc["ir_csll", f"{p}_{k}"], ebt)
            checks.append(CheckResult("tasa_ir_csll", "ir_csll", f"{p}_{k}", 0.34, rate, rate - 0.34, abs(rate - 0.34) < 1e-6))
    # producto: variaciones
    pr = fd.products
    for key, r in pr.iterrows():
        dv, dp = variance(r["ppto_anual"], r["real_anual"])
        checks.append(CheckResult("producto_var_usd", key, "anual", r["var_usd_excel"], dv, dv - r["var_usd_excel"], abs(dv - r["var_usd_excel"]) <= tol_abs))
        checks.append(CheckResult("producto_var_pct", key, "anual", r["var_pct_excel"], dp, dp - r["var_pct_excel"], abs(dp - r["var_pct_excel"]) < 0.0006))
    comp = pr.drop(index="total")
    for col in ("ppto_anual", "real_anual"):
        calc = float(comp[col].sum())
        exp = float(pr.loc["total", col])
        checks.append(CheckResult("producto_total", "total", col, exp, calc, calc - exp, abs(calc - exp) <= tol_abs))
    return pd.DataFrame([asdict(c) for c in checks])


def margins(fd: FinanceData) -> pd.DataFrame:
    """Márgenes sobre ingresos brutos y netos por período (presupuesto y real)."""
    pl = fd.pl
    out = []
    for p in PERIODS:
        for k in ("ppto", "real"):
            gross = pl.loc["ing_bruto", f"{p}_{k}"]
            net = pl.loc["ing_neto", f"{p}_{k}"]
            out.append({
                "periodo": p, "escenario": "Presupuesto" if k == "ppto" else "Real",
                "ingresos_brutos": gross, "ingresos_netos": net,
                "margen_bruto_s_netos": safe_div(pl.loc["lucro_bruto", f"{p}_{k}"], net),
                "margen_bruto_s_brutos": safe_div(pl.loc["lucro_bruto", f"{p}_{k}"], gross),
                "margen_ebitda_s_brutos": safe_div(pl.loc["ebitda", f"{p}_{k}"], gross),
                "margen_ebitda_s_netos": safe_div(pl.loc["ebitda", f"{p}_{k}"], net),
                "margen_neto_s_brutos": safe_div(pl.loc["lucro_liquido", f"{p}_{k}"], gross),
                "fletes_pct_brutos": safe_div(-pl.loc["gx_fletes", f"{p}_{k}"], gross),
                "reentregas_pct_brutos": safe_div(-pl.loc["gx_reentregas", f"{p}_{k}"], gross),
                "pdd_pct_brutos": safe_div(-pl.loc["gx_pdd", f"{p}_{k}"], gross),
                "cancelaciones_pct_brutos": safe_div(-pl.loc["cancelaciones", f"{p}_{k}"], gross),
                "admin_pct_brutos": safe_div(-pl.loc["gx_admin", f"{p}_{k}"], gross),
            })
    return pd.DataFrame(out)


def ebitda_bridge(fd: FinanceData) -> pd.DataFrame:
    """Puente anual EBITDA presupuestado -> real por línea (contribución de cada desviación)."""
    pl = fd.pl
    comps = ["ing_b2b", "ing_d2c", "impuestos", "cancelaciones", "cmv_mp", "cmv_mo",
             "gx_comercial", "gx_fletes", "gx_reentregas", "gx_admin", "gx_pdd", "gx_marketing"]
    rows = [{"key": "ebitda_ppto", "etiqueta": "EBITDA presupuestado", "valor": pl.loc["ebitda", "anual_ppto"]}]
    for c in comps:
        rows.append({"key": c, "etiqueta": pl.loc[c, "etiqueta"],
                     "valor": pl.loc[c, "anual_real"] - pl.loc[c, "anual_ppto"]})
    rows.append({"key": "ebitda_real", "etiqueta": "EBITDA real", "valor": pl.loc["ebitda", "anual_real"]})
    df = pd.DataFrame(rows)
    total_dev = df.iloc[1:-1]["valor"].sum()
    assert abs(df.iloc[0]["valor"] + total_dev - df.iloc[-1]["valor"]) < 1, "El puente EBITDA no cuadra"
    return df


def qoq_growth(fd: FinanceData, key: str, kind: str = "real") -> list[float]:
    vals = [fd.pl.loc[key, f"{q}_{kind}"] for q in QUARTERS]
    return [safe_div(vals[i] - vals[i - 1], vals[i - 1]) for i in range(1, len(vals))]


# ---------------------------------------------------------------- anomalías
MATERIALITY = {
    # Criterios justificados en docs/ruta-4/analisis-financiero/anomalias.md
    "anual_abs_usd": 250_000,     # ≈0,5 % de ingresos brutos reales y ≈4,3 % del EBITDA real
    "anual_pct": 0.25,            # 25 % sobre presupuesto ...
    "anual_pct_min_abs": 100_000,  # ... siempre que supere USD 100 mil
    "trim_abs_usd": 100_000,      # trimestral: ≥ USD 100 mil y ≥ 20 %
    "trim_pct": 0.20,
}

LINE_CONTEXT = {
    "gx_fletes": dict(
        interpretacion="El gasto real en fletes supera el presupuesto en todos los trimestres y la brecha crece de T1 a T4.",
        causa="Fletes de emergencia y duplicados asociados a errores de transcripción de la propuesta a la orden de expedición (hoja 3 y documento SIPOC).",
        evidencia="Hoja Resultados_trimestrales fila 16; hoja Cuellos_de_botella: fletes de emergencia 2,8 % vs meta 0,8 %; USD 960 mil estimados en fletes duplicados.",
        confianza="Alta (dato observado); causa: media (evidencia descriptiva).",
        accion="Validar datos de despacho (CIF/FOB, dirección, códigos) antes de liberar la carga; tablero SLA de expedición; auditoría de facturas de transportistas."),
    "gx_reentregas": dict(
        interpretacion="Reentregas y multas multiplican por 3,5 el presupuesto anual; la desviación porcentual crece cada trimestre.",
        causa="Divergencias entre propuesta, nota fiscal y orden de carga (códigos de producto, inscripción estatal, condición de flete).",
        evidencia="Fila 17 del estado de resultados; paso 5 del proceso AS-IS (errores de digitación).",
        confianza="Alta (dato observado); causa: media.",
        accion="Validación automática de campos contra catálogo y registro del cliente; lista de verificación de despacho; análisis de causas por reentrega."),
    "gx_pdd": dict(
        interpretacion="La provisión para deudores dudosos real duplica con creces el presupuesto y se acelera en T3–T4.",
        causa="Cobranza no automatizada y recordatorios manuales; aprobaciones de crédito sin reglas estandarizadas (hipótesis a validar con cartera por antigüedad).",
        evidencia="Fila 19; morosidad > 90 días 3,4 % vs meta 1,2 %.",
        confianza="Alta (dato observado); causa: baja-media (no hay datos de cartera por cliente).",
        accion="Obtener cartera por antigüedad; priorización de cobranza; revisión humana de límites de crédito; reglas de alzada por riesgo."),
    "cancelaciones": dict(
        interpretacion="Las cancelaciones y descartes por retraso logístico más que duplican el presupuesto anual.",
        causa="Lentitud de homologación de crédito (48 h vs 4 h) y ciclo pedido-despacho > 5 días hábiles.",
        evidencia="Fila 8; hoja 3: USD 1,25 M/año estimados en pedidos cancelados por lentitud (alcance distinto: estimación de ventas perdidas).",
        confianza="Alta (dato observado); causa: media.",
        accion="Matriz de alzada por monto y riesgo; SLA de aprobación; seguimiento de pedidos retenidos."),
    "gx_admin": dict(
        interpretacion="Los gastos administrativos y de sistemas heredados crecen por encima del presupuesto desde T2.",
        causa="Horas extras y auditorías por conciliación manual (3 hojas de cálculo + ERP heredado).",
        evidencia="Fila 18; hoja 3: cierre de 7 días vs meta de 2; USD 180 mil/año en horas extras y auditorías.",
        confianza="Alta (dato observado); causa: media.",
        accion="Conciliación asistida y estandarización del cierre; registro de horas extras por actividad."),
    "ing_b2b": dict(
        interpretacion="El canal B2B supera el presupuesto en T1–T2 y cae por debajo en T3–T4.",
        causa="Posible efecto de cancelaciones por lentitud del proceso de aprobación (hipótesis; no demostrada).",
        evidencia="Fila 3; SIPOC: el flujo B2B representa ~70 % de los ingresos.",
        confianza="Alta (dato observado); causa: baja.",
        accion="Medir pedidos perdidos por causa; correlacionar con tiempos de aprobación una vez existan registros por pedido."),
    "ing_d2c": dict(
        interpretacion="El canal D2C supera el presupuesto desde T2 (desviación favorable).",
        causa="No documentada en el kit.",
        evidencia="Fila 4.", confianza="Alta (dato observado).",
        accion="Sin acción correctiva; monitorear."),
    "cmv_mp": dict(
        interpretacion="Costo de materia prima levemente superior al presupuesto (−2,5 % anual).",
        causa="No documentada en el kit.", evidencia="Fila 11.", confianza="Alta (dato observado).",
        accion="Revisión de compras; no es prioridad del caso."),
    "ebitda": dict(
        interpretacion="El EBITDA real queda 41 % bajo el presupuesto; la brecha se concentra en T3–T4.",
        causa="Suma de desviaciones operativas: fletes, reentregas, provisiones, cancelaciones y gastos administrativos.",
        evidencia="Fila 21; puente EBITDA (data/processed/ebitda_bridge.csv).",
        confianza="Alta (dato observado).",
        accion="Priorizar intervenciones sobre las cinco líneas operativas que explican la brecha."),
    "lucro_liquido": dict(
        interpretacion="El resultado líquido real es 48 % inferior al presupuesto.",
        causa="Menor EBITDA y mayores gastos financieros, parcialmente compensados por menor impuesto.",
        evidencia="Fila 24.", confianza="Alta (dato observado).", accion="Ver acciones sobre EBITDA."),
    "lucro_bruto": dict(
        interpretacion="La utilidad bruta cae bajo el presupuesto en T3–T4 (−11 % y −14 %).",
        causa="Mayores cancelaciones y menores ingresos B2B, más costo de materia prima.",
        evidencia="Fila 13.", confianza="Alta (dato observado).", accion="Ver acciones sobre cancelaciones."),
    "ing_neto": dict(
        interpretacion="Ingresos netos bajo presupuesto en T3–T4.", causa="Cancelaciones y menor B2B.",
        evidencia="Fila 9.", confianza="Alta (dato observado).", accion="Ver cancelaciones."),
    "gx_financieros": dict(
        interpretacion="Gastos financieros 31 % sobre presupuesto.",
        causa="Posible mayor necesidad de capital de trabajo por morosidad (hipótesis).",
        evidencia="Fila 22.", confianza="Alta (dato); causa: baja.", accion="Analizar capital de trabajo y plazos de cobro."),
    "ir_csll": dict(
        interpretacion="Menor impuesto a la renta que el presupuestado (favorable) por menor resultado antes de impuestos.",
        causa="Efecto mecánico de la tasa implícita de 34 %.", evidencia="Fila 23; tasa verificada.",
        confianza="Alta.", accion="Ninguna; no es una mejora operativa."),
}


def _severity(dev_abs: float, dev_pct: float, period: str) -> str:
    """Severidad de una desviación material (solo las desfavorables reciben nivel de riesgo)."""
    if dev_abs >= 0:
        return "Informativa (favorable)"
    big = abs(dev_abs)
    crit, high = (500_000, 250_000) if period == "anual" else (250_000, 150_000)
    if big >= crit or (dev_pct <= -1.0 and big >= high):
        return "Crítica"
    if big >= high or dev_pct <= -1.0:
        return "Alta"
    return "Media"


def detect_anomalies(fd: FinanceData) -> pd.DataFrame:
    lp = long_pl(fd)
    m = MATERIALITY
    rows = []
    for _, r in lp.iterrows():
        if r["key"] == "ing_bruto":  # el subtotal de ingresos se analiza por canal
            continue
        a, p = r["desv_abs"], r["desv_pct"]
        if r["periodo"] == "anual":
            material = abs(a) >= m["anual_abs_usd"] or (abs(p) >= m["anual_pct"] and abs(a) >= m["anual_pct_min_abs"])
            criterio = "Anual: |Δ| ≥ USD 250 mil, o |Δ%| ≥ 25 % con |Δ| ≥ USD 100 mil"
        else:
            material = abs(a) >= m["trim_abs_usd"] and abs(p) >= m["trim_pct"]
            criterio = "Trimestral: |Δ| ≥ USD 100 mil y |Δ%| ≥ 20 %"
        if not material:
            continue
        ctx = LINE_CONTEXT.get(r["key"], {})
        rows.append({
            "id": "", "partida": r["etiqueta"], "key": r["key"], "tipo_linea": r["tipo"], "periodo": r["periodo"],
            "presupuesto_usd": r["presupuesto"], "real_usd": r["real"],
            "desviacion_usd": a, "desviacion_pct": p,
            "direccion": "Desfavorable" if a < 0 else "Favorable",
            "severidad": _severity(a, p, r["periodo"]),
            "criterio": criterio,
            "interpretacion": ctx.get("interpretacion", ""),
            "posible_causa": ctx.get("causa", "No documentada en el kit."),
            "evidencia": ctx.get("evidencia", f"Hoja Resultados_trimestrales, línea {r['etiqueta']}"),
            "confianza": ctx.get("confianza", "Alta (dato observado)."),
            "accion": ctx.get("accion", ""),
            "clase": "Indicador de resultado (subtotal)" if r["tipo"] == "subtotal" else "Anomalía financiera (partida)",
        })
    df = pd.DataFrame(rows)
    order = {"Crítica": 0, "Alta": 1, "Media": 2, "Informativa (favorable)": 3}
    df["_o"] = df["severidad"].map(order)
    df["_p"] = df["periodo"].map({"anual": 0, "T1": 1, "T2": 2, "T3": 3, "T4": 4})
    df = df.sort_values(["_o", "_p", "desviacion_usd"]).drop(columns=["_o", "_p"]).reset_index(drop=True)
    df["id"] = [f"AN-{i + 1:02d}" for i in range(len(df))]
    return df


def deterioration_trends(fd: FinanceData) -> pd.DataFrame:
    """Líneas cuya desviación % empeora en cada trimestre consecutivo (T1→T4)."""
    out = []
    for key, r in fd.pl.iterrows():
        pcts = [variance(r[f"{q}_ppto"], r[f"{q}_real"])[1] for q in QUARTERS]
        if all(pcts[i] < pcts[i - 1] for i in range(1, 4)) and pcts[-1] < 0:
            out.append({"key": key, "etiqueta": r["etiqueta"], **{f"{q}_desv_pct": v for q, v in zip(QUARTERS, pcts)}})
    return pd.DataFrame(out)


# ---------------------------------------------------------------- proyección del próximo trimestre
@dataclass
class ProjectionAssumptions:
    nombre: str
    crec_b2b: float               # crecimiento trimestral vs T4 real
    crec_d2c: float
    tasa_impuestos_ventas: float = 0.17          # observado: 17,0 % de ingresos brutos en los 4 trimestres
    cancelaciones_pct: float | None = None       # % de ingresos brutos; None => T4 real
    cmv_pct: float | None = None                 # (MP + MO) / ingresos brutos; None => proporción real de T4
    comercial_pct: float | None = None           # % de ingresos brutos; None => T4 real
    fletes_pct: float | None = None
    reentregas_pct: float | None = None
    pdd_pct: float | None = None
    admin_usd: float | None = None               # monto fijo; None => T4 real
    marketing_usd: float | None = None
    recuperacion_operativa: float = 0.0          # fracción de la brecha T4 vs presupuesto que se recupera
    notas: list[str] = field(default_factory=list)


def _t4_ratio(fd: FinanceData, key: str, kind: str = "real") -> float:
    return -fd.pl.loc[key, f"T4_{kind}"] / fd.pl.loc["ing_bruto", f"T4_{kind}"]


def _cmv_t4_ratio(fd: FinanceData) -> float:
    """CMV (materia prima + mano de obra) / ingresos brutos en T4 real.

    Todos los escenarios parten del último trimestre observado, igual que las demás líneas
    operativas; con el promedio anual el escenario conservador superaba al T4 real (auditoría A20).
    """
    return _t4_ratio(fd, "cmv_mp") + _t4_ratio(fd, "cmv_mo")


def default_scenarios(fd: FinanceData) -> list[ProjectionAssumptions]:
    g_b2b = qoq_growth(fd, "ing_b2b")
    g_d2c = qoq_growth(fd, "ing_d2c")
    mean_b2b = sum(g_b2b) / len(g_b2b)
    mean_d2c = sum(g_d2c) / len(g_d2c)
    return [
        ProjectionAssumptions(
            "Conservador", crec_b2b=-0.03, crec_d2c=0.03, recuperacion_operativa=0.0,
            notas=["B2B cae 3 % vs T4 (continúa la desviación negativa de T3–T4 y las cancelaciones).",
                   "D2C crece 3 % (por debajo del mínimo trimestral observado, 9,9 %).",
                   "Las líneas operativas deterioradas (fletes, reentregas, cancelaciones, provisiones) se mantienen en su proporción de T4.",
                   "Gastos administrativos y de marketing se mantienen en el monto de T4.",
                   "CMV en la proporción real de T4 sobre ingresos brutos."]),
        ProjectionAssumptions(
            "Base", crec_b2b=round(mean_b2b, 4), crec_d2c=round(mean_d2c, 4), recuperacion_operativa=0.0,
            notas=[f"B2B crece {mean_b2b * 100:.1f} % y D2C {mean_d2c * 100:.1f} %".replace(".", ",") + ": promedio del crecimiento trimestral real T1→T4.",
                   "Las proporciones operativas de T4 se mantienen: no se supone ningún beneficio de iniciativas de IA en el trimestre.",
                   "CMV en la proporción real de T4 sobre ingresos brutos."]),
        ProjectionAssumptions(
            "Optimista", crec_b2b=round(mean_b2b, 4), crec_d2c=round(mean_d2c, 4), recuperacion_operativa=0.25,
            notas=["Mismo crecimiento que el escenario base.",
                   "Se recupera el 25 % de la brecha entre la proporción real de T4 y la presupuestada en fletes, reentregas, cancelaciones y provisiones (supuesto: medidas rápidas de estandarización, matriz de alzada y validación de despacho).",
                   "No supone una implementación completa de IA en el trimestre."]),
    ]


def project_next_quarter(fd: FinanceData, a: ProjectionAssumptions) -> dict:
    pl = fd.pl
    b2b = pl.loc["ing_b2b", "T4_real"] * (1 + a.crec_b2b)
    d2c = pl.loc["ing_d2c", "T4_real"] * (1 + a.crec_d2c)
    gross = b2b + d2c

    def op_ratio(key: str, override: float | None) -> float:
        if override is not None:
            return override
        real = _t4_ratio(fd, key, "real")
        bud = _t4_ratio(fd, key, "ppto")
        return real - a.recuperacion_operativa * (real - bud)

    taxes = gross * a.tasa_impuestos_ventas
    canc = gross * op_ratio("cancelaciones", a.cancelaciones_pct)
    net = gross - taxes - canc
    cmv_ratio = a.cmv_pct if a.cmv_pct is not None else _cmv_t4_ratio(fd)
    cmv = gross * cmv_ratio
    gross_profit = net - cmv
    comercial = gross * (a.comercial_pct if a.comercial_pct is not None else _t4_ratio(fd, "gx_comercial"))
    fletes = gross * op_ratio("gx_fletes", a.fletes_pct)
    reent = gross * op_ratio("gx_reentregas", a.reentregas_pct)
    pdd = gross * op_ratio("gx_pdd", a.pdd_pct)
    admin = a.admin_usd if a.admin_usd is not None else -pl.loc["gx_admin", "T4_real"]
    mkt = a.marketing_usd if a.marketing_usd is not None else -pl.loc["gx_marketing", "T4_real"]
    opex = comercial + fletes + reent + pdd + admin + mkt
    ebitda = gross_profit - opex
    return {
        "escenario": a.nombre,
        "ingresos_b2b": b2b, "ingresos_d2c": d2c, "ingresos_brutos": gross,
        "impuestos_ventas": taxes, "cancelaciones": canc, "ingresos_netos": net,
        "cmv": cmv, "utilidad_bruta": gross_profit,
        "gastos_comerciales": comercial, "fletes": fletes, "reentregas": reent, "provision_pdd": pdd,
        "gastos_admin": admin, "marketing": mkt, "opex_total": opex,
        "ebitda": ebitda, "margen_ebitda_s_brutos": safe_div(ebitda, gross),
        "margen_bruto_s_netos": safe_div(gross_profit, net),
        "costos_totales": taxes + canc + cmv + opex,
    }


def projection_table(fd: FinanceData, scenarios: list[ProjectionAssumptions] | None = None) -> pd.DataFrame:
    scenarios = scenarios or default_scenarios(fd)
    return pd.DataFrame([project_next_quarter(fd, s) for s in scenarios])


def sensitivity(fd: FinanceData, base: ProjectionAssumptions | None = None) -> pd.DataFrame:
    """Sensibilidad del EBITDA proyectado (escenario base) a variaciones de supuestos clave."""
    base = base or default_scenarios(fd)[1]
    ref = project_next_quarter(fd, base)["ebitda"]
    rows = []
    tests = [
        ("Ingresos B2B ±5 p.p. de crecimiento", "crec_b2b", 0.05),
        ("Ingresos D2C ±5 p.p. de crecimiento", "crec_d2c", 0.05),
        ("Fletes ±1 p.p. de los ingresos brutos", "fletes_pct", 0.01),
        ("Provisión PDD ±0,5 p.p. de los ingresos", "pdd_pct", 0.005),
        ("CMV ±1 p.p. de los ingresos", "cmv_pct", 0.01),
    ]
    for label, attr, delta in tests:
        res = []
        for sign in (-1, 1):
            kw = asdict(base)
            cur = kw[attr]
            if cur is None:
                if attr == "cmv_pct":
                    cur = _cmv_t4_ratio(fd)
                else:
                    cur = _t4_ratio(fd, {"fletes_pct": "gx_fletes", "pdd_pct": "gx_pdd"}[attr])
            kw[attr] = cur + sign * delta
            res.append(project_next_quarter(fd, ProjectionAssumptions(**kw))["ebitda"] - ref)
        rows.append({"supuesto": label, "impacto_ebitda_menos": res[0], "impacto_ebitda_mas": res[1]})
    return pd.DataFrame(rows)
