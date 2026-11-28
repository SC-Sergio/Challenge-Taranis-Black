# Procesos AS-IS y TO-BE e intervención prioritaria
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-27.


## AS-IS (actual)
![AS-IS](../../../assets/figures/r4_03_proceso_as_is.png)

| Paso | Responsable | Entrada | Salida | Sistema | Tiempo conocido | Espera | Retrabajo | Riesgo | Punto de control |
|---|---|---|---|---|---|---|---|---|---|
| 1. Envío de la propuesta firmada | Vendedor B2B | PDF firmado o digitalizado | Correo a financiero@ con PDF adjunto | Correo electrónico | No disponible en el kit | Cola sin prioridad (> 40 correos en días pico) | Sin validación previa de stock, límite ni CNPJ | Propuesta incompleta | Ninguno |
| 2. Revisión manual y consulta de crédito | Asistente financiero | PDF + ERP + portal Serasa + planilla de límites | Datos compilados en planilla | ERP heredado, portal Serasa, Excel local | ≈ 40 min por pedido (oficial) | Devuelve al vendedor ante inconsistencias | Aclaraciones por correo (razón social, datos) | Error de transcripción | Revisión visual |
| 3. Solicitud de aprobación por correo | Asistente financiero | Resumen del pedido (monto, condición, puntaje) | Correo al gerente financiero | Correo electrónico | No disponible en el kit | — | — | Pedidos pequeños de clientes antiguos también requieren gerencia | Sin matriz de alzada |
| 4. Espera de la decisión gerencial | Gerente financiero | Correo de solicitud | Respuesta 'De acuerdo' | Correo electrónico | 24 a 48 horas hábiles (oficial) | Viajes y reuniones del aprobador | Seguimiento por WhatsApp del vendedor | Cancelación del pedido por lentitud | Aprobación individual sin SLA |
| 5. Facturación manual y envío al CD | Asistente financiero / CD Joinville | Aprobación + datos de la propuesta | Espejo de NF-e, correo a expedicao.cd@ | ERP heredado, correo | No disponible en el kit | Camión retenido ante divergencia CIF/FOB (diarias de almacenamiento) | Errores de códigos de producto e inscripción estatal | Reentregas, fletes duplicados, boletos divergentes | Ninguno sistemático |

Tiempos: solo se informan los presentes en el kit (40 min de revisión; 24–48 h de espera de aprobación; > 5 días hábiles en total). El resto figura como "No disponible en el kit".

## Intervención prioritaria
**Primero: matriz de alzada con aprobación por riesgo + ingreso estructurado y validado del pedido.**

Actúa sobre la causa raíz 1 (la espera más larga y la de mayor impacto estimado) con bajo costo y sin depender del ERP, y prepara los datos para la causa raíz 2. Es la condición para que la IA aporte valor: automatizar un flujo sin reglas solo aceleraría el desorden.

- Semanas 1–4 (sin IA): POP del flujo; formulario estándar obligatorio; matriz de alzada aprobada por la Dirección; aprobador suplente; SLA de 4 h hábiles; tablero de pedidos retenidos.
- Semanas 5–12 (IA-1 piloto): OCR + extracción con modelo de lenguaje + reglas de validación en una línea de producto; expediente de crédito resumido; revisión humana del 100 %.
- Meses 4–6: importación controlada al ERP mediante archivo estructurado o RPA supervisada; revisión por muestreo; ampliación a todas las líneas si se cumplen los criterios.

**Alternativas evaluadas para el ERP sin API:** importación controlada de archivos estructurados (preferida: auditable y de bajo riesgo), RPA supervisada (si el ERP no admite importación), capa intermedia de validación (base de datos de pedidos que actúa como fuente única antes del ERP) y modernización progresiva del ERP (largo plazo). No se propone conectar la IA directamente al ERP ni aprobar créditos sin una persona: el ERP no tiene API y las decisiones de crédito son de alto impacto.

## TO-BE (propuesta futura, no implementada)
![TO-BE](../../../assets/figures/r4_04_proceso_to_be.png)

| # | Etapa | Descripción | Tipo de componente |
|---|---|---|---|
| 1 | Ingreso estructurado | El vendedor carga el pedido en un formulario estándar con la propuesta adjunta; el formulario exige campos obligatorios y valida catálogo y precios en origen (IA-3 + reglas). | Automatización + regla |
| 2 | Extracción y validación documental | OCR + modelo de lenguaje extraen los campos del PDF; un motor de reglas los compara con el formulario, el registro del cliente, el catálogo y la condición de flete. | IA + regla |
| 3 | Gestión de excepciones | Las diferencias se envían a una cola con su causa y un responsable; el pedido no avanza hasta resolverlas. | Persona |
| 4 | Expediente de crédito | Se compila el historial interno y el puntaje de buró (consultado por personal autorizado o por integración contractual) y la IA redacta un resumen verificable. | IA + persona |
| 5 | Matriz de alzada por riesgo | Reglas aprobadas por la Dirección definen quién aprueba según monto, antigüedad del cliente, puntaje y deuda vencida; pedidos de bajo riesgo los aprueba el analista, el resto el gerente. | Regla + persona |
| 6 | Aprobación humana con SLA | El aprobador decide en una bandeja única; alertas si se superan 4 horas hábiles; aprobador suplente definido. | Persona |
| 7 | Registro estructurado y emisión | Se genera un archivo validado para importación controlada al ERP heredado (o RPA supervisada); la persona confirma la emisión de la NF-e y los boletos. | Automatización + persona |
| 8 | Orden de expedición validada | La orden al CD se genera desde el mismo registro (sin retranscripción), incluyendo CIF/FOB y dirección verificada. | Automatización |
| 9 | Conciliación y trazabilidad | Pedido, NF-e, boleto y despacho se concilian automáticamente; las diferencias alimentan IA-2. | Regla + IA |
| 10 | Monitoreo y auditoría | Tablero de SLA por etapa, registro de decisiones y auditoría mensual por muestreo de pedidos aprobados automáticamente. | Persona + tablero |

### Puntos de supervisión humana (Human-in-the-Loop)
- Resolución de excepciones (paso 3), aprobación según matriz de alzada (pasos 5–6) y confirmación de emisión de NF-e y boletos (paso 7).
- Auditoría mensual por muestreo de pedidos aprobados por reglas (paso 10).
- Ninguna operación se ejecuta sobre un ERP real, banco o buró: esta es una propuesta de diseño para una empresa ficticia.
