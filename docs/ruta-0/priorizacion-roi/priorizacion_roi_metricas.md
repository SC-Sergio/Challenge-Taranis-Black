# Priorización, ROI y métricas (Ruta 0 · Etapa 2)
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-27.


## 1. Matriz Esfuerzo × Impacto

![Matriz](../../../assets/figures/r0_02_matriz_esfuerzo_impacto.png)

| Orden | Iniciativa | Impacto | Esfuerzo | Índice (I − E) | Cuadrante |
|---|---|---|---|---|---|
| IA-1 | Procesamiento inteligente de pedidos y precalificación crediticia | 4.9 | 3.1 | 1.8 | Proyecto estratégico (alto impacto, alto esfuerzo) |
| IA-3 | Copiloto comercial B2B con validación de propuestas en origen | 3.3 | 2.4 | 0.9 | Victoria rápida (alto impacto, menor esfuerzo) |
| IA-2 | Detección de anomalías financieras y conciliación asistida | 3.35 | 3.1 | 0.25 | Proyecto estratégico (alto impacto, alto esfuerzo) |

Escala 1–5 (1 = bajo, 5 = alto). En esfuerzo, "Disponibilidad de datos (inversa)" puntúa alto cuando faltan datos.

| Criterio de impacto | Peso | IA-1 | IA-2 | IA-3 |
|---|---|---|---|---|
| Reducción de costos | 25% | 5 | 3 | 2 |
| Reducción de errores | 20% | 5 | 4 | 3 |
| Impacto en clientes | 20% | 5 | 2 | 4 |
| Ahorro de tiempo | 15% | 5 | 4 | 4 |
| Productividad | 10% | 4 | 4 | 4 |
| Alineación estratégica | 10% | 5 | 4 | 4 |

| Criterio de esfuerzo | Peso | IA-1 | IA-2 | IA-3 |
|---|---|---|---|---|
| Complejidad técnica | 20% | 4 | 3 | 2 |
| Disponibilidad de datos (inversa) | 20% | 2 | 4 | 2 |
| Integración con sistemas | 20% | 4 | 4 | 3 |
| Costo | 15% | 3 | 2 | 2 |
| Capacitación | 10% | 2 | 2 | 3 |
| Riesgo | 10% | 3 | 2 | 3 |
| Dependencias | 5% | 3 | 4 | 2 |

**Justificación de los puntajes (juicio experto documentado, no mediciones):**
- **IA-1** obtiene el máximo impacto porque actúa sobre las tres bolsas de pérdida más grandes asignables (pedidos cancelados, fletes duplicados, errores de facturación) y sobre el indicador más alejado de su meta (crédito: 12× la meta). Su esfuerzo es alto por la complejidad (OCR + modelo de lenguaje + reglas + RPA) y por la integración con un ERP sin API.
- **IA-2** tiene impacto medio-alto en tiempo y errores del cierre, pero poco efecto directo en clientes. Su esfuerzo es alto porque el kit no trae datos transaccionales (disponibilidad de datos = 4) y depende de la estructuración que produce IA-1.
- **IA-3** tiene impacto medio (sobre todo capacidad comercial y calidad de propuestas) y el menor esfuerzo: usa herramientas generativas estándar y datos ya disponibles.

**Orden de implementación y dependencias:** IA-1 (fase 0 sin IA: matriz de alzada, formulario y SLA; luego piloto) → IA-3 (piloto paralelo de bajo costo que mejora la calidad de las propuestas que entran a IA-1) → IA-2 (requiere los datos estructurados de IA-1 y una fuente única de precios y catálogo).

**Plan gradual:** meses 0–1 estandarización; meses 2–3 piloto IA-1 en una línea de producto y piloto IA-3 con 6–8 vendedores; meses 4–6 ampliación de IA-1 e importación controlada al ERP; meses 6–9 IA-2 fase 1 (reglas) y fase 2 (modelo de anomalías) cuando exista historial transaccional.

## 2. Modelo de ROI (tres escenarios)

Fórmulas: **ROI (%) = (Beneficios − Costos) / Costos × 100**; **Beneficio neto = Beneficios − Costos**; **Recuperación (meses) = (inversión inicial + capacitación) / flujo neto mensual con adopción plena**.

