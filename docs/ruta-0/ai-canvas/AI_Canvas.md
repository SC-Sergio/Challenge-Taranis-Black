# AI Canvas — tres casos de uso (Ruta 0 · Etapa 1)
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-28.


Los casos se validaron contra el kit. El alcance inicial propuesto (A: pedidos y documentos; B: anomalías y conciliación; C: copiloto comercial) se mantuvo con un ajuste: la iniciativa A incorpora la **precalificación crediticia y la matriz de alzada**, porque la espera de aprobación (24–48 h) es el mayor tiempo conocido del proceso y la mayor bolsa de pérdida estimada (USD 1,25 M/año). La iniciativa C se orienta a **validar las propuestas en origen**, porque las propuestas incompletas son una causa raíz del Ishikawa.

## Clasificación por tipo de IA

| Caso | Tipo de IA | Componente de IA | Componente tradicional (no IA) |
|---|---|---|---|
| IA-1 | Generativa + visión (OCR) | Extracción de campos de PDF variables; resumen del expediente | Reglas de validación, matriz de alzada, importación controlada al ERP |
| IA-2 | Predictiva (anomalías) + generativa | Puntuación de atípicos (fase 2, con datos transaccionales); explicación preliminar | Emparejamiento por reglas, umbrales de materialidad |
| IA-3 | Generativa | Estructurar notas, redactar borradores, sugerir respuestas a objeciones | Campos obligatorios y validación contra catálogo |

Versiones visuales: `assets/figures/r0_01_ai_canvas_IA-*.png`.


## IA-1 — Procesamiento inteligente de pedidos y precalificación crediticia

![AI Canvas IA-1](../../../assets/figures/r0_01_ai_canvas_IA-1.png)

| Campo | Contenido |
|---|---|
| **Nombre** | Procesamiento inteligente de pedidos y precalificación crediticia |
| **Tipo de IA** | Generativa (extracción y resumen) + IA tradicional de visión (OCR) + reglas deterministas |
| **Problema empresarial** | El ciclo entre la firma de la propuesta y el despacho supera 5 días hábiles (meta: 24 horas hábiles). Cada pedido exige 40 minutos de revisión manual, la homologación de crédito tarda 48 h (meta: 4 h) y la transcripción manual genera divergencias de facturación (6,8 % de las NF-e) y fletes de emergencia (2,8 % de la facturación). |
| **Justificación** | Es el cuello de botella con mayor impacto económico estimado en el kit (USD 1,25 M/año en pedidos cancelados, USD 960 mil en fletes duplicados y USD 390 mil en errores de facturación) y afecta al canal B2B (~70 % de los ingresos). |
| **Usuarios y partes interesadas** | Asistentes financieros y analistas de crédito (usuarios directos); gerente financiero (aprobador); vendedores B2B; CD de Joinville; clientes corporativos. |
| **Propuesta de valor** | Convertir la propuesta en PDF en un registro estructurado y validado, con un expediente de crédito preparado y una ruta de aprobación según monto y riesgo, para que las personas dediquen su tiempo a las excepciones y no a copiar datos. |
| **Datos necesarios** | Propuestas firmadas (PDF), catálogo y tabla de precios vigente, registro del cliente (CNPJ, inscripción estatal, dirección), historial de compras del ERP, puntaje de buró consultado por personal autorizado, planilla de límites de crédito, tabla de fletes CIF/FOB. |
| **Entradas** | PDF de la propuesta + formulario estándar de pedido + datos maestros exportados del ERP. |
| **Procesamiento** | 1) OCR del PDF digitalizado; 2) un modelo de lenguaje extrae campos a un esquema fijo (cliente, ítems, códigos, cantidades, condición de pago y de flete); 3) un motor de reglas valida contra catálogo, precios, datos del cliente y límite; 4) la matriz de alzada decide quién aprueba; 5) el modelo redacta un resumen del expediente para el aprobador; 6) se genera un archivo estructurado para importación controlada al ERP. |
| **Resultados esperados** | Pedido validado o lista de excepciones con su causa; expediente de crédito resumido; ruta de aprobación; archivo de importación; registro de auditoría. |
| **Justificación de la tecnología** | El OCR y la extracción con un modelo de lenguaje resuelven la variabilidad de formatos de PDF que una regla fija no cubre. La validación y la decisión de quién aprueba son deterministas (reglas), porque deben ser explicables y auditables. No se usa un modelo predictivo de riesgo crediticio en la fase 1: el kit no contiene historial de pagos por cliente para entrenarlo. |
| **Alternativas sin IA** | Formulario web obligatorio con campos validados en origen y procedimiento estándar (se adopta como fase 0); RPA sin IA para copiar datos (frágil ante PDF variables). |
| **Requisitos técnicos** | Plataforma de procesamiento documental u OCR + modelo de lenguaje con contrato empresarial; motor de reglas; capa intermedia de validación; importación controlada de archivos al ERP heredado o RPA supervisada (no existe API); registro de auditoría. |
| **Riesgos** | Errores de extracción; alucinaciones en el resumen; tratamiento de datos personales de representantes de clientes; dependencia de la calidad de los datos maestros; resistencia del equipo; fallos de la importación al ERP. |
| **Supervisión humana** | Obligatoria. Ningún pedido se factura ni se aprueba crédito sin una persona responsable: el sistema propone y la persona decide. Las excepciones y los montos sobre el umbral pasan siempre por el gerente financiero. Revisión por muestreo de pedidos validados automáticamente. |
| **Indicadores de éxito** | Ciclo firma→despacho; tiempo de homologación de crédito; % de pedidos con excepción; divergencias de facturación; fletes de emergencia; precisión de extracción por campo. |
| **Responsables** | Patrocinador: Dirección de Finanzas. Dueño del proceso: Gerencia Financiera. Implementación: TI + analista de procesos. Usuarios clave: asistentes financieros. |
| **Criterios de aceptación** | Precisión de extracción ≥ 98 % en campos críticos en el piloto; 0 facturas emitidas sin aprobación humana registrada; ciclo mediano ≤ 24 h hábiles en pedidos sin excepción. |
| **Dependencias** | Catálogo y precios actualizados en una sola fuente; matriz de alzada aprobada por la Dirección; formulario estándar de pedido; datos maestros de clientes depurados. |
| **Limitaciones** | Los beneficios son estimaciones del kit; el ERP heredado no tiene API; el puntaje de buró debe obtenerse mediante canales contractuales autorizados. |

