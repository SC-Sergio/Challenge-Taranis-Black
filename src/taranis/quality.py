"""Registro de incidencias, limitaciones y diferencias de alcance de los datos del kit."""
from __future__ import annotations

import pandas as pd

from .data import FinanceData
from .finance import safe_div


def quality_issues(fd: FinanceData, formulas: dict[str, int] | None = None) -> pd.DataFrame:
    pl, pr, op = fd.pl, fd.products, fd.operations
    gross_real = pl.loc["ing_bruto", "anual_real"]
    gross_bud = pl.loc["ing_bruto", "anual_ppto"]
    b2b_real = pl.loc["ing_b2b", "anual_real"]
    prod_real = pr.loc["total", "real_anual"]
    prod_bud = pr.loc["total", "ppto_anual"]
    comp = pr.drop(index="total")
    share_bud = (comp["ppto_anual"] / prod_bud).round(4).to_dict()
    share_real = (comp["real_anual"] / prod_real).round(4).to_dict()
    wmargin = float((comp["real_anual"] * comp["margen_bruto_declarado"]).sum() / prod_real)
    gp_on_gross = pl.loc["lucro_bruto", "anual_real"] / gross_real
    gp_on_net = pl.loc["lucro_bruto", "anual_real"] / pl.loc["ing_neto", "anual_real"]
    fletes_dev = pl.loc["gx_fletes", "anual_real"] - pl.loc["gx_fletes", "anual_ppto"]
    pdd_real = -pl.loc["gx_pdd", "anual_real"]
    pdd_bud = -pl.loc["gx_pdd", "anual_ppto"]
    canc_real = -pl.loc["cancelaciones", "anual_real"]
    canc_bud = -pl.loc["cancelaciones", "anual_ppto"]
    nform = sum((formulas or {}).values())

    issues = [
        ("DQ-01", "Alcance", "Ingresos totales difieren entre hojas",
         f"Estado de resultados: ingresos brutos reales USD {gross_real:,.0f} y presupuestados USD {gross_bud:,.0f}. "
         f"Hoja por producto: real USD {prod_real:,.0f} y presupuesto USD {prod_bud:,.0f}. Diferencia real: USD {gross_real - prod_real:,.0f} "
         f"({safe_div(gross_real - prod_real, gross_real):.1%}).",
         "Las fuentes no explican la diferencia (posibles devoluciones, otros ingresos o alcance distinto). No se ajustan los datos; cada análisis declara la hoja que usa.", "Media"),
        ("DQ-02", "Alcance", "Facturación anunciada aproximada",
         "El contexto del desafío anuncia ~USD 48 millones anuales; el estado de resultados presenta USD 48,5 M brutos y USD 39,0 M netos.",
         "Se usa el estado de resultados como fuente principal y se indica si las cifras son brutas o netas.", "Baja"),
        ("DQ-03", "Etiquetas", "Participación de canales rotulada como 70 % / 30 %",
         f"Participación real B2B = {safe_div(b2b_real, gross_real):.1%}; D2C = {safe_div(pl.loc['ing_d2c', 'anual_real'], gross_real):.1%}. "
         "El 70/30 coincide con el presupuesto (USD 34,0 M / 48,6 M = 70,0 %).",
         "Se reporta la participación calculada; el rótulo se interpreta como referencia presupuestaria.", "Baja"),
        ("DQ-04", "Consistencia", "Participación por producto declarada no coincide exactamente con montos",
         f"Participación calculada sobre presupuesto: {share_bud}; sobre real: {share_real}. Declarada: 48,5 % / 27,5 % / 18,0 % / 6,0 %.",
         "Se usan las participaciones calculadas a partir de montos.", "Baja"),
        ("DQ-05", "Consistencia", "Margen bruto medio total (43,8 %) no reproducible",
         f"Promedio ponderado por ingreso real de los márgenes por línea = {wmargin:.1%}. Utilidad bruta / ingresos brutos del estado de resultados = {gp_on_gross:.1%}; / ingresos netos = {gp_on_net:.1%}.",
         "Se trata como dato declarado con definición no especificada. Para cálculos se usa el estado de resultados.", "Media"),
        ("DQ-06", "Alcance", "Pedidos cancelados por lentitud ≠ línea de cancelaciones del estado de resultados",
         f"Hoja 3 estima USD 1.250.000/año en pedidos cancelados (ventas perdidas). El estado de resultados registra cancelaciones y descartes reales por USD {canc_real:,.0f} (presupuesto USD {canc_bud:,.0f}; exceso USD {canc_real - canc_bud:,.0f}).",
         "Son conceptos distintos (estimación de ventas perdidas vs deducción contable). No se suman. En el ROI se aplica un margen de contribución supuesto a la estimación.", "Alta"),
        ("DQ-07", "Alcance", "Fletes duplicados (USD 960 mil) ≠ desviación de fletes del estado de resultados",
         f"Desviación anual de fletes y logística: USD {-fletes_dev:,.0f}. Equivale al {safe_div(-fletes_dev, gross_real):.2%} de los ingresos brutos reales, cifra cercana al 2,8 % del indicador de fletes de emergencia (coincidencia observada, no confirmada por la fuente).",
         "Se usa USD 960 mil como bolsa de pérdida estimada y la desviación contable como dato observado; no se suman.", "Alta"),
        ("DQ-08", "Alcance", "USD 1,11 M de PDD/morosidad es la provisión total, no el exceso",
         f"La provisión real anual es USD {pdd_real:,.0f} (presupuesto USD {pdd_bud:,.0f}). La hoja 3 presenta USD 1,11 M como impacto, que incluye la provisión esperada. Exceso: USD {pdd_real - pdd_bud:,.0f}.",
         "En el ROI solo se usa el exceso (USD 670 mil) como bolsa recuperable.", "Alta"),
        ("DQ-09", "Definición", "Base de la morosidad > 90 días no especificada",
         f"3,4 % 'de la receta': sobre ingresos brutos = USD {0.034 * gross_real:,.0f}; sobre ingresos B2B = USD {0.034 * b2b_real:,.0f}. Ninguno coincide con USD 1,11 M.",
         "Se reporta el indicador tal como viene y se documenta la ambigüedad.", "Media"),
        ("DQ-10", "Superposición", "Los impactos de la hoja 3 no son aditivos como beneficios",
         "Suma aritmética de impactos: USD 3,89 M. Incluye ventas perdidas (no utilidad), provisión total (no exceso) y posibles superposiciones entre fletes, errores de facturación y cancelaciones.",
         "Nunca se presenta la suma como ahorro recuperable. Cada bolsa se asigna a una sola iniciativa y con tasas de captura parciales.", "Alta"),
        ("DQ-11", "Formato", "El libro no contiene fórmulas",
         f"Celdas con fórmulas detectadas: {nform}. Todos los totales, subtotales y variaciones son valores fijos.",
         "Se recalcularon 205 controles (subtotales, totales anuales, variaciones % y productos): todos coinciden con tolerancia de USD 0,5.", "Baja"),
        ("DQ-12", "Formato", "Porcentajes y métricas almacenados como texto",
         "Hoja 2: columnas de participación y margen como texto ('48.5%'). Hoja 3: metas y valores con unidades en texto ('7 días laborables').",
         "Conversión explícita con funciones de análisis y pruebas automatizadas.", "Baja"),
        ("DQ-13", "Convención", "Convención de signos de la variación no documentada en el archivo",
         "Variación % = (Real − Presupuesto) / |Presupuesto|. Positivo = favorable al resultado, también en costos (que tienen signo negativo).",
         "Se adopta y documenta la misma convención; verificada en 95 celdas.", "Baja"),
        ("DQ-14", "Idioma", "Terminología mixta español/portugués",
         "Términos como 'Lucro', 'CMV', 'Fretes', 'receta', 'Duvidosos' y 'NF-e' provienen del contexto brasileño.",
         "Se normalizan etiquetas en español conservando la etiqueta original.", "Baja"),
        ("DQ-15", "Métricas", "Dos 'cinco días' distintos",
         "El retraso de 5 días del cierre contable mensual (7 vs 2 días) es distinto del ciclo pedido–despacho que supera 5 días hábiles (meta: 24 horas hábiles).",
         "Se presentan como indicadores separados en todo el informe.", "Media"),
        ("DQ-16", "Otros conjuntos", "Indicadores de RR. HH. difieren del contexto",
         "Contexto: rotación 22,5 % y 24 % en los primeros 90 días. Hoja de RR. HH.: 22,8 % y 23,4 %.",
         "Fuera del alcance de la Ruta 4; solo se usan salarios agregados para estimar costo por hora.", "Baja"),
        ("DQ-17", "Impuestos", "Impuestos brasileños expresados en USD",
         "ICMS, PIS, COFINS, IRPJ y CSLL en USD; la tasa implícita sobre ventas es 17,0 % y la de renta 34,0 % (verificadas).",
         "Se mantienen como datos del caso simulado; no constituyen análisis tributario.", "Baja"),
    ]
    return pd.DataFrame(issues, columns=["id", "categoria", "incidencia", "detalle", "tratamiento", "relevancia"])


