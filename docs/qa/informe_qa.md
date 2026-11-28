# Informe de control de calidad (QA)

> Generado por `scripts/build_qa_report.py` el 2026-11-27 23:36 a partir de una ejecución real de `pytest` (resultado crudo: [resultados_pytest.xml](resultados_pytest.xml)).

## Resumen
| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | 96 |
| Aprobadas | 96 |
| Fallidas / con error | 0 / 0 |
| Omitidas | 0 |
| Entorno | Windows 11, Python 3.12.10 |

## Pruebas automatizadas por módulo
| Módulo | Qué verifica | Aprobadas | Fallidas | Omitidas |
|---|---|---|---|---|
| Artefactos, referencias y privacidad | Figuras y datos procesados existen, enlaces internos válidos, sin materiales privados, secretos ni correos personales | 36 | 0 | 0 |
| Dashboard (streamlit.testing) | Las 7 vistas sin excepciones, KPIs, filtros, simuladores que recalculan, costos cero sin error | 13 | 0 | 0 |
| Lectura, esquema y cálculos financieros | Lectura del Excel, errores de esquema, parsing de unidades, cifras de referencia, 205 controles, márgenes, puente EBITDA, anomalías, proyección con segunda implementación | 34 | 0 | 0 |
| Modelo de ROI y priorización | Fórmulas de ROI, margen de contribución, prorrateo, división por cero, capacidad fuera del ROI, sin doble conteo, pesos y orden | 11 | 0 | 0 |
| Hoja Excel con fórmulas | Recalculo con motor independiente (formulas) y comparación con Python | 2 | 0 | 0 |

No hubo pruebas fallidas en esta ejecución.

## Verificaciones clave (resultado esperado vs obtenido)
| Prueba | Resultado esperado | Resultado obtenido | Estado | Evidencia |
|---|---|---|---|---|
| Recalculo del Excel financiero | 205 controles coinciden (tolerancia USD 0,5) | 205/205 | APROBADA | `data/processed/verification.csv` |
| Cifras de referencia de la consigna | Ingresos 48,6/48,5 M; EBITDA 9,848/5,77 M; resultado 5,965/3,109 M; B2B 33,6 M | Coinciden exactamente | APROBADA | `test_reference_figures` |
| Proyección (segunda implementación) | Igual resultado con cálculo independiente | Coincide | APROBADA | `test_projection_base_independent` |
| Hoja Excel ROI recalculada por motor independiente | 45 valores iguales al modelo Python | Coinciden | APROBADA | `test_workbook_matches_python` |
| División por cero | ROI y variaciones devuelven "n/d" sin error | Correcto | APROBADA | `test_safe_div_zero_and_nan`, `test_zero_costs_gives_nan_roi`, `test_roi_simulator_zero_costs_no_crash` |
| Privacidad del repositorio | Sin `private/`, ZIP, plantillas, datos de RR. HH. ni correos personales | Correcto | APROBADA | `test_private_material_not_published`, `test_no_secrets_or_personal_emails` |

## Pruebas del dashboard en navegador real (Microsoft Edge vía Playwright)
Fecha: 2026-11-27T23:22:03. Comprobaciones automáticas en cada captura: excepciones de Streamlit, desborde horizontal y superposición de tarjetas KPI. Además se revisaron visualmente las capturas (textos legibles, gráficos y tablas visibles).

| Prueba | Esperado | Obtenido | Estado | Evidencia |
|---|---|---|---|---|
| Vista 1 · 1920x1080 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=1, tablas=0 | APROBADA | [dashboard_1_resumen_1920x1080.png](../../evidencias/capturas/dashboard_1_resumen_1920x1080.png) |
| Vista 2 · 1920x1080 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=6, tablas=1 | APROBADA | [dashboard_2_financiero_1920x1080.png](../../evidencias/capturas/dashboard_2_financiero_1920x1080.png) |
| Vista 3 · 1920x1080 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=5, tablas=1 | APROBADA | [dashboard_3_operaciones_1920x1080.png](../../evidencias/capturas/dashboard_3_operaciones_1920x1080.png) |
| Vista 4 · 1920x1080 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=0, tablas=2 | APROBADA | [dashboard_4_anomalias_1920x1080.png](../../evidencias/capturas/dashboard_4_anomalias_1920x1080.png) |
| Vista 5 · 1920x1080 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=2, tablas=1 | APROBADA | [dashboard_5_escenarios_1920x1080.png](../../evidencias/capturas/dashboard_5_escenarios_1920x1080.png) |
| Vista 6 · 1920x1080 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=1, tablas=1 | APROBADA | [dashboard_6_roi_1920x1080.png](../../evidencias/capturas/dashboard_6_roi_1920x1080.png) |
| Vista 7 · 1920x1080 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=0, tablas=1 | APROBADA | [dashboard_7_gobernanza_1920x1080.png](../../evidencias/capturas/dashboard_7_gobernanza_1920x1080.png) |
| Vista 1 · 1366x768 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=1, tablas=0 | APROBADA | [dashboard_1_resumen_1366x768.png](../../evidencias/capturas/dashboard_1_resumen_1366x768.png) |
| Vista 5 · 1366x768 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=2, tablas=1 | APROBADA | [dashboard_5_escenarios_1366x768.png](../../evidencias/capturas/dashboard_5_escenarios_1366x768.png) |
| Vista 6 · 1366x768 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=1, tablas=1 | APROBADA | [dashboard_6_roi_1366x768.png](../../evidencias/capturas/dashboard_6_roi_1366x768.png) |
| Vista 1 · movil_390x844 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=1, tablas=0 | APROBADA | [dashboard_1_resumen_movil_390x844.png](../../evidencias/capturas/dashboard_1_resumen_movil_390x844.png) |
| Vista 5 · movil_390x844 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=2, tablas=1 | APROBADA | [dashboard_5_escenarios_movil_390x844.png](../../evidencias/capturas/dashboard_5_escenarios_movil_390x844.png) |
| Vista 6 · movil_390x844 | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones=0, desborde=False, superposiciones=0, gráficos=1, tablas=1 | APROBADA | [dashboard_6_roi_movil_390x844.png](../../evidencias/capturas/dashboard_6_roi_movil_390x844.png) |

## Limitaciones de QA
- La revisión visual del informe en Google Docs depende de la importación (ver ESTADO_ACTUAL.md).
- Las pruebas que requieren el kit privado se omiten en un clon público; en este equipo se ejecutaron todas.
- No se mide cobertura de código (no se instaló herramienta de cobertura); no se informa ningún porcentaje.