## IA-2 — Detección de anomalías financieras y conciliación asistida

![AI Canvas IA-2](../../../assets/figures/r0_01_ai_canvas_IA-2.png)

| Campo | Contenido |
|---|---|
| **Nombre** | Detección de anomalías financieras y conciliación asistida |
| **Tipo de IA** | Predictiva (detección de anomalías no supervisada) + reglas de conciliación + generativa para explicaciones |
| **Problema empresarial** | El cierre contable toma 7 días hábiles (meta: 2) porque la conciliación se hace copiando datos entre tres hojas de cálculo y un ERP heredado. Las desviaciones (fletes, reentregas, provisiones) se descubren al final del mes o del trimestre. |
| **Justificación** | El EBITDA real quedó 41 % bajo el presupuesto y cinco líneas operativas empeoraron en cada trimestre; detectarlas antes permite actuar dentro del período. |
| **Usuarios y partes interesadas** | Controller y analistas de controladoría (directos); coordinadores financieros; Dirección de Finanzas; auditoría. |
| **Propuesta de valor** | Conciliar automáticamente lo que coincide, priorizar lo que no coincide y alertar a tiempo sobre desviaciones materiales con una explicación verificable. |
| **Datos necesarios** | Extractos del ERP (facturas, notas fiscales, cobros), planillas de crédito, precios y fletes, presupuesto mensual por cuenta, facturas de transportistas. |
| **Entradas** | Archivos exportados periódicamente (diarios) con esquema estándar. |
| **Procesamiento** | 1) Normalización y emparejamiento por reglas (clave de pedido, NF-e, monto, fecha); 2) un modelo no supervisado puntúa registros atípicos (cuando exista historial transaccional suficiente); 3) reglas de materialidad clasifican la severidad; 4) un modelo de lenguaje redacta la explicación preliminar citando los registros. |
| **Resultados esperados** | Partidas conciliadas; cola priorizada de diferencias; alertas por severidad; borrador de explicación para la revisión humana; tablero de cierre. |
| **Justificación de la tecnología** | La conciliación de coincidencias exactas es un problema de reglas, no de IA. La detección de atípicos en miles de transacciones sí se beneficia de un modelo estadístico o de ML. Con solo 4 trimestres agregados en el kit no es posible entrenarlo: la fase inicial usa umbrales de materialidad y la fase 2 incorpora el modelo con datos transaccionales. |
| **Alternativas sin IA** | Conciliación con reglas en una base de datos o herramienta de BI y umbrales fijos (se adopta como fase 1). |
| **Requisitos técnicos** | Repositorio de datos financieros con exportaciones diarias; herramienta de conciliación; entorno de análisis; modelo de lenguaje con contrato empresarial para explicaciones. |
| **Riesgos** | Falsos positivos que generen fatiga de alertas; falsos negativos; explicaciones incorrectas; acceso indebido a información financiera confidencial. |
| **Supervisión humana** | Obligatoria. Toda alerta la revisa un analista; ningún asiento contable se registra ni corrige automáticamente; el controller aprueba los ajustes. |
| **Indicadores de éxito** | Días de cierre; % de partidas conciliadas automáticamente; tiempo de resolución de diferencias; precisión de alertas (verdaderos positivos / alertas); horas extras del cierre. |
| **Responsables** | Patrocinador: Dirección de Finanzas. Dueño: Controller. Implementación: TI/datos. Usuarios clave: analistas de controladoría. |
| **Criterios de aceptación** | Cierre ≤ 4 días hábiles a los 6 meses; ≥ 70 % de conciliación automática de partidas sin diferencia; precisión de alertas ≥ 60 % en el piloto. |
| **Dependencias** | Datos estructurados generados por IA-1; definición única de cuentas y centros de costo; exportaciones estables desde el ERP. |
| **Limitaciones** | Sin datos transaccionales en el kit; el modelo de anomalías se valida solo en la fase 2. |

