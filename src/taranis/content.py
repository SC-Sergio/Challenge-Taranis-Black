"""Fuente única de contenido cualitativo (AI Canvas, SIPOC, Ishikawa, procesos, métricas, cambio y gobernanza).

Todo el texto que aparece en la documentación, las figuras, el dashboard y el informe se toma de aquí
para evitar divergencias entre entregables.
"""
from __future__ import annotations

# ============================================================== RUTA 0 · ETAPA 1 — AI CANVAS
CANVASES = [
    {
        "codigo": "IA-1",
        "nombre": "Procesamiento inteligente de pedidos y precalificación crediticia",
        "tipo_ia": "Generativa (extracción y resumen) + IA tradicional de visión (OCR) + reglas deterministas",
        "problema": "El ciclo entre la firma de la propuesta y el despacho supera 5 días hábiles (meta: 24 horas hábiles). "
                    "Cada pedido exige 40 minutos de revisión manual, la homologación de crédito tarda 48 h (meta: 4 h) "
                    "y la transcripción manual genera divergencias de facturación (6,8 % de las NF-e) y fletes de emergencia (2,8 % de la facturación).",
        "justificacion": "Es el cuello de botella con mayor impacto económico estimado en el kit (USD 1,25 M/año en pedidos cancelados, "
                         "USD 960 mil en fletes duplicados y USD 390 mil en errores de facturación) y afecta al canal B2B (~70 % de los ingresos).",
        "usuarios": "Asistentes financieros y analistas de crédito (usuarios directos); gerente financiero (aprobador); vendedores B2B; CD de Joinville; clientes corporativos.",
        "propuesta_valor": "Convertir la propuesta en PDF en un registro estructurado y validado, con un expediente de crédito preparado y una ruta de aprobación según monto y riesgo, "
                           "para que las personas dediquen su tiempo a las excepciones y no a copiar datos.",
        "datos": "Propuestas firmadas (PDF), catálogo y tabla de precios vigente, registro del cliente (CNPJ, inscripción estatal, dirección), historial de compras del ERP, "
                 "puntaje de buró consultado por personal autorizado, planilla de límites de crédito, tabla de fletes CIF/FOB.",
        "entradas": "PDF de la propuesta + formulario estándar de pedido + datos maestros exportados del ERP.",
        "procesamiento": "1) OCR del PDF digitalizado; 2) un modelo de lenguaje extrae campos a un esquema fijo (cliente, ítems, códigos, cantidades, condición de pago y de flete); "
                         "3) un motor de reglas valida contra catálogo, precios, datos del cliente y límite; 4) la matriz de alzada decide quién aprueba; "
                         "5) el modelo redacta un resumen del expediente para el aprobador; 6) se genera un archivo estructurado para importación controlada al ERP.",
        "resultados": "Pedido validado o lista de excepciones con su causa; expediente de crédito resumido; ruta de aprobación; archivo de importación; registro de auditoría.",
        "justificacion_tecnologia": "El OCR y la extracción con un modelo de lenguaje resuelven la variabilidad de formatos de PDF que una regla fija no cubre. "
                                    "La validación y la decisión de quién aprueba son deterministas (reglas), porque deben ser explicables y auditables. "
                                    "No se usa un modelo predictivo de riesgo crediticio en la fase 1: el kit no contiene historial de pagos por cliente para entrenarlo.",
        "alternativas_sin_ia": "Formulario web obligatorio con campos validados en origen y procedimiento estándar (se adopta como fase 0); RPA sin IA para copiar datos (frágil ante PDF variables).",
        "requisitos": "Plataforma de procesamiento documental u OCR + modelo de lenguaje con contrato empresarial; motor de reglas; capa intermedia de validación; "
                      "importación controlada de archivos al ERP heredado o RPA supervisada (no existe API); registro de auditoría.",
        "riesgos": "Errores de extracción; alucinaciones en el resumen; tratamiento de datos personales de representantes de clientes; dependencia de la calidad de los datos maestros; "
                   "resistencia del equipo; fallos de la importación al ERP.",
        "supervision": "Obligatoria. Ningún pedido se factura ni se aprueba crédito sin una persona responsable: el sistema propone y la persona decide. "
                       "Las excepciones y los montos sobre el umbral pasan siempre por el gerente financiero. Revisión por muestreo de pedidos validados automáticamente.",
        "kpis": "Ciclo firma→despacho; tiempo de homologación de crédito; % de pedidos con excepción; divergencias de facturación; fletes de emergencia; precisión de extracción por campo.",
        "responsables": "Patrocinador: Dirección de Finanzas. Dueño del proceso: Gerencia Financiera. Implementación: TI + analista de procesos. Usuarios clave: asistentes financieros.",
        "aceptacion": "Precisión de extracción ≥ 98 % en campos críticos en el piloto; 0 facturas emitidas sin aprobación humana registrada; ciclo mediano ≤ 24 h hábiles en pedidos sin excepción.",
        "dependencias": "Catálogo y precios actualizados en una sola fuente; matriz de alzada aprobada por la Dirección; formulario estándar de pedido; datos maestros de clientes depurados.",
        "limitaciones": "Los beneficios son estimaciones del kit; el ERP heredado no tiene API; el puntaje de buró debe obtenerse mediante canales contractuales autorizados.",
    },
    {
        "codigo": "IA-2",
        "nombre": "Detección de anomalías financieras y conciliación asistida",
        "tipo_ia": "Predictiva (detección de anomalías no supervisada) + reglas de conciliación + generativa para explicaciones",
        "problema": "El cierre contable toma 7 días hábiles (meta: 2) porque la conciliación se hace copiando datos entre tres hojas de cálculo y un ERP heredado. "
                    "Las desviaciones (fletes, reentregas, provisiones) se descubren al final del mes o del trimestre.",
        "justificacion": "El EBITDA real quedó 41 % bajo el presupuesto y cinco líneas operativas empeoraron en cada trimestre; detectarlas antes permite actuar dentro del período.",
        "usuarios": "Controller y analistas de controladoría (directos); coordinadores financieros; Dirección de Finanzas; auditoría.",
        "propuesta_valor": "Conciliar automáticamente lo que coincide, priorizar lo que no coincide y alertar a tiempo sobre desviaciones materiales con una explicación verificable.",
        "datos": "Extractos del ERP (facturas, notas fiscales, cobros), planillas de crédito, precios y fletes, presupuesto mensual por cuenta, facturas de transportistas.",
        "entradas": "Archivos exportados periódicamente (diarios) con esquema estándar.",
        "procesamiento": "1) Normalización y emparejamiento por reglas (clave de pedido, NF-e, monto, fecha); 2) un modelo no supervisado puntúa registros atípicos "
                         "(cuando exista historial transaccional suficiente); 3) reglas de materialidad clasifican la severidad; 4) un modelo de lenguaje redacta la explicación preliminar citando los registros.",
        "resultados": "Partidas conciliadas; cola priorizada de diferencias; alertas por severidad; borrador de explicación para la revisión humana; tablero de cierre.",
        "justificacion_tecnologia": "La conciliación de coincidencias exactas es un problema de reglas, no de IA. La detección de atípicos en miles de transacciones sí se beneficia de un modelo estadístico o de ML. "
                                    "Con solo 4 trimestres agregados en el kit no es posible entrenarlo: la fase inicial usa umbrales de materialidad y la fase 2 incorpora el modelo con datos transaccionales.",
        "alternativas_sin_ia": "Conciliación con reglas en una base de datos o herramienta de BI y umbrales fijos (se adopta como fase 1).",
        "requisitos": "Repositorio de datos financieros con exportaciones diarias; herramienta de conciliación; entorno de análisis; modelo de lenguaje con contrato empresarial para explicaciones.",
        "riesgos": "Falsos positivos que generen fatiga de alertas; falsos negativos; explicaciones incorrectas; acceso indebido a información financiera confidencial.",
        "supervision": "Obligatoria. Toda alerta la revisa un analista; ningún asiento contable se registra ni corrige automáticamente; el controller aprueba los ajustes.",
        "kpis": "Días de cierre; % de partidas conciliadas automáticamente; tiempo de resolución de diferencias; precisión de alertas (verdaderos positivos / alertas); horas extras del cierre.",
        "responsables": "Patrocinador: Dirección de Finanzas. Dueño: Controller. Implementación: TI/datos. Usuarios clave: analistas de controladoría.",
        "aceptacion": "Cierre ≤ 4 días hábiles a los 6 meses; ≥ 70 % de conciliación automática de partidas sin diferencia; precisión de alertas ≥ 60 % en el piloto.",
        "dependencias": "Datos estructurados generados por IA-1; definición única de cuentas y centros de costo; exportaciones estables desde el ERP.",
        "limitaciones": "Sin datos transaccionales en el kit; el modelo de anomalías se valida solo en la fase 2.",
    },
    {
        "codigo": "IA-3",
        "nombre": "Copiloto comercial B2B con validación de propuestas en origen",
        "tipo_ia": "Generativa (asistente de redacción y registro) + validaciones deterministas del formulario",
        "problema": "Más del 40 % del tiempo comercial se dedica a tareas manuales; el CRM se actualiza a mano y las propuestas llegan a Finanzas con campos incompletos, lo que alimenta el retrabajo del proceso de pedidos.",
        "justificacion": "Las propuestas incompletas son una causa raíz del Ishikawa (categoría Material). Corregir en origen reduce excepciones aguas abajo y libera capacidad comercial.",
        "usuarios": "SDR, consultores y ejecutivos de cuentas (directos); coordinación comercial; Finanzas como receptor de propuestas.",
        "propuesta_valor": "Propuestas completas y coherentes con el catálogo desde el primer envío, registro del CRM asistido y borradores de comunicación revisados por el vendedor.",
        "datos": "Catálogo y precios, plantilla de propuesta, matriz de objeciones aprobada, notas de reuniones registradas por el vendedor, datos de contacto comerciales mínimos.",
        "entradas": "Notas del vendedor y borrador de propuesta.",
        "procesamiento": "1) El asistente estructura las notas en campos del CRM; 2) verifica la propuesta contra catálogo, precios y campos obligatorios; 3) sugiere respuestas a objeciones basadas en la matriz aprobada; "
                         "4) redacta borradores de correo que el vendedor revisa y envía.",
        "resultados": "Registro del CRM sugerido; lista de campos faltantes o inconsistentes; borradores de comunicación; propuesta lista para el flujo de IA-1.",
        "justificacion_tecnologia": "La redacción y la estructuración de notas libres son tareas propias de la IA generativa; las validaciones de campos obligatorios son reglas simples.",
        "alternativas_sin_ia": "Plantillas fijas de correo y formulario obligatorio en el CRM.",
        "requisitos": "Modelo de lenguaje con contrato empresarial y sin uso de datos para entrenamiento; integración o exportación con el CRM; biblioteca de prompts aprobados.",
        "riesgos": "Comunicaciones con datos incorrectos o promesas no autorizadas (precios, plazos); exposición de datos de prospectos; tono inadecuado; dependencia excesiva.",
        "supervision": "Obligatoria. Ningún mensaje se envía automáticamente al cliente; el vendedor revisa y envía. Descuentos y plazos fuera de política requieren aprobación de la coordinación.",
        "kpis": "% de propuestas completas al primer envío; horas manuales por vendedor; tiempo de actualización del CRM; adopción semanal; satisfacción de usuarios.",
        "responsables": "Patrocinador: Dirección Comercial. Dueño: Coordinación Comercial. Implementación: TI + operaciones comerciales.",
        "aceptacion": "≥ 90 % de propuestas completas al primer envío en el piloto; 0 envíos sin revisión humana; satisfacción de usuarios ≥ 4/5.",
        "dependencias": "Catálogo y precios en fuente única (compartida con IA-1); matriz de objeciones aprobada; política de IA vigente.",
        "limitaciones": "El impacto en conversión de ventas no puede estimarse con el kit; el beneficio modelado es de capacidad, no de caja.",
    },
]

