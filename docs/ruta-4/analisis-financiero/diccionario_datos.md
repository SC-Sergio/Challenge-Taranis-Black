# Diccionario de datos
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-28.


## Archivo fuente: 05_Finanzas_Presupuesto_vs_Real.xlsx
| Hoja | Filas × columnas útiles | Contenido | Tipos |
|---|---|---|---|
| Resultados_trimestrales | 19 líneas × 16 columnas | Estado de resultados por trimestre (presupuesto, real, variación %) y total anual | Números (USD) y proporciones; costos negativos |
| Ingresos_por_producto | 5 filas × 8 columnas | Ingresos anuales por línea de producto, margen bruto y cuello de botella | Montos numéricos; participación y margen como texto con "%" |
| Cuellos_de_botella_y_costos | 5 filas × 6 columnas | Indicadores operativos: meta, actual, desviación, impacto anual y causa | Texto con unidades (se extraen números) |

Valores faltantes: ninguno en las celdas de datos. Duplicados: ninguno. Fórmulas: 0.

## Archivos procesados (data/processed)
| Archivo | Campo | Unidad | Descripción |
|---|---|---|---|
| pl_wide.csv | key | texto | Clave estable de la línea del estado de resultados |
| pl_wide.csv | etiqueta_original | texto | Rótulo original en el Excel |
| pl_wide.csv | etiqueta | texto | Rótulo normalizado en español |
| pl_wide.csv | tipo | texto | ingreso, deduccion, costo, gasto, financiero, impuesto_renta o subtotal |
| pl_wide.csv | T1_ppto … T4_real | USD | Presupuesto y real trimestral (costos con signo negativo) |
| pl_wide.csv | anual_ppto / anual_real | USD | Totales anuales según el Excel (verificados) |
| pl_long.csv | periodo | texto | T1, T2, T3, T4 o anual |
| pl_long.csv | desv_abs | USD | Real − Presupuesto (positivo = favorable) |
| pl_long.csv | desv_pct | proporción | (Real − Presupuesto) / /Presupuesto/ |
| products.csv | participacion_declarada | proporción | Participación declarada en el Excel (texto convertido) |
| products.csv | ppto_anual / real_anual | USD | Ingresos anuales por línea de producto |
| products.csv | margen_bruto_declarado | proporción | Margen bruto medio declarado (definición no especificada) |
| operations.csv | meta / actual | número | Valor numérico extraído del texto (unidad en columna 'unidad') |
| operations.csv | impacto_anual_usd | USD/año | Impacto económico estimado declarado en la hoja 3 |
| anomalies.csv | severidad | texto | Crítica, Alta, Media o Informativa (favorable) según criterios de materialidad |
| projection.csv | escenario | texto | Conservador, Base u Optimista (próximo trimestre, T1 del año siguiente) |
| roi.csv | beneficio_monetario_anio1 | USD | Reducción de pérdidas monetarias estimada en el año 1 |
| roi.csv | valor_capacidad_liberada | USD | Horas liberadas × costo hora: NO es ahorro de caja |
| cost_rates.json | costo_hora_* | USD/hora | Salario mensual promedio agregado / 176 horas (sin cargas sociales) |