Beneficio monetario = bolsa de pérdida × captura × adopción × meses en operación / 12. Las ventas perdidas se convierten con un margen de contribución del 38% (utilidad bruta / ingresos brutos reales). Costo hora (salario promedio agregado / 176 h, sin cargas): finanzas USD 41.03; comercial USD 43.95.

| Bolsa de pérdida | USD/año | Tipo | Fuente | Asignada a |
|---|---|---|---|---|
| horas_extras_auditorias | USD 180.000 | costo | Hoja 3: cierre contable (USD 180 mil/año) | IA-2 |
| pedidos_cancelados | USD 1.250.000 | ingreso | Hoja 3: pedidos cancelados por lentitud (USD 1,25 M/año, ventas perdidas) | IA-1 |
| fletes_duplicados | USD 960.000 | costo | Hoja 3: fletes duplicados (USD 960 mil/año) | IA-1 |
| errores_facturacion | USD 390.000 | costo | Hoja 3: cancelación de boletos e intereses (USD 390 mil/año) | IA-1 |
| exceso_pdd | USD 670.000 | costo | P&L fila 19: provisión real − presupuestada (USD 1,11 M − 0,44 M) | IA-2 |

| Caso | Escenario | Inversión | Recurrente año 1 | Capacitación | Adopción | Meses | Beneficio monetario | Beneficio neto | ROI año 1 | Recuperación (meses) | Horas liberadas | Valor capacidad (no caja) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IA-1 | Conservador | USD 140.000 | USD 24.000 | USD 10.000 | 60% | 6 | USD 54.750 | −USD 119.250 | -68,5 % | 29,3 | 162 | USD 6.647 |
| IA-1 | Base | USD 110.000 | USD 26.667 | USD 8.000 | 75% | 8 | USD 182.500 | USD 37.833 | 26,2 % | 6,1 | 440 | USD 18.053 |
| IA-1 | Optimista | USD 90.000 | USD 24.000 | USD 6.000 | 90% | 9 | USD 431.156 | USD 311.156 | 259,3 % | 2,1 | 832 | USD 34.121 |
| IA-2 | Conservador | USD 90.000 | USD 15.000 | USD 8.000 | 60% | 6 | USD 20.850 | −USD 92.150 | -81,5 % | 100,5 | 173 | USD 7.090 |
| IA-2 | Base | USD 70.000 | USD 16.000 | USD 6.000 | 75% | 8 | USD 69.500 | −USD 22.500 | -24,5 % | 11,4 | 576 | USD 23.633 |
| IA-2 | Optimista | USD 55.000 | USD 13.500 | USD 5.000 | 90% | 9 | USD 163.350 | USD 89.850 | 122,2 % | 3,6 | 1.166 | USD 47.857 |
| IA-3 | Conservador | USD 45.000 | USD 9.000 | USD 8.000 | 50% | 6 | USD 0 | −USD 62.000 | -100,0 % | No se recupera | 745 | USD 32.752 |
| IA-3 | Base | USD 35.000 | USD 9.333 | USD 6.000 | 70% | 8 | USD 0 | −USD 50.333 | -100,0 % | No se recupera | 2.318 | USD 101.894 |
| IA-3 | Optimista | USD 28.000 | USD 8.250 | USD 5.000 | 85% | 9 | USD 0 | −USD 41.250 | -100,0 % | No se recupera | 4.434 | USD 194.872 |

![ROI](../../../assets/figures/r0_03_roi_escenarios.png)