# ============================================================== RUTA 4 · SIPOC
SIPOC_SCOPE = "Desde la recepción de la propuesta comercial firmada hasta la expedición del pedido desde el CD de Joinville (SC)."
SIPOC = [
    # S, I, P, O, C  (filas del documento oficial, conservadas y normalizadas)
    ("Consultores de ventas B2B y SDR", "Propuesta comercial firmada (PDF)", "1. Recepción y selección de propuestas en el correo de Finanzas", "Orden de venta registrada en el sistema", "Asistentes financieros (análisis de crédito)"),
    ("Clientes corporativos (compradores B2B)", "Datos de registro (CNPJ, inscripción estatal, dirección de entrega)", "2. Consulta al buró de crédito y al historial de compras", "Expediente y dictamen de crédito del cliente", "Gerente financiero (aprobador)"),
    ("Buró de crédito (Serasa Experian)", "Puntaje financiero, protestos y deudas activas", "3. Solicitud y aprobación del crédito asignado", "Autorización formal de facturación a plazo", "Facturación / Contabilidad"),
    ("Gerente financiero (aprobador)", "Autorización del límite de crédito por correo electrónico", "4. Emisión de NF-e y generación de boletos 30/60/90", "DANFE, XML de la NF-e y boletos bancarios", "Cliente comprador (recibe boletos y NF-e)"),
    ("CD de Santa Catarina y transportistas", "Tabla de fletes homologados y rutas logísticas", "5. Transmisión de la orden de expedición y programación", "Lista de picking y minuta de embarque", "Equipo del CD de Joinville y transportista"),
]

