"""Modelo de ROI por iniciativa y escenario.

Principios:
- Se separa el BENEFICIO MONETARIO (reducción de pérdidas observadas en el kit) del VALOR DE
  CAPACIDAD LIBERADA (horas que dejan de dedicarse a tareas manuales). Las horas liberadas NO se
  suponen ahorro salarial: se reportan aparte y el ROI principal usa solo beneficios monetarios.
- Cada "bolsa de pérdida" del kit se asigna a UNA sola iniciativa para evitar doble conteo.
- Los ingresos perdidos (pedidos cancelados) se convierten en beneficio con un margen de
  contribución supuesto; nunca se cuentan como ingreso íntegro.
- Todos los parámetros que no vienen del kit son SUPUESTOS explícitos y modificables.

Fórmulas (indicadas por la consigna):
    ROI (%) = (Beneficios totales − Costos totales) / Costos totales × 100
    Beneficio neto = Beneficios totales − Costos totales
    Período de recuperación (meses) = Inversión inicial / flujo neto mensual positivo esperado
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict

import pandas as pd

from .finance import safe_div

# Bolsas de pérdida anual estimadas en la hoja Cuellos_de_botella_y_costos (USD/año) y P&L.
LOSS_POOLS = {
    "horas_extras_auditorias": dict(usd=180_000, fuente="Hoja 3: cierre contable (USD 180 mil/año)", tipo="costo"),
    "pedidos_cancelados": dict(usd=1_250_000, fuente="Hoja 3: pedidos cancelados por lentitud (USD 1,25 M/año, ventas perdidas)", tipo="ingreso"),
    "fletes_duplicados": dict(usd=960_000, fuente="Hoja 3: fletes duplicados (USD 960 mil/año)", tipo="costo"),
    "errores_facturacion": dict(usd=390_000, fuente="Hoja 3: cancelación de boletos e intereses (USD 390 mil/año)", tipo="costo"),
    "exceso_pdd": dict(usd=670_000, fuente="P&L fila 19: provisión real − presupuestada (USD 1,11 M − 0,44 M)", tipo="costo"),
}

CONTRIBUTION_MARGIN = 0.38  # Supuesto: utilidad bruta real / ingresos brutos reales del año (18,43 M / 48,5 M = 38,0 %)


@dataclass
class Scenario:
    nombre: str
    inversion_inicial: float
    costo_recurrente_anual: float
    capacitacion: float
    adopcion: float                 # 0–1
    meses_operacion_anio1: int      # meses con la solución en uso dentro del año 1
    captura: dict[str, float]       # fracción de cada bolsa de pérdida que se reduce con adopción plena
    horas_ahorradas_anuales: float  # con adopción plena
    costo_hora: float
    margen_contribucion: float = CONTRIBUTION_MARGIN


@dataclass
class Initiative:
    codigo: str
    nombre: str
    escenarios: list[Scenario]
    supuestos: list[str] = field(default_factory=list)


def evaluate(s: Scenario, pools: dict | None = None) -> dict:
    pools = pools or LOSS_POOLS
    factor = s.adopcion * s.meses_operacion_anio1 / 12
    detalle = {}
    beneficio_pleno = 0.0
    for pool, cap in s.captura.items():
        base = pools[pool]["usd"]
        mult = s.margen_contribucion if pools[pool]["tipo"] == "ingreso" else 1.0
        pleno = base * cap * mult * s.adopcion
        detalle[pool] = pleno * s.meses_operacion_anio1 / 12
        beneficio_pleno += pleno
    beneficio_anio1 = sum(detalle.values())
    recurrente_anio1 = s.costo_recurrente_anual * s.meses_operacion_anio1 / 12
    costos_totales = s.inversion_inicial + s.capacitacion + recurrente_anio1
    beneficio_neto = beneficio_anio1 - costos_totales
    roi = safe_div(beneficio_neto, costos_totales) * 100
    flujo_mensual = (beneficio_pleno - s.costo_recurrente_anual) / 12
    payback = safe_div(s.inversion_inicial + s.capacitacion, flujo_mensual) if flujo_mensual > 0 else float("nan")
    horas = s.horas_ahorradas_anuales * factor
    valor_capacidad = horas * s.costo_hora
    roi_ampliado = safe_div(beneficio_anio1 + valor_capacidad - costos_totales, costos_totales) * 100
    return {
        "escenario": s.nombre,
        "inversion_inicial": s.inversion_inicial,
        "capacitacion": s.capacitacion,
        "costo_recurrente_anio1": recurrente_anio1,
        "costos_totales_anio1": costos_totales,
        "adopcion": s.adopcion,
        "meses_operacion": s.meses_operacion_anio1,
        "beneficio_monetario_anio1": beneficio_anio1,
        **{f"benef_{k}": v for k, v in detalle.items()},
        "beneficio_neto_anio1": beneficio_neto,
        "roi_anio1_pct": roi,
        "beneficio_monetario_anual_pleno": beneficio_pleno,
        "flujo_neto_mensual_pleno": flujo_mensual,
        "payback_meses": payback,
        "horas_liberadas_anio1": horas,
        "costo_hora": s.costo_hora,
        "valor_capacidad_liberada": valor_capacidad,
        "roi_ampliado_con_capacidad_pct": roi_ampliado,
    }


def roi_table(initiatives: list[Initiative]) -> pd.DataFrame:
    rows = []
    for ini in initiatives:
        for s in ini.escenarios:
            rows.append({"codigo": ini.codigo, "iniciativa": ini.nombre, **evaluate(s)})
    return pd.DataFrame(rows)


def default_initiatives(costo_hora_finanzas: float, costo_hora_comercial: float,
                        vendedores: int = 27) -> list[Initiative]:
    """Supuestos por defecto. Todos documentados en docs/ruta-0/priorizacion-roi/supuestos_roi.md."""
    # IA-1: 200 pedidos/mes (punto medio de 180–220) × 40 min de revisión manual
    def h_ia1(pedidos, min_ahorro):
        return pedidos * 12 * min_ahorro / 60

    # IA-2: equipo de cierre de 6 personas × 8 h × 12 cierres × días de cierre reducidos
    def h_ia2(dias):
        return 6 * 8 * 12 * dias

    # IA-3: vendedores × 1.840 h/año × 40 % de tiempo manual × reducción
    def h_ia3(red):
        return vendedores * 1840 * 0.40 * red

    ia1 = Initiative("IA-1", "Procesamiento inteligente de pedidos y precalificación crediticia", [
        Scenario("Conservador", 140_000, 48_000, 10_000, 0.60, 6,
                 {"pedidos_cancelados": 0.10, "fletes_duplicados": 0.10, "errores_facturacion": 0.10},
                 h_ia1(180, 15), costo_hora_finanzas),
        Scenario("Base", 110_000, 40_000, 8_000, 0.75, 8,
                 {"pedidos_cancelados": 0.20, "fletes_duplicados": 0.20, "errores_facturacion": 0.20},
                 h_ia1(200, 22), costo_hora_finanzas),
        Scenario("Optimista", 90_000, 32_000, 6_000, 0.90, 9,
                 {"pedidos_cancelados": 0.35, "fletes_duplicados": 0.35, "errores_facturacion": 0.35},
                 h_ia1(220, 28), costo_hora_finanzas),
    ], supuestos=[
        "Volumen: 180/200/220 pedidos B2B al mes (rango oficial del documento SIPOC).",
        "Revisión manual actual: 40 min/pedido (oficial). Minutos ahorrados: 15/22/28 (supuesto).",
        "Bolsas asignadas: pedidos cancelados (convertidos a margen de contribución del 38 %), fletes duplicados y errores de facturación.",
        "Integración con el ERP heredado mediante importación controlada de archivos estructurados o RPA supervisada (no hay API).",
    ])
    ia2 = Initiative("IA-2", "Detección de anomalías financieras y conciliación asistida", [
        Scenario("Conservador", 90_000, 30_000, 8_000, 0.60, 6,
                 {"horas_extras_auditorias": 0.20, "exceso_pdd": 0.05}, h_ia2(1), costo_hora_finanzas),
        Scenario("Base", 70_000, 24_000, 6_000, 0.75, 8,
                 {"horas_extras_auditorias": 0.40, "exceso_pdd": 0.10}, h_ia2(2), costo_hora_finanzas),
        Scenario("Optimista", 55_000, 18_000, 5_000, 0.90, 9,
                 {"horas_extras_auditorias": 0.60, "exceso_pdd": 0.20}, h_ia2(3), costo_hora_finanzas),
    ], supuestos=[
        "Bolsas asignadas: horas extras y auditorías (USD 180 mil) y exceso de provisión sobre presupuesto (USD 670 mil), no la provisión total.",
        "Capacidad: equipo de cierre supuesto de 6 personas; reducción de 1/2/3 días del cierre (de 7 días actuales).",
        "Las horas liberadas no se suman al beneficio monetario: parte de ellas ya está pagada como horas extras (riesgo de doble conteo).",
    ])
    ia3 = Initiative("IA-3", "Copiloto comercial B2B con validación de propuestas en origen", [
        Scenario("Conservador", 45_000, 18_000, 8_000, 0.50, 6, {}, h_ia3(0.15), costo_hora_comercial),
        Scenario("Base", 35_000, 14_000, 6_000, 0.70, 8, {}, h_ia3(0.25), costo_hora_comercial),
        Scenario("Optimista", 28_000, 11_000, 5_000, 0.85, 9, {}, h_ia3(0.35), costo_hora_comercial),
    ], supuestos=[
        f"{vendedores} vendedores activos (SDR, consultores y ejecutivos de cuentas en la base de RR. HH. simulada).",
        "40 % del tiempo comercial en tareas manuales (contexto oficial); 1.840 h/año por persona (supuesto).",
        "Sin beneficio monetario directo en el modelo: el aumento de conversión no puede estimarse con el kit y la reducción de errores ya se asignó a IA-1.",
    ])
    return [ia1, ia2, ia3]


# ---------------------------------------------------------------- priorización Esfuerzo × Impacto
IMPACT_CRITERIA = {  # criterio: peso
    "Reducción de costos": 0.25, "Reducción de errores": 0.20, "Impacto en clientes": 0.20,
    "Ahorro de tiempo": 0.15, "Productividad": 0.10, "Alineación estratégica": 0.10,
}
EFFORT_CRITERIA = {
    "Complejidad técnica": 0.20, "Disponibilidad de datos (inversa)": 0.20, "Integración con sistemas": 0.20,
    "Costo": 0.15, "Capacitación": 0.10, "Riesgo": 0.10, "Dependencias": 0.05,
}

SCORES = {
    "IA-1": {
        "impacto": {"Reducción de costos": 5, "Reducción de errores": 5, "Impacto en clientes": 5,
                    "Ahorro de tiempo": 5, "Productividad": 4, "Alineación estratégica": 5},
        "esfuerzo": {"Complejidad técnica": 4, "Disponibilidad de datos (inversa)": 2, "Integración con sistemas": 4,
                     "Costo": 3, "Capacitación": 2, "Riesgo": 3, "Dependencias": 3},
    },
    "IA-2": {
        "impacto": {"Reducción de costos": 3, "Reducción de errores": 4, "Impacto en clientes": 2,
                    "Ahorro de tiempo": 4, "Productividad": 4, "Alineación estratégica": 4},
        "esfuerzo": {"Complejidad técnica": 3, "Disponibilidad de datos (inversa)": 4, "Integración con sistemas": 4,
                     "Costo": 2, "Capacitación": 2, "Riesgo": 2, "Dependencias": 4},
    },
    "IA-3": {
        "impacto": {"Reducción de costos": 2, "Reducción de errores": 3, "Impacto en clientes": 4,
                    "Ahorro de tiempo": 4, "Productividad": 4, "Alineación estratégica": 4},
        "esfuerzo": {"Complejidad técnica": 2, "Disponibilidad de datos (inversa)": 2, "Integración con sistemas": 3,
                     "Costo": 2, "Capacitación": 3, "Riesgo": 3, "Dependencias": 2},
    },
}


def weighted(scores: dict[str, float], weights: dict[str, float]) -> float:
    assert abs(sum(weights.values()) - 1) < 1e-9, "Los pesos deben sumar 1"
    missing = set(weights) - set(scores)
    if missing:
        raise KeyError(f"Faltan puntajes: {missing}")
    for v in scores.values():
        if not 1 <= v <= 5:
            raise ValueError("Los puntajes deben estar entre 1 y 5")
    return sum(scores[k] * w for k, w in weights.items())


def quadrant(impact: float, effort: float, cut: float = 3.0) -> str:
    if impact >= cut and effort < cut:
        return "Victoria rápida (alto impacto, menor esfuerzo)"
    if impact >= cut:
        return "Proyecto estratégico (alto impacto, alto esfuerzo)"
    if effort < cut:
        return "Mejora incremental (bajo impacto, bajo esfuerzo)"
    return "Evitar o reconsiderar"


def prioritization_table(scores: dict | None = None) -> pd.DataFrame:
    scores = scores or SCORES
    rows = []
    for code, sc in scores.items():
        imp = weighted(sc["impacto"], IMPACT_CRITERIA)
        eff = weighted(sc["esfuerzo"], EFFORT_CRITERIA)
        rows.append({"codigo": code, "impacto": round(imp, 2), "esfuerzo": round(eff, 2),
                     "indice_prioridad": round(imp - eff, 2), "cuadrante": quadrant(imp, eff)})
    return pd.DataFrame(rows).sort_values("indice_prioridad", ascending=False).reset_index(drop=True)
