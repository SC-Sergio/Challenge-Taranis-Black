# Metodología

## 1. Principios de trabajo
- **Fuente de verdad:** los archivos del kit oficial. El contexto del enunciado se contrasta contra ellos.
- **Sin ajustes arbitrarios:** las diferencias entre hojas se documentan (registro DQ-01 a DQ-17), no se corrigen.
- **Tipos de cifra:** *observado* (dato del kit), *estimación del kit* (impactos de la hoja 3), *cálculo propio* (variaciones, márgenes, anomalías) y *supuesto propio* (escenarios, costos de implementación, capturas, adopción). Todo documento indica de qué tipo es cada cifra.
- **Reproducibilidad:** todo resultado se genera por scripts y se valida con pruebas.

## 2. Procesamiento de datos
1. Lectura en modo solo lectura con openpyxl; validación de hojas, encabezados y etiquetas esperadas (falla con `SchemaError` si cambian).
2. Normalización de etiquetas (español) conservando la original; conversión de porcentajes en texto y extracción de números de textos con unidades.
3. Recalculo independiente de 205 controles: subtotales (ingresos, ingresos netos, utilidad bruta, EBITDA, resultado líquido), totales anuales, variaciones %, tasa implícita de IR/CSLL (34 %) y variaciones por producto. Resultado: 205/205 coincidencias.
4. Exportación de agregados publicables a `data/processed`.

## 3. Convenciones financieras
- Costos y deducciones con signo negativo (como en el Excel).
- Variación = Real − Presupuesto; variación % = (Real − Presupuesto) / |Presupuesto|; positivo = favorable.
- Márgenes informados sobre ingresos brutos y sobre ingresos netos, con el denominador explícito.

## 4. Anomalías
Umbrales de materialidad justificados por tamaño relativo (≈ 0,5 % de ingresos, ≈ 4 % del EBITDA real) y severidad por monto y porcentaje; los subtotales se tratan como indicadores de resultado. Ver [anomalías](docs/ruta-4/analisis-financiero/anomalias_y_calidad.md).

## 5. Proyección
Escenarios desde el T4 real con crecimiento por canal descriptivo (promedio de crecimiento trimestral observado en el escenario base) y proporciones de costo explícitas. Sin modelos estadísticos por tener solo cuatro observaciones. Sensibilidad por supuesto.

## 6. Priorización y ROI
- Matriz Esfuerzo × Impacto con escala 1–5 y pesos explícitos; puntajes = juicio experto documentado.
- ROI anual por iniciativa con tres escenarios: beneficios monetarios solo a partir de bolsas de pérdida del kit, cada una asignada a una iniciativa, con captura parcial, adopción y meses en operación; ventas perdidas convertidas con margen de contribución; capacidad liberada reportada aparte (no es ahorro de caja).

## 7. Diagnóstico Lean
SIPOC y AS-IS a partir del documento 06 del kit (sin inventar tiempos); Ishikawa 6M con las evidencias oficiales; selección de tres causas raíz por evidencia, impacto, factibilidad y relación con otras causas; TO-BE como propuesta futura con puntos de supervisión humana.

## 8. Gobernanza
Política alineada con LGPD (aplicable al caso), normativa chilena (vigente y futura, con su alcance territorial) y NIST AI RMF. Fuentes verificadas en [FUENTES.md](FUENTES.md).

## 9. Calidad
Pruebas automatizadas (pytest, streamlit.testing), recalculo de la hoja Excel con un motor de fórmulas independiente, capturas reales del dashboard en tres tamaños con verificación automática de excepciones, desbordes y superposiciones, y auditoría final independiente. Ver [informe QA](docs/qa/informe_qa.md).