## IA-3 — Copiloto comercial B2B con validación de propuestas en origen

![AI Canvas IA-3](../../../assets/figures/r0_01_ai_canvas_IA-3.png)

| Campo | Contenido |
|---|---|
| **Nombre** | Copiloto comercial B2B con validación de propuestas en origen |
| **Tipo de IA** | Generativa (asistente de redacción y registro) + validaciones deterministas del formulario |
| **Problema empresarial** | Más del 40 % del tiempo comercial se dedica a tareas manuales; el CRM se actualiza a mano y las propuestas llegan a Finanzas con campos incompletos, lo que alimenta el retrabajo del proceso de pedidos. |
| **Justificación** | Las propuestas incompletas son una causa raíz del Ishikawa (categoría Material). Corregir en origen reduce excepciones aguas abajo y libera capacidad comercial. |
| **Usuarios y partes interesadas** | SDR, consultores y ejecutivos de cuentas (directos); coordinación comercial; Finanzas como receptor de propuestas. |
| **Propuesta de valor** | Propuestas completas y coherentes con el catálogo desde el primer envío, registro del CRM asistido y borradores de comunicación revisados por el vendedor. |
| **Datos necesarios** | Catálogo y precios, plantilla de propuesta, matriz de objeciones aprobada, notas de reuniones registradas por el vendedor, datos de contacto comerciales mínimos. |
| **Entradas** | Notas del vendedor y borrador de propuesta. |
| **Procesamiento** | 1) El asistente estructura las notas en campos del CRM; 2) verifica la propuesta contra catálogo, precios y campos obligatorios; 3) sugiere respuestas a objeciones basadas en la matriz aprobada; 4) redacta borradores de correo que el vendedor revisa y envía. |
| **Resultados esperados** | Registro del CRM sugerido; lista de campos faltantes o inconsistentes; borradores de comunicación; propuesta lista para el flujo de IA-1. |
| **Justificación de la tecnología** | La redacción y la estructuración de notas libres son tareas propias de la IA generativa; las validaciones de campos obligatorios son reglas simples. |
| **Alternativas sin IA** | Plantillas fijas de correo y formulario obligatorio en el CRM. |
| **Requisitos técnicos** | Modelo de lenguaje con contrato empresarial y sin uso de datos para entrenamiento; integración o exportación con el CRM; biblioteca de prompts aprobados. |
| **Riesgos** | Comunicaciones con datos incorrectos o promesas no autorizadas (precios, plazos); exposición de datos de prospectos; tono inadecuado; dependencia excesiva. |
| **Supervisión humana** | Obligatoria. Ningún mensaje se envía automáticamente al cliente; el vendedor revisa y envía. Descuentos y plazos fuera de política requieren aprobación de la coordinación. |
| **Indicadores de éxito** | % de propuestas completas al primer envío; horas manuales por vendedor; tiempo de actualización del CRM; adopción semanal; satisfacción de usuarios. |
| **Responsables** | Patrocinador: Dirección Comercial. Dueño: Coordinación Comercial. Implementación: TI + operaciones comerciales. |
| **Criterios de aceptación** | ≥ 90 % de propuestas completas al primer envío en el piloto; 0 envíos sin revisión humana; satisfacción de usuarios ≥ 4/5. |
| **Dependencias** | Catálogo y precios en fuente única (compartida con IA-1); matriz de objeciones aprobada; política de IA vigente. |
| **Limitaciones** | El impacto en conversión de ventas no puede estimarse con el kit; el beneficio modelado es de capacidad, no de caja. |
