# Guía de comprensión del proyecto

> Material de estudio para revisar y defender el trabajo antes de entregarlo. **No es evidencia de una revisión personal ya realizada**: está pensado para que el estudiante la haga.

## 1. ¿Qué problema tiene Taranis Black?
Vende bien (USD 48,5 M, casi igual al presupuesto), pero gana mucho menos de lo previsto: EBITDA USD 5,77 M frente a 9,85 M (−41 %). El dinero se pierde en la operación: fletes de emergencia, reentregas, pedidos cancelados, morosidad y horas extras. El origen es un flujo de pedidos manual (PDF por correo, aprobaciones de crédito por una sola persona, datos copiados a mano entre tres planillas y un ERP sin API).

## 2. ¿Por qué la Ruta 4?
Porque el problema financiero más grande del kit está en Finanzas y Operaciones: el EBITDA cae por costos operativos y las métricas más alejadas de su meta (crédito 12×, divergencias de facturación 13,6×) son de ese proceso. Además, la Ruta 4 permite trabajar con datos cuantitativos verificables.

## 3. Los tres casos de uso
| Caso | En una frase | Tipo de IA |
|---|---|---|
| IA-1 | Leer la propuesta en PDF, validarla con reglas y preparar el expediente de crédito para que una persona apruebe según una matriz de alzada | Generativa + OCR (+ reglas, que no son IA) |
| IA-2 | Conciliar automáticamente lo que coincide y alertar lo atípico para cerrar el mes más rápido | Reglas en la fase 1 (no es IA); aprendizaje no supervisado de anomalías en la fase 2 + generativa para explicar |
| IA-3 | Ayudar al vendedor a registrar el CRM y a enviar propuestas completas, siempre revisadas por él | Generativa |

## 4. ¿Cómo se priorizaron?
Matriz Esfuerzo × Impacto con 6 criterios de impacto y 7 de esfuerzo, cada uno con un peso. IA-1 tiene el mayor impacto (4,9) aunque cuesta más (3,1); IA-3 es la de menor esfuerzo (2,4); IA-2 depende de los datos que genera IA-1. Orden: IA-1 → IA-3 → IA-2. Importante: los puntajes son **juicio experto**, no mediciones.

## 5. ¿Cómo se calculó el ROI?
- Fórmula: ROI = (beneficios − costos) / costos × 100.
- Beneficios = pérdidas estimadas del kit × porcentaje que se logra reducir × adopción × meses en uso / 12.
- Cada pérdida se asigna a **una sola** iniciativa (para no contarla dos veces).
- Los pedidos cancelados son ventas perdidas, no utilidad: se multiplican por un margen de contribución del 38 %.
- Las horas liberadas **no** se cuentan como ahorro de dinero (las personas no dejan de cobrar); se muestran aparte.
- Resultado base: IA-1 ROI 26 % en el año 1; IA-2 −24 % (se recupera en ~11 meses de operación); IA-3 sin beneficio monetario modelado.

## 6. Las cifras financieras clave
| Cifra | Valor | Qué significa |
|---|---|---|
| Ingresos brutos | USD 48,5 M (ppto 48,6) | Ventas antes de impuestos y cancelaciones |
| Ingresos netos | USD 39,0 M | Después de impuestos sobre ventas (17 %) y cancelaciones |
| EBITDA | USD 5,77 M (ppto 9,85) | Resultado operativo antes de intereses e impuestos |
| Margen EBITDA | 11,9 % (ppto 20,3 %) | EBITDA / ingresos brutos |
| Resultado líquido | USD 3,11 M (ppto 5,97) | Ganancia final |

## 7. ¿Por qué hay diferencias entre fuentes?
Las hojas tienen alcances distintos: el estado de resultados suma USD 48,5 M y la hoja por producto USD 47,4 M; los USD 1,25 M de pedidos cancelados son una estimación de ventas perdidas, no la línea contable de cancelaciones (USD 1,235 M); los USD 1,11 M de morosidad son la provisión total, no el exceso (USD 670 mil). No se "arreglan" los datos: se documentan (17 incidencias).

## 8. SIPOC
Mapa de alto nivel del proceso: **S**uppliers (quién entrega insumos), **I**nputs (qué entra), **P**rocess (5 pasos), **O**utputs (qué sale) y **C**ustomers (quién recibe). Sirve para delimitar el alcance: desde la propuesta firmada hasta el despacho.

## 9. Ishikawa
Diagrama de espina de pescado que ordena las causas en 6 categorías (Método, Máquina, Mano de obra, Material, Medición, Medio ambiente). Las causas vienen de las auditorías del kit.

## 10. Las tres causas prioritarias
1. Aprobación de crédito centralizada y sin reglas (espera de 24–48 h).
2. Captura manual de datos de la propuesta (errores, fletes duplicados, reentregas).
3. Datos maestros fragmentados (3 planillas + ERP desactualizado).
Ojo: los datos son descriptivos; se presentan como causas probables, no demostradas estadísticamente.

## 11. ¿Cómo funciona el dashboard?
Aplicación Streamlit con 7 vistas que lee `data/processed`. Calcula en el momento (Python) las proyecciones y el ROI cuando se cambian los supuestos. No usa IA en tiempo real ni necesita claves API. Se ejecuta con `run_dashboard.bat`.

