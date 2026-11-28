# Análisis financiero — presupuesto vs real
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-27.


**Fuente:** `05_Finanzas_Presupuesto_vs_Real.xlsx` (3 hojas). **Verificación:** 205 de 205 controles recalculados coinciden con el Excel (subtotales, totales anuales, variaciones %, tasa implícita de IR/CSLL del 34 % y variaciones por producto). El archivo no contiene fórmulas: todos los valores son fijos.

**Convención:** costos con signo negativo; variación % = (Real − Presupuesto) / |Presupuesto|; positivo = favorable.

## Estado de resultados anual
| Partida | Presupuesto | Real | Desviación | Desviación % |
|---|---|---|---|---|
| Ingresos canal B2B corporativo | USD 34.000.000 | USD 33.600.000 | −USD 400.000 | −1,2 % |
| Ingresos canal D2C / e-commerce | USD 14.600.000 | USD 14.900.000 | USD 300.000 | +2,1 % |
| Ingresos brutos totales | USD 48.600.000 | USD 48.500.000 | −USD 100.000 | −0,2 % |
| Impuestos sobre ventas (ICMS, PIS, COFINS) | −USD 8.262.000 | −USD 8.245.000 | USD 17.000 | +0,2 % |
| Cancelaciones y descartes por retraso logístico | −USD 560.000 | −USD 1.235.000 | −USD 675.000 | −120,5 % |
| Ingresos operativos netos | USD 39.778.000 | USD 39.020.000 | −USD 758.000 | −1,9 % |
| Materia prima y componentes | −USD 16.300.000 | −USD 16.700.000 | −USD 400.000 | −2,5 % |
| Mano de obra fabril y montaje directo | −USD 3.780.000 | −USD 3.890.000 | −USD 110.000 | −2,9 % |
| Utilidad bruta operacional | USD 19.698.000 | USD 18.430.000 | −USD 1.268.000 | −6,4 % |
| Gastos comerciales (comisiones y SDR) | −USD 3.060.000 | −USD 3.065.000 | −USD 5.000 | −0,2 % |
| Fletes y logística de entrega (CD) | −USD 2.380.000 | −USD 3.740.000 | −USD 1.360.000 | −57,1 % |
| Reentregas y multas por divergencia de pedido | −USD 210.000 | −USD 725.000 | −USD 515.000 | −245,2 % |
| Gastos administrativos y sistemas heredados | −USD 1.760.000 | −USD 2.020.000 | −USD 260.000 | −14,8 % |
| Provisión para deudores dudosos (morosidad B2B) | −USD 440.000 | −USD 1.110.000 | −USD 670.000 | −152,3 % |
| Marketing institucional y generación de demanda | −USD 2.000.000 | −USD 2.000.000 | USD 0 | +0,0 % |
| EBITDA | USD 9.848.000 | USD 5.770.000 | −USD 4.078.000 | −41,4 % |
| Gastos financieros netos e intereses | −USD 810.000 | −USD 1.060.000 | −USD 250.000 | −30,9 % |
| IRPJ y CSLL provisionados | −USD 3.072.920 | −USD 1.601.400 | USD 1.471.520 | +47,9 % |
| Resultado líquido del ejercicio | USD 5.965.080 | USD 3.108.600 | −USD 2.856.480 | −47,9 % |

## Evolución trimestral
| Trimestre | Ingresos brutos ppto. | Ingresos brutos real | EBITDA ppto. | EBITDA real | Δ EBITDA |
|---|---|---|---|---|---|
| T1 | USD 10.700.000 | USD 10.850.000 | USD 2.111.000 | USD 1.780.500 | −15,7 % |
| T2 | USD 11.400.000 | USD 11.750.000 | USD 2.247.000 | USD 1.832.500 | −18,4 % |
| T3 | USD 12.700.000 | USD 12.500.000 | USD 2.601.000 | USD 1.155.000 | −55,6 % |
| T4 | USD 13.800.000 | USD 13.400.000 | USD 2.889.000 | USD 1.002.000 | −65,3 % |

![Ingresos](../../../assets/figures/fin_01_ingresos_trimestrales.png)
![Puente EBITDA](../../../assets/figures/fin_02_puente_ebitda.png)
![Tendencias](../../../assets/figures/fin_03_tendencias_deterioro.png)

## Márgenes (año completo)
| Indicador | Presupuesto | Real |
|---|---|---|
| Margen bruto / ingresos netos | 49,5 % | 47,2 % |
| Margen bruto / ingresos brutos | 40,5 % | 38,0 % |
| Margen EBITDA / ingresos brutos | 20,3 % | 11,9 % |
| Margen EBITDA / ingresos netos | 24,8 % | 14,8 % |
| Margen neto / ingresos brutos | 12,3 % | 6,4 % |
| Fletes / ingresos brutos | 4,9 % | 7,7 % |
| Reentregas / ingresos brutos | 0,4 % | 1,5 % |
| Provisión PDD / ingresos brutos | 0,9 % | 2,3 % |
| Cancelaciones / ingresos brutos | 1,2 % | 2,5 % |
| Gastos administrativos / ingresos brutos | 3,6 % | 4,2 % |

## Indicadores operativos
![Indicadores](../../../assets/figures/ops_01_indicadores_vs_meta.png)

## Hallazgos principales
1. Los ingresos brutos reales (USD 48,5 M) quedan solo 0,2 % bajo el presupuesto, pero el EBITDA cae 41 % (USD 9,85 M → 5,77 M) y el resultado líquido 48 %.
2. Cinco líneas explican la mayor parte de la brecha y empeoran en cada trimestre: fletes (−USD 1,36 M), cancelaciones (−USD 675 mil), provisión PDD (−USD 670 mil), reentregas (−USD 515 mil) y gastos administrativos (−USD 260 mil).
3. El canal B2B supera el presupuesto en T1–T2 y queda bajo él en T3–T4 (−3,4 % y −5,7 %); D2C lo supera desde T2.
4. Por producto: SmartDesk (−4,2 %) y Silence (−5,8 %) bajo presupuesto; ErgoPro (+1,5 %) y Accesorios (+3,7 %) sobre él (hoja con alcance distinto: USD 47,4 M).
5. El margen EBITDA real sobre ingresos brutos es 11,9 % frente a 20,3 % presupuestado; en T4 cae a 7,5 %.

Detalle de anomalías y calidad de datos: [anomalias_y_calidad.md](anomalias_y_calidad.md). Proyección: [proyeccion.md](proyeccion.md).