DATA_DICTIONARY = [
    ("pl_wide.csv", "key", "texto", "Clave estable de la línea del estado de resultados"),
    ("pl_wide.csv", "etiqueta_original", "texto", "Rótulo original en el Excel"),
    ("pl_wide.csv", "etiqueta", "texto", "Rótulo normalizado en español"),
    ("pl_wide.csv", "tipo", "texto", "ingreso, deduccion, costo, gasto, financiero, impuesto_renta o subtotal"),
    ("pl_wide.csv", "T1_ppto … T4_real", "USD", "Presupuesto y real trimestral (costos con signo negativo)"),
    ("pl_wide.csv", "anual_ppto / anual_real", "USD", "Totales anuales según el Excel (verificados)"),
    ("pl_long.csv", "periodo", "texto", "T1, T2, T3, T4 o anual"),
    ("pl_long.csv", "desv_abs", "USD", "Real − Presupuesto (positivo = favorable)"),
    ("pl_long.csv", "desv_pct", "proporción", "(Real − Presupuesto) / |Presupuesto|"),
    ("products.csv", "participacion_declarada", "proporción", "Participación declarada en el Excel (texto convertido)"),
    ("products.csv", "ppto_anual / real_anual", "USD", "Ingresos anuales por línea de producto"),
    ("products.csv", "margen_bruto_declarado", "proporción", "Margen bruto medio declarado (definición no especificada)"),
    ("operations.csv", "meta / actual", "número", "Valor numérico extraído del texto (unidad en columna 'unidad')"),
    ("operations.csv", "impacto_anual_usd", "USD/año", "Impacto económico estimado declarado en la hoja 3"),
    ("anomalies.csv", "severidad", "texto", "Crítica, Alta, Media o Informativa (favorable) según criterios de materialidad"),
    ("projection.csv", "escenario", "texto", "Conservador, Base u Optimista (próximo trimestre, T1 del año siguiente)"),
    ("roi.csv", "beneficio_monetario_anio1", "USD", "Reducción de pérdidas monetarias estimada en el año 1"),
    ("roi.csv", "valor_capacidad_liberada", "USD", "Horas liberadas × costo hora: NO es ahorro de caja"),
    ("cost_rates.json", "costo_hora_*", "USD/hora", "Salario mensual promedio agregado / 176 horas (sin cargas sociales)"),
]