## 12. ¿Cómo se hicieron las proyecciones?
Desde el T4 real: base = crecimiento promedio trimestral observado por canal (B2B 5,3 %, D2C 12,0 %) con las proporciones de costo de T4 (incluido el CMV, 43,5 % de los ingresos brutos); conservador = B2B −3 % y D2C +3 %; optimista = base + recuperar 25 % de la brecha operativa. Resultado de EBITDA: conservador USD 0,98 M, base USD 1,16 M, optimista USD 1,51 M (T4 real: USD 1,00 M). No se usan modelos estadísticos porque 4 trimestres son muy pocos.

## 13. Limitaciones
Un solo año de datos agregados, sin detalle por pedido ni cliente; supuestos de costos y capturas no validados; normativa citada como propuesta académica.

## 14. Gobernanza
Política con herramientas autorizadas (cuentas empresariales), clasificación de la información, usos permitidos y prohibidos, supervisión humana, prevención de sesgos y alucinaciones, incidentes (3 días hábiles ante la ANPD), comité de 8 integrantes y auditoría semestral. LGPD aplica a las operaciones en Brasil; en Chile hoy rige la Ley 19.628 y la Ley 21.719 entrará en vigencia el 15-10-2027.

## 15. ¿Cómo se usó la IA en este trabajo?
Claude (Opus 5.5) en Claude Code leyó los archivos, escribió y ejecutó el código de análisis, generó gráficos y documentos y verificó los cálculos con pruebas. El estudiante debe revisar el contenido, entenderlo y decidir si lo presenta.

## 16. ¿Dónde hay supervisión humana?
Aprobación de crédito, resolución de excepciones y emisión de facturas (IA-1); revisión de alertas y ajustes contables (IA-2); envío de toda comunicación a clientes (IA-3).

## Preguntas probables y respuestas
1. **¿Por qué el EBITDA cae tanto si las ventas casi cumplen el presupuesto?** Porque los costos operativos (fletes, reentregas, provisiones, cancelaciones) crecieron muy por encima de lo presupuestado, sobre todo en T3–T4.
2. **¿Por qué no entrenaste un modelo predictivo?** Con 4 trimestres agregados cualquier modelo sería poco confiable; preferí escenarios con supuestos explícitos.
3. **¿Una regla de negocio es IA?** No. La matriz de alzada y las validaciones son reglas; la IA está en leer PDF variables, redactar resúmenes y, a futuro, detectar atípicos.
4. **¿Por qué no sumaste los USD 3,89 M de impactos de la hoja 3?** Porque se superponen y no todos son utilidad recuperable (ventas perdidas, provisión total).
5. **¿Qué harías primero el lunes?** Aprobar la matriz de alzada con un SLA de 4 horas y un formulario estándar de pedido: no requiere IA y ataca la espera más larga.
6. **¿Cómo integras la IA con un ERP sin API?** Con importación controlada de archivos estructurados o RPA supervisada; nunca conectando la IA directamente.
7. **¿Qué pasa si la IA extrae mal un dato?** Las reglas lo detectan contra catálogo y registro del cliente; si la confianza es baja, va a excepción; una persona confirma antes de facturar.
8. **¿La LGPD aplica en Chile?** No por sí sola: aplica a tratamientos en Brasil. En Chile rige la Ley 19.628 y, desde el 15-10-2027, la Ley 21.719.
9. **¿El ROI está garantizado?** No. Es un modelo con supuestos; por eso el plan empieza con un piloto que mide los resultados antes de ampliar.
10. **¿Por qué IA-3 tiene ROI monetario −100 %?** Porque su beneficio es capacidad y calidad de propuestas; el aumento de ventas no se puede estimar con el kit y no quise inventarlo.
11. **¿Cómo evitas el sesgo en crédito?** Solo variables financieras objetivas, prohibición de datos sensibles y sus aproximaciones, revisión humana y auditoría semestral.
12. **¿Qué diferencia hay entre los dos "5 días"?** Uno es el ciclo pedido–despacho (> 5 días hábiles; meta 24 h) y otro el retraso del cierre contable (7 días vs 2).
13. **¿Por qué el escenario conservador queda por debajo del T4?** Porque mantiene todas las proporciones de costo de T4 (también el CMV) y supone menos ventas B2B. En la auditoría final se corrigió una versión anterior que usaba el CMV promedio del año y daba un conservador mayor que el T4 real.
14. **¿Cómo puede IA-2 tener ROI del año 1 negativo y recuperarse en menos de 12 meses?** El ROI del año 1 incluye la rampa de adopción; la recuperación se calcula con el flujo mensual a adopción plena. Son dos medidas distintas y el informe lo aclara.
15. **¿Todos los costos empeoran cada trimestre?** No todos. Fletes, reentregas, provisión PDD, cancelaciones y gastos administrativos empeoran en cada trimestre en USD y frente al presupuesto; gastos comerciales, marketing y mano de obra se mantienen cerca del presupuesto.
16. **¿Usaste claude.ai o Live Artifacts, como sugiere el kit?** No. Se usó Claude Code; el panel equivalente es la app Streamlit del repositorio, y así se declara en el informe.
17. **¿Está verificada la postergación de la Ley 21.719?** Sí: el texto oficial de la Ley 21.855 en la BCN (D.O. 23-11-2026) fija su entrada en vigencia el 15-10-2027. La política es una propuesta académica, no una certificación de cumplimiento.