# ============================================================== RUTA 4 · AS-IS
AS_IS = [
    dict(paso="1. Envío de la propuesta firmada", responsable="Vendedor B2B", entrada="PDF firmado o digitalizado", salida="Correo a financiero@ con PDF adjunto",
         sistema="Correo electrónico", tiempo="No disponible en el kit", espera="Cola sin prioridad (> 40 correos en días pico)",
         retrabajo="Sin validación previa de stock, límite ni CNPJ", riesgo="Propuesta incompleta", control="Ninguno"),
    dict(paso="2. Revisión manual y consulta de crédito", responsable="Asistente financiero", entrada="PDF + ERP + portal Serasa + planilla de límites", salida="Datos compilados en planilla",
         sistema="ERP heredado, portal Serasa, Excel local", tiempo="≈ 40 min por pedido (oficial)", espera="Devuelve al vendedor ante inconsistencias",
         retrabajo="Aclaraciones por correo (razón social, datos)", riesgo="Error de transcripción", control="Revisión visual"),
    dict(paso="3. Solicitud de aprobación por correo", responsable="Asistente financiero", entrada="Resumen del pedido (monto, condición, puntaje)", salida="Correo al gerente financiero",
         sistema="Correo electrónico", tiempo="No disponible en el kit", espera="—", retrabajo="—",
         riesgo="Pedidos pequeños de clientes antiguos también requieren gerencia", control="Sin matriz de alzada"),
    dict(paso="4. Espera de la decisión gerencial", responsable="Gerente financiero", entrada="Correo de solicitud", salida="Respuesta 'De acuerdo'",
         sistema="Correo electrónico", tiempo="24 a 48 horas hábiles (oficial)", espera="Viajes y reuniones del aprobador",
         retrabajo="Seguimiento por WhatsApp del vendedor", riesgo="Cancelación del pedido por lentitud", control="Aprobación individual sin SLA"),
    dict(paso="5. Facturación manual y envío al CD", responsable="Asistente financiero / CD Joinville", entrada="Aprobación + datos de la propuesta", salida="Espejo de NF-e, correo a expedicao.cd@",
         sistema="ERP heredado, correo", tiempo="No disponible en el kit", espera="Camión retenido ante divergencia CIF/FOB (diarias de almacenamiento)",
         retrabajo="Errores de códigos de producto e inscripción estatal", riesgo="Reentregas, fletes duplicados, boletos divergentes", control="Ninguno sistemático"),
]

