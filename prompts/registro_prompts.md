# Registro de prompts y uso de IA

> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11).

## Herramienta y modelo efectivamente utilizados
- **Herramienta:** Claude Code (aplicación de escritorio, pestaña Code) en Windows 11.
- **Modelo:** Claude Opus 5.5 (Anthropic).
- **Capacidades usadas:** lectura de archivos, ejecución de Python (pandas, openpyxl, matplotlib, plotly, streamlit, pytest), Git y GitHub CLI, búsqueda web y lectura de fuentes oficiales mediante subagentes, navegador integrado para probar el dashboard.
- **No se usó** la interfaz web de claude.ai ni la función Live Artifacts mencionada en la plantilla. El equivalente del "panel generado" es la aplicación Streamlit de este repositorio. Esto se declara para no atribuir resultados a una herramienta que no se usó.
- El dashboard **no** llama a ningún modelo de IA en tiempo real.

## Prompt maestro (real)
El estudiante entregó a Claude Code un prompt de misión de 26 secciones que define el rol, el alcance (Ruta 0 + Ruta 4 con etapa opcional), las restricciones éticas y de datos, y los criterios de finalización. Resumen fiel de sus instrucciones clave:
> Ejecuta integralmente el Challenge Taranis Black (Ruta 0 + Ruta 4). Usa los datos oficiales como fuente de verdad, documenta diferencias de alcance sin ajustar datos, distingue datos observados, estimaciones y supuestos, no sumes pérdidas superpuestas, no entrenes modelos sin datos suficientes, no inventes accesos ni resultados y mantén la supervisión humana en decisiones de crédito, facturación, pagos y comunicaciones.

El texto completo no se publica porque contiene datos personales del estudiante.

## Instrucciones operativas (desglose del prompt maestro en la sesión de Claude Code)
Los textos P1–P7 son una **reformulación fiel** de cómo se desglosó el prompt maestro en tareas; no son textos literales tecleados por el estudiante. Cada instrucción se tradujo en código revisable; la "salida" es el archivo indicado, verificable con `pytest`.

| # | Etapa | Prompt | Entrada | Salida verificable |
|---|---|---|---|---|
| P1 | Limpieza | "Lee las tres hojas de `05_Finanzas_Presupuesto_vs_Real.xlsx` sin modificarlo. Valida nombres de hojas, encabezados y etiquetas por fila; convierte porcentajes almacenados como texto; extrae números de textos con unidades; documenta incidencias de calidad y alcance sin ajustar ningún dato." | Excel original | `src/taranis/data.py`, `data/processed/*.csv`, `quality_issues.csv` |
| P2 | Auditoría de cálculos | "Recalcula todos los subtotales, totales anuales y variaciones `(Real − Presupuesto)/|Presupuesto|` y compáralos con los valores del Excel. Verifica también la tasa implícita de IR/CSLL y las variaciones por producto. Reporta toda diferencia mayor a USD 0,5." | Excel original | `verification.csv` (205/205 controles OK) |
| P3 | Análisis financiero | "Calcula márgenes sobre ingresos brutos y netos, el puente EBITDA presupuesto→real y las líneas cuya desviación empeora cada trimestre. No mezcles alcances (estado de resultados vs hoja por producto)." | Datos procesados | `margins.csv`, `ebitda_bridge.csv`, `trends.csv` |
| P4 | Anomalías | "Identifica desviaciones materiales con umbrales explícitos y justificados (anual ≥ USD 250 mil o ≥ 25 % con ≥ USD 100 mil; trimestral ≥ USD 100 mil y ≥ 20 %). Para cada una: partida, período, presupuesto, real, desviación absoluta y %, interpretación, posible causa, evidencia, confianza y acción. Separa anomalías financieras de errores de calidad de datos." | Datos procesados + hoja 3 + documento SIPOC | `anomalies.csv`, `anomalias_y_calidad.md` |
| P5 | Interpretación | "Explica las anomalías para una directora ejecutiva, distinguiendo hechos observados, estimaciones del kit e hipótesis. No afirmes causalidad con evidencia descriptiva." | Anomalías | `informe_financiero.md`, resumen ejecutivo |
| P6 | Proyección | "Con solo 4 trimestres, no entrenes modelos de series temporales. Proyecta el próximo trimestre en USD con escenarios conservador, base y optimista a partir del T4 real y supuestos explícitos (crecimiento por canal, proporciones de costo, recuperación operativa). Agrega sensibilidad, riesgos y limitaciones." | Datos procesados | `projection.csv`, `sensitivity.csv`, `proyeccion.md` |
| P7 | Recomendaciones y ROI | "Construye un ROI por iniciativa en tres escenarios. Asigna cada bolsa de pérdida del kit a una sola iniciativa, convierte ventas perdidas con un margen de contribución, separa capacidad liberada de ahorro de caja y marca todo valor ajeno al kit como supuesto." | Hoja 3 + salarios agregados | `roi.csv`, `Modelo_ROI_Taranis_Black.xlsx` |
| P8 | Auditoría independiente | Prompt de revisión en modo solo lectura entregado a un subagente de Claude Code: contrastar el informe con la plantilla y la guía oficiales, recalcular cifras clave contra el Excel, revisar referencias legales y enlaces, y clasificar hallazgos por severidad. | Repositorio + informe + materiales oficiales | `docs/qa/auditoria_final.md` (27 puntos revisados; correcciones aplicadas) |