**Supuestos por iniciativa** (todos los costos de implementación, licencias, capturas y adopción son supuestos académicos):
- **IA-1:** Volumen: 180/200/220 pedidos B2B al mes (rango oficial del documento SIPOC). Revisión manual actual: 40 min/pedido (oficial). Minutos ahorrados: 15/22/28 (supuesto). Bolsas asignadas: pedidos cancelados (convertidos a margen de contribución del 38 %), fletes duplicados y errores de facturación. Integración con el ERP heredado mediante importación controlada de archivos estructurados o RPA supervisada (no hay API).
- **IA-2:** Bolsas asignadas: horas extras y auditorías (USD 180 mil) y exceso de provisión sobre presupuesto (USD 670 mil), no la provisión total. Capacidad: equipo de cierre supuesto de 6 personas; reducción de 1/2/3 días del cierre (de 7 días actuales). Las horas liberadas no se suman al beneficio monetario: parte de ellas ya está pagada como horas extras (riesgo de doble conteo).
- **IA-3:** 27 vendedores activos (SDR, consultores y ejecutivos de cuentas en la base de RR. HH. simulada). 40 % del tiempo comercial en tareas manuales (contexto oficial); 1.840 h/año por persona (supuesto). Sin beneficio monetario directo en el modelo: el aumento de conversión no puede estimarse con el kit y la reducción de errores ya se asignó a IA-1.

**Lectura honesta:** en el escenario conservador ninguna iniciativa recupera su costo en el año 1; IA-1 es la única con ROI positivo en el escenario base. IA-3 no tiene beneficio monetario modelado: su justificación es capacidad (≈ USD 101.894 de horas valorizadas en el escenario base) y calidad de propuestas, que deben medirse en el piloto antes de ampliar.

**Sensibilidad:** el simulador del dashboard (vista 6) y la hoja `Modelo_ROI_Taranis_Black.xlsx` permiten cambiar inversión, costos, adopción, meses y capturas. La variable más sensible de IA-1 es la captura de la bolsa de fletes duplicados (USD 960 mil/año).

## 3. Plan de métricas por iniciativa

| Iniciativa | Métrica | Línea base | Objetivo | Fórmula | Frecuencia | Fuente | Responsable |
|---|---|---|---|---|---|---|---|
| IA-1 | Ciclo firma → despacho | > 5 días hábiles | ≤ 24 h hábiles (mediana) | Fecha/hora despacho − fecha/hora firma | Semanal | Registro del flujo | Gerencia Financiera |
| IA-1 | Homologación de crédito | 48 h | ≤ 4 h hábiles | Aprobación − ingreso del pedido | Semanal | Bandeja de aprobación | Gerencia Financiera |
| IA-1 | Divergencias de facturación | 6,8 % de NF-e | < 0,5 % | NF-e con corrección / NF-e emitidas | Mensual | ERP | Facturación |
| IA-1 | Precisión de extracción | No existe | ≥ 98 % campos críticos | Campos correctos / campos revisados | Semanal (piloto) | Muestreo humano | Analista de procesos |
| IA-1 | Adopción | 0 % | ≥ 75 % de pedidos por el nuevo flujo (mes 6) | Pedidos por flujo nuevo / total | Mensual | Registro del flujo | Dueño del proceso |
| IA-2 | Días de cierre contable | 7 días | ≤ 4 (mes 6); 2 (meta directiva) | Días hábiles hasta cierre aprobado | Mensual | Calendario de cierre | Controller |
| IA-2 | Conciliación automática | 0 % | ≥ 70 % de partidas | Partidas conciliadas sin intervención / total | Mensual | Herramienta de conciliación | Controller |
| IA-2 | Precisión de alertas | No existe | ≥ 60 % (piloto) | Alertas confirmadas / alertas emitidas | Mensual | Registro de alertas | Controller |
| IA-2 | Horas extras de cierre | USD 180 mil/año | −40 % (escenario base) | Costo de horas extras del período | Mensual | Nómina | RR. HH. / Finanzas |
| IA-3 | Propuestas completas al primer envío | No medido | ≥ 90 % | Propuestas sin devolución / total | Semanal | Formulario / CRM | Coordinación Comercial |
| IA-3 | Horas manuales por vendedor | > 40 % del tiempo | −25 % (escenario base) | Encuesta de tiempo + registros del CRM | Trimestral | Encuesta + CRM | Coordinación Comercial |
| IA-3 | Satisfacción de usuarios | No medido | ≥ 4/5 | Promedio encuesta | Trimestral | Encuesta | Operaciones comerciales |
| Todas | Incidentes de IA | No medido | 0 incidentes graves | Incidentes registrados por severidad | Mensual | Registro de incidentes | Comité de IA |