# ============================================================== RUTA 4 · TO-BE (propuesta futura, no implementada)
TO_BE = [
    ("1", "Ingreso estructurado", "El vendedor carga el pedido en un formulario estándar con la propuesta adjunta; el formulario exige campos obligatorios y valida catálogo y precios en origen (IA-3 + reglas).", "Automatización + regla"),
    ("2", "Extracción y validación documental", "OCR + modelo de lenguaje extraen los campos del PDF; un motor de reglas los compara con el formulario, el registro del cliente, el catálogo y la condición de flete.", "IA + regla"),
    ("3", "Gestión de excepciones", "Las diferencias se envían a una cola con su causa y un responsable; el pedido no avanza hasta resolverlas.", "Persona"),
    ("4", "Expediente de crédito", "Se compila el historial interno y el puntaje de buró (consultado por personal autorizado o por integración contractual) y la IA redacta un resumen verificable.", "IA + persona"),
    ("5", "Matriz de alzada por riesgo", "Reglas aprobadas por la Dirección definen quién aprueba según monto, antigüedad del cliente, puntaje y deuda vencida; pedidos de bajo riesgo los aprueba el analista, el resto el gerente.", "Regla + persona"),
    ("6", "Aprobación humana con SLA", "El aprobador decide en una bandeja única; alertas si se superan 4 horas hábiles; aprobador suplente definido.", "Persona"),
    ("7", "Registro estructurado y emisión", "Se genera un archivo validado para importación controlada al ERP heredado (o RPA supervisada); la persona confirma la emisión de la NF-e y los boletos.", "Automatización + persona"),
    ("8", "Orden de expedición validada", "La orden al CD se genera desde el mismo registro (sin retranscripción), incluyendo CIF/FOB y dirección verificada.", "Automatización"),
    ("9", "Conciliación y trazabilidad", "Pedido, NF-e, boleto y despacho se concilian automáticamente; las diferencias alimentan IA-2.", "Regla + IA"),
    ("10", "Monitoreo y auditoría", "Tablero de SLA por etapa, registro de decisiones y auditoría mensual por muestreo de pedidos aprobados automáticamente.", "Persona + tablero"),
]