### Ejemplo de entrada y salida (P2)
- **Entrada:** fila 21 del Excel (EBITDA) T3: presupuesto 2.601.000; real 1.155.000; variación −0,5559.
- **Salida:** EBITDA T3 recalculado desde componentes = 1.155.000 (diferencia 0); variación recalculada −0,555940… (diferencia < 1e-9) → control OK.

### Ejemplo de entrada y salida (P4)
- **Entrada:** fletes anual presupuesto −2.380.000; real −3.740.000.
- **Salida:** AN-03 · desviación −USD 1.360.000 (−57,1 %) · Crítica · causa posible: fletes de emergencia y duplicados por errores de transcripción · confianza: alta para el dato, media para la causa.

## Errores detectados y correcciones realizadas
| # | Error o riesgo detectado | Corrección |
|---|---|---|
| 1 | La primera regla de severidad clasificaba como "Crítica" toda desviación ≤ −100 %, incluso de montos pequeños (p. ej., PDD T2 −USD 115 mil). | Se exigió además un monto mínimo; ahora es "Alta". |
| 2 | Riesgo de sumar los impactos de la hoja 3 (USD 3,89 M) como ahorro recuperable. | Se documentó la superposición (DQ-10); cada bolsa se asigna a una sola iniciativa y con captura parcial. |
| 3 | La cifra de USD 1,11 M de morosidad es la provisión total, no el exceso. | El ROI usa solo el exceso (USD 670 mil). |
| 4 | Las fuentes secundarias indicaban que la Ley 21.719 regía desde el 1-12-2026. | Se verificó la Ley 21.855 (publicada el 23-11-2026), que posterga la vigencia al 15-10-2027; la política se ajustó. |
| 5 | Primera versión del informe: tablas anidadas más anchas que la columna de contenido y resumen ejecutivo de más de 15 líneas. | Se ajustaron anchos de columna y se reescribió el resumen en 14 líneas. |
| 6 | Las etiquetas de la matriz Esfuerzo × Impacto se superponían. | Se acortaron y reubicaron. |
| 7 | Auditoría final: con el CMV al promedio anual, el escenario "conservador" proyectaba un EBITDA mayor que el T4 real. | El CMV de la proyección usa la proporción real de T4; nueva prueba lo verifica. |
| 8 | Auditoría final: la Ley 21.855 estaba confirmada solo con fuentes secundarias. | Se leyó el texto oficial en BCN (LeyChile, idNorma 1230520); confirma la postergación al 15-10-2027. |

## Prompts reutilizables para claude.ai (plantillas, no ejecutadas por separado)
Para quien quiera repetir el análisis cargando el Excel en claude.ai:
1. *"Actúa como controller. Te adjunto un estado de resultados presupuesto vs real en USD de una empresa ficticia. Antes de analizar, lista las hojas, columnas, tipos y cualquier inconsistencia. No corrijas datos: repórtalos."*
2. *"Recalcula subtotales y variaciones con la fórmula (Real − Presupuesto)/|Presupuesto| y muéstrame una tabla de diferencias contra el archivo."*
3. *"Con umbrales de materialidad que justifiques, identifica las desviaciones materiales y clasifícalas por severidad; separa anomalías financieras de problemas de calidad de datos."*
4. *"Proyecta el próximo trimestre en tres escenarios con supuestos explícitos; no uses modelos estadísticos con 4 observaciones; indica sensibilidad y limitaciones."*