# ============================================================== RUTA 4 · ISHIKAWA
ISHIKAWA_PROBLEM = ("Ciclo pedido–despacho > 5 días hábiles (meta 24 h) y cierre contable de 7 días (meta 2) "
                    "con errores de facturación, fletes de emergencia y cancelaciones")
ISHIKAWA = {
    "Método": ["Sin procedimientos operativos estándar (POP)", "Flujo informal por correo electrónico",
               "Sin matriz de alzada: todo pedido requiere gerencia", "Reglas CIF/FOB no verificadas antes del cierre"],
    "Máquina": ["ERP heredado sin integración por API", "Sin OCR ni IA para leer propuestas en PDF",
                "3 hojas de cálculo locales no sincronizadas"],
    "Mano de obra": ["Equipo financiero sobrecargado con digitación", "Desmotivación y desgaste en cierres",
                     "Liderazgo centraliza aprobaciones y retiene el flujo"],
    "Material": ["Propuestas con campos incompletos", "Códigos de producto divergentes propuesta vs ERP",
                 "Dirección del cliente no actualizada en la venta"],
    "Medición": ["Sin indicadores de SLA por etapa", "Directora descubre retrasos a fin de mes",
                 "Sin visibilidad de pedidos retenidos por área"],
    "Medio ambiente": ["Distancia y fricción São Paulo ↔ Joinville", "Cultura reactiva de 'apagar incendios'"],
}

ROOT_CAUSES = [
    dict(n=1, causa="Aprobación de crédito centralizada y sin reglas (sin matriz de alzada ni SLA)",
         categorias="Método + Mano de obra + Medición",
         evidencia="Pasos 3–4 del AS-IS: todo pedido, incluso de USD 8.000 de clientes antiguos, depende del gerente; espera de 24–48 h. Homologación 48 h vs meta 4 h.",
         impacto_op="Explica la mayor espera conocida del ciclo (24–48 h de las > 5 días hábiles).",
         impacto_fin="USD 1,25 M/año estimados en pedidos cancelados por lentitud; cancelaciones contables reales 2,2× el presupuesto.",
         factibilidad="Alta: requiere decisión directiva y reglas; no depende de integrar el ERP.",
         tipo="Causa raíz"),
    dict(n=2, causa="Captura y transcripción manual de datos de la propuesta (sin OCR, sin formulario estándar, ERP sin API)",
         categorias="Máquina + Material + Método",
         evidencia="Paso 2 (40 min/pedido) y paso 5 (errores de códigos e inscripción estatal); divergencias en 6,8 % de las NF-e; fletes de emergencia 2,8 %.",
         impacto_op="Genera retrabajo en tres puntos del flujo y devoluciones al vendedor.",
         impacto_fin="USD 960 mil/año en fletes duplicados y USD 390 mil/año en errores de facturación (estimados); reentregas 3,5× el presupuesto.",
         factibilidad="Media: OCR/IA y capa de validación; la integración con el ERP debe ser por archivos o RPA supervisada.",
         tipo="Causa raíz"),
    dict(n=3, causa="Datos maestros fragmentados (3 hojas de cálculo no sincronizadas y catálogo/precios desactualizados en el ERP)",
         categorias="Máquina + Material",
         evidencia="Divergencia entre la tabla de precios comercial y el registro del ERP (hoja 3); conciliación manual de 3 planillas + ERP (cierre de 7 días).",
         impacto_op="Impide validar automáticamente y alarga el cierre contable.",
         impacto_fin="USD 180 mil/año en horas extras y auditorías; contribuye a errores de facturación.",
         factibilidad="Media: requiere gobierno de datos y una fuente única, prerequisito de IA-1 e IA-2.",
         tipo="Causa raíz"),
]

SYMPTOMS_VS_CAUSES = [
    ("Ciclo > 5 días hábiles", "Síntoma (manifestación operativa)"),
    ("Cierre contable de 7 días", "Síntoma (manifestación contable)"),
    ("Cancelaciones, reentregas, fletes de emergencia", "Consecuencias financieras"),
    ("Desmotivación del equipo financiero", "Consecuencia y a la vez factor agravante"),
    ("La lentitud provoca la caída de ingresos B2B en T3–T4", "Hipótesis no demostrada (evidencia descriptiva)"),
]

PRIORITY_INTERVENTION = {
    "titulo": "Primero: matriz de alzada con aprobación por riesgo + ingreso estructurado y validado del pedido",
    "por_que": "Actúa sobre la causa raíz 1 (la espera más larga y la de mayor impacto estimado) con bajo costo y sin depender del ERP, "
               "y prepara los datos para la causa raíz 2. Es la condición para que la IA aporte valor: automatizar un flujo sin reglas solo aceleraría el desorden.",
    "fases": [
        "Semanas 1–4 (sin IA): POP del flujo; formulario estándar obligatorio; matriz de alzada aprobada por la Dirección; aprobador suplente; SLA de 4 h hábiles; tablero de pedidos retenidos.",
        "Semanas 5–12 (IA-1 piloto): OCR + extracción con modelo de lenguaje + reglas de validación en una línea de producto; expediente de crédito resumido; revisión humana del 100 %.",
        "Meses 4–6: importación controlada al ERP mediante archivo estructurado o RPA supervisada; revisión por muestreo; ampliación a todas las líneas si se cumplen los criterios.",
    ],
    "no_hacer": "No se propone conectar la IA directamente al ERP ni aprobar créditos sin una persona: el ERP no tiene API y las decisiones de crédito son de alto impacto.",
}

# ============================================================== RUTA 0 · ETAPA 2 — MÉTRICAS
METRICS = [
    # iniciativa, métrica, línea base, objetivo, fórmula, frecuencia, fuente, responsable
    ("IA-1", "Ciclo firma → despacho", "> 5 días hábiles", "≤ 24 h hábiles (mediana)", "Fecha/hora despacho − fecha/hora firma", "Semanal", "Registro del flujo", "Gerencia Financiera"),
    ("IA-1", "Homologación de crédito", "48 h", "≤ 4 h hábiles", "Aprobación − ingreso del pedido", "Semanal", "Bandeja de aprobación", "Gerencia Financiera"),
    ("IA-1", "Divergencias de facturación", "6,8 % de NF-e", "< 0,5 %", "NF-e con corrección / NF-e emitidas", "Mensual", "ERP", "Facturación"),
    ("IA-1", "Precisión de extracción", "No existe", "≥ 98 % campos críticos", "Campos correctos / campos revisados", "Semanal (piloto)", "Muestreo humano", "Analista de procesos"),
    ("IA-1", "Adopción", "0 %", "≥ 75 % de pedidos por el nuevo flujo (mes 6)", "Pedidos por flujo nuevo / total", "Mensual", "Registro del flujo", "Dueño del proceso"),
    ("IA-2", "Días de cierre contable", "7 días", "≤ 4 (mes 6); 2 (meta directiva)", "Días hábiles hasta cierre aprobado", "Mensual", "Calendario de cierre", "Controller"),
    ("IA-2", "Conciliación automática", "0 %", "≥ 70 % de partidas", "Partidas conciliadas sin intervención / total", "Mensual", "Herramienta de conciliación", "Controller"),
    ("IA-2", "Precisión de alertas", "No existe", "≥ 60 % (piloto)", "Alertas confirmadas / alertas emitidas", "Mensual", "Registro de alertas", "Controller"),
    ("IA-2", "Horas extras de cierre", "USD 180 mil/año", "−40 % (escenario base)", "Costo de horas extras del período", "Mensual", "Nómina", "RR. HH. / Finanzas"),
    ("IA-3", "Propuestas completas al primer envío", "No medido", "≥ 90 %", "Propuestas sin devolución / total", "Semanal", "Formulario / CRM", "Coordinación Comercial"),
    ("IA-3", "Horas manuales por vendedor", "> 40 % del tiempo", "−25 % (escenario base)", "Encuesta de tiempo + registros del CRM", "Trimestral", "Encuesta + CRM", "Coordinación Comercial"),
    ("IA-3", "Satisfacción de usuarios", "No medido", "≥ 4/5", "Promedio encuesta", "Trimestral", "Encuesta", "Operaciones comerciales"),
    ("Todas", "Incidentes de IA", "No medido", "0 incidentes graves", "Incidentes registrados por severidad", "Mensual", "Registro de incidentes", "Comité de IA"),
]

# ============================================================== RUTA 0 · ETAPA 2 — GESTIÓN DEL CAMBIO (ADKAR)
CHANGE_METHOD = ("Modelo ADKAR de Prosci (Awareness, Desire, Knowledge, Ability, Reinforcement), descrito por Jeffrey Hiatt en "
                 "'ADKAR: A Model for Change in Business, Government and our Community' (Prosci, 2006).")
CHANGE_PLAN = [
    ("Días 1–30", "Conciencia y deseo", [
        "Patrocinio visible de la directora ejecutiva y de la Dirección de Finanzas: comunicado sobre por qué cambia el proceso (cifras del cierre, cancelaciones y fletes).",
        "Mensaje explícito: la IA elimina digitación, no puestos; las horas liberadas se reasignan a análisis y cobranza.",
        "Mapeo de usuarios clave y nombramiento de 'campeones' en Finanzas, Comercial y CD Joinville.",
        "Aprobación de la matriz de alzada, el POP y la política de IA; línea base de métricas.",
    ]),
    ("Días 31–60", "Conocimiento y habilidad", [
        "Capacitación por rol (4 h asistentes y analistas; 2 h vendedores; 1 h aprobadores) con casos reales anonimizados.",
        "Piloto controlado de IA-1 en una línea de producto con revisión humana del 100 %; piloto de IA-3 con 6–8 vendedores voluntarios.",
        "Reunión semanal de 30 minutos São Paulo–Joinville para resolver excepciones.",
        "Canal de retroalimentación y registro de errores de la IA.",
    ]),
    ("Días 61–90", "Refuerzo", [
        "Revisión de resultados contra criterios de aceptación; publicación de logros y aprendizajes.",
        "Ajuste de reglas y prompts; decisión formal: ampliar, corregir o detener cada piloto.",
        "Incorporación de las métricas al tablero de dirección y a los objetivos de los equipos.",
        "Reconocimiento a los campeones y plan de la siguiente ola (IA-2).",
    ]),
]
CHANGE_RESISTANCE = [
    ("Miedo a perder el empleo", "Compromiso explícito de reasignación; participación de los asistentes en el diseño de reglas."),
    ("Desconfianza en la IA", "Revisión humana del 100 % en el piloto y publicación de la precisión medida."),
    ("Pérdida de control del gerente", "La matriz de alzada la define el propio gerente; reportes de aprobaciones delegadas."),
    ("Sobrecarga durante la transición", "Piloto acotado, apoyo de campeones y calendario fuera del cierre mensual."),
]
GO_NO_GO = [
    ("Ampliar", "Se cumplen los criterios de aceptación, adopción ≥ 60 % y sin incidentes graves."),
    ("Corregir", "Precisión o adopción por debajo de la meta pero con tendencia positiva; ajustar y repetir 30 días."),
    ("Detener", "Incidente grave de datos o de decisión, o precisión < 90 % en campos críticos tras dos ciclos de ajuste."),
]

# ============================================================== RUTA 0 · ETAPA 3 — GOBERNANZA
COMMITTEE = [
    ("Presidencia", "Directora ejecutiva (o su delegado de la Dirección)", "Patrocinio, decisiones finales y asignación de recursos."),
    ("Finanzas", "Director/a de Finanzas", "Dueño de IA-1 e IA-2; criterios financieros y de crédito."),
    ("TI", "Responsable de TI", "Arquitectura, proveedores, integraciones y continuidad."),
    ("Seguridad de la información", "Responsable de seguridad", "Controles de acceso, registro, incidentes."),
    ("Protección de datos", "Encarregado/DPO (LGPD art. 41)", "Bases legales, derechos de titulares, evaluaciones de impacto."),
    ("Legal y cumplimiento", "Asesoría legal", "Contratos, normativa aplicable y cambios regulatorios."),
    ("Personas (RR. HH.)", "Gerencia de Gente y Cultura", "Capacitación, impacto laboral y usos prohibidos en decisiones laborales."),
    ("Operaciones y Comercial", "Representantes rotativos", "Voz de los usuarios y priorización de casos."),
]

RISKS = [
    # riesgo, probabilidad(1-5), impacto(1-5), medidas preventivas, control, responsable, prob_res, imp_res, seguimiento
    ("Ingreso de datos personales o confidenciales en herramientas de IA no autorizadas", 4, 4,
     "Lista de herramientas autorizadas; cuentas empresariales; capacitación; clasificación de la información.",
     "Bloqueo de herramientas no autorizadas y revisión de registros de uso.", "Seguridad de la información", 2, 4, "Revisión mensual de registros"),
    ("Error de extracción que genera una factura o un despacho incorrecto", 3, 4,
     "Validación por reglas, umbral de confianza y revisión humana antes de emitir.",
     "Muestreo semanal de pedidos y métrica de precisión por campo.", "Gerencia Financiera", 2, 3, "Tablero semanal"),
    ("Alucinación en resúmenes o explicaciones que induzca una mala decisión", 3, 4,
     "Resúmenes con cita del registro de origen; prohibido usar la IA como fuente única.",
     "Verificación humana obligatoria; registro de errores.", "Dueño de cada proceso", 2, 3, "Registro de incidentes"),
    ("Sesgo o discriminación en criterios de crédito", 2, 5,
     "Reglas de crédito basadas en variables financieras objetivas; prohibido usar datos sensibles o proxies; revisión del comité.",
     "Auditoría semestral de aprobaciones/rechazos por segmento; derecho de revisión (LGPD art. 20).", "Comité de IA + DPO", 1, 4, "Auditoría semestral"),
    ("Incumplimiento de LGPD / Ley 19.628 (base legal, finalidad, transparencia)", 3, 5,
     "Inventario de tratamientos; base legal documentada; minimización; evaluación de impacto para usos de riesgo.",
     "Revisión del DPO antes de cada piloto.", "DPO / Legal", 1, 4, "Revisión trimestral"),
    ("Transferencia internacional de datos a proveedores de IA sin salvaguardas", 3, 4,
     "Contratos con cláusulas de protección de datos, sin uso de datos para entrenamiento y con región y retención definidas.",
     "Evaluación de proveedores antes de la contratación.", "Legal + TI", 1, 4, "Revisión anual de proveedores"),
    ("Fatiga de alertas por falsos positivos (IA-2)", 3, 3,
     "Umbrales de materialidad calibrados; priorización por severidad.", "Métrica de precisión de alertas.", "Controller", 2, 2, "Mensual"),
    ("Comunicación externa con promesas no autorizadas (IA-3)", 3, 3,
     "Sin envío automático; plantillas aprobadas; reglas de descuentos y plazos.", "Revisión por muestreo de correos.", "Coordinación Comercial", 1, 3, "Mensual"),
    ("Dependencia de un proveedor o caída del servicio", 2, 3,
     "Procedimiento manual de contingencia documentado; exportación de datos.", "Prueba semestral de contingencia.", "TI", 2, 2, "Semestral"),
]

ALLOWED_EXAMPLES = [
    "Redactar con Claude o ChatGPT (cuentas empresariales autorizadas) el borrador de un procedimiento interno sin datos personales.",
    "Pedir a Claude que explique una variación presupuestaria a partir de datos agregados y anonimizados del cierre.",
    "Usar Gemini en la cuenta corporativa para resumir una reunión interna sin datos de clientes, con revisión del autor.",
    "Generar borradores de correo comercial que el vendedor revisa, corrige y envía personalmente.",
]
PROHIBITED_EXAMPLES = [
    "Pegar en una cuenta personal de ChatGPT, Claude o Gemini la planilla de límites de crédito, datos de CNPJ con representantes o la base de colaboradores.",
    "Aprobar o rechazar un crédito, emitir una factura o autorizar un pago basándose solo en la respuesta de una IA.",
    "Usar IA para decidir contrataciones, despidos, evaluaciones de desempeño o salarios.",
    "Enviar comunicaciones a clientes generadas por IA sin revisión humana.",
    "Cargar contratos o datos de clientes en extensiones o herramientas no aprobadas por TI.",
]
