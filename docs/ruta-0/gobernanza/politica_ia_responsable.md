# Política Corporativa de Inteligencia Artificial Responsable — Taranis Black

> **Propuesta académica de gobernanza** para una empresa ficticia (Challenge ONE AI for Business G11). No constituye asesoría jurídica ni certificación de cumplimiento. Normativa verificada al 27-11-2026 (ver [FUENTES.md](../../../FUENTES.md)).

Versión 1.0 · Dueño: Comité de Gobernanza de IA · Revisión: anual o ante cambios regulatorios relevantes.

## 1. Propósito
Permitir que Taranis Black use inteligencia artificial para ganar eficiencia en Finanzas, Operaciones, Comercial, Marketing y Personas, protegiendo a clientes, colaboradores y a la empresa frente a errores, sesgos, filtraciones e incumplimientos.

## 2. Alcance
Aplica a todo colaborador, contratista y proveedor que use herramientas de IA (generativa, predictiva o de automatización con componentes de aprendizaje automático) con información de Taranis Black, en las sedes de São Paulo, Joinville y en trabajo remoto.

## 3. Marco normativo y alcance territorial
| Norma | Situación al 27-11-2026 | Cuándo aplica a Taranis Black |
|---|---|---|
| **LGPD — Lei 13.709/2018 (Brasil)** | Vigente. ANPD: autarquía de naturaleza especial (Lei 15.352/2026). | Tratamientos realizados en Brasil, dirigidos a personas en Brasil o con datos recolectados en Brasil (art. 3). Es la norma principal del caso. |
| **Res. CD/ANPD 15/2024** | Vigente. | Comunicación de incidentes de seguridad con riesgo o daño relevante: 3 días hábiles. |
| **PL 2338/2023 (marco de IA, Brasil)** | **No es ley**: aprobado por el Senado (2024), en comisión especial de la Cámara. | Se monitorea; no genera obligaciones hoy. |
| **Ley 19.628 (Chile)** | Vigente. | Solo si la empresa tratara datos personales en Chile (p. ej., una futura filial o clientes chilenos). |
| **Ley 21.719 (Chile)** | Publicada en 2024; su vigencia fue postergada al **15-10-2027** por la Ley 21.855 (D.O. 23-11-2026; texto oficial verificado en BCN). | Obligación **futura**: crea la Agencia de Protección de Datos Personales, nuevos derechos y régimen de sanciones. Preparación recomendada si hubiera operaciones en Chile. |
| **NIST AI RMF 1.0 y perfil de IA generativa (NIST AI 600-1)** | Marco voluntario. | Referencia metodológica: funciones Gobernar, Mapear, Medir y Gestionar. |

Ambas jurisdicciones **no** se aplican automáticamente a todas las operaciones: la LGPD rige las operaciones brasileñas del caso; la normativa chilena se incluye por el país del autor y como referencia comparada.

## 4. Principios
1. **Supervisión humana:** la IA propone; las personas deciden en todo lo que afecta dinero, crédito, empleo o clientes.
2. **Legalidad y finalidad:** solo se tratan datos con base legal y para fines determinados (LGPD arts. 6 y 7).
3. **Minimización:** se usa el mínimo de datos necesario; se prefiere información agregada, anonimizada o seudonimizada.
4. **Transparencia:** se informa cuándo un contenido o una recomendación fue asistida por IA.
5. **No discriminación:** se prohíben criterios que discriminen directa o indirectamente (LGPD art. 6, IX).
6. **Seguridad:** controles técnicos y administrativos proporcionales al riesgo (LGPD art. 46).
7. **Trazabilidad y responsabilidad:** decisiones asistidas registradas y con un responsable identificable.
8. **Exactitud:** toda salida de IA se verifica contra la fuente antes de usarse.

## 5. Definiciones
- **IA generativa:** modelos que producen texto, imágenes o código (p. ej., Claude, ChatGPT, Gemini).
- **IA predictiva:** modelos que estiman probabilidades o detectan patrones a partir de datos históricos.
- **Automatización tradicional:** reglas deterministas o RPA sin aprendizaje; **no** se considera IA en esta política, aunque sus riesgos se gestionan igual.
- **Decisión automatizada:** decisión tomada únicamente por un sistema, sin intervención humana significativa.
- **Dato personal / sensible:** según LGPD art. 5 (sensibles: origen racial, salud, religión, opinión política, biometría, etc.).
- **Alucinación:** salida plausible pero falsa o no respaldada por la fuente.

## 6. Herramientas autorizadas
| Nivel | Herramientas | Información permitida |
|---|---|---|
| Aprobadas para uso general | Cuentas **empresariales** de Claude, ChatGPT o Gemini con contrato que excluya el uso de datos para entrenamiento, retención limitada y cifrado | Pública e interna |
| Aprobadas para datos confidenciales | Soluciones evaluadas por TI, Seguridad y DPO (p. ej., la plataforma de IA-1 en entorno controlado) | Confidencial y restringida, minimizada |
| No autorizadas | Cuentas personales, extensiones de navegador no aprobadas, herramientas gratuitas sin contrato | Ninguna información de la empresa |

El Comité mantiene la lista vigente; toda nueva herramienta requiere evaluación de proveedor (sección 13).

## 7. Clasificación de la información
| Clase | Ejemplos | Uso con IA |
|---|---|---|
| Pública | Catálogo publicado, artículos de blog | Libre en herramientas aprobadas |
| Interna | Procedimientos, presentaciones internas | Herramientas aprobadas |
| Confidencial | Estados financieros, precios, márgenes, planillas de crédito | Solo herramientas aprobadas para confidencial; preferir agregados |
| Restringida | Datos personales de clientes, representantes y colaboradores; datos sensibles; credenciales | Solo con base legal, evaluación del DPO, minimización y seudonimización |

## 8. Usos permitidos (ejemplos)
- Redactar con Claude o ChatGPT (cuentas empresariales) el borrador de un procedimiento interno sin datos personales.
- Pedir a Claude que explique una variación presupuestaria a partir de datos agregados y anonimizados del cierre.
- Usar Gemini en la cuenta corporativa para resumir una reunión interna sin datos de clientes, con revisión del autor.
- Generar borradores de correos comerciales que el vendedor revisa, corrige y envía personalmente.
- Extraer campos de propuestas comerciales en la plataforma aprobada de IA-1, con validación humana.

## 9. Usos prohibidos (ejemplos)
- Pegar en una cuenta personal de ChatGPT, Claude o Gemini la planilla de límites de crédito, datos de CNPJ con representantes o la base de colaboradores.
- Aprobar o rechazar un crédito, emitir una factura o autorizar un pago basándose solo en la respuesta de una IA.
- Usar IA para decidir contrataciones, despidos, evaluaciones de desempeño o salarios.
- Enviar comunicaciones a clientes generadas por IA sin revisión humana.
- Cargar contratos o datos de clientes en extensiones o herramientas no aprobadas.
- Usar datos reales de terceros para demostraciones o pruebas.
- Presentar contenido generado por IA como verificado sin haberlo contrastado.

## 10. Tratamiento de datos personales
- Cada caso de uso con datos personales registra: finalidad, base legal (LGPD art. 7), categorías de datos, plazo de retención y responsable.
- Se respetan los derechos de los titulares (LGPD art. 18) y el derecho a solicitar la revisión de decisiones tomadas únicamente con base en tratamiento automatizado (art. 20).
- Los usos de mayor riesgo (crédito, personas) requieren evaluación de impacto previa revisada por el DPO.

## 11. Información confidencial, minimización, anonimización y seudonimización
- Se usan datos agregados siempre que sea posible (p. ej., totales por cuenta en vez de transacciones por cliente).
- Para pruebas y pilotos se reemplazan identificadores (CNPJ, nombres, correos) por códigos.
- Se considera anonimizado solo lo que no permite reidentificar a una persona con medios razonables.

## 12. Transferencias internacionales
Los proveedores de IA suelen procesar datos fuera de Brasil. Toda transferencia debe apoyarse en un mecanismo del art. 33 de la LGPD (p. ej., cláusulas contractuales estándar aprobadas por la ANPD), con región de procesamiento, retención y subencargados documentados.

## 13. Gestión de proveedores
Antes de contratar: evaluación de seguridad, privacidad (no entrenamiento con datos del cliente, retención, ubicación), continuidad, auditoría y salida (exportación y borrado de datos). Revisión anual de proveedores activos.

## 14. Supervisión humana
| Iniciativa | Decisión humana obligatoria |
|---|---|
| IA-1 Pedidos y crédito | Aprobación de crédito según matriz de alzada; resolución de excepciones; confirmación de emisión de NF-e y boletos |
| IA-2 Anomalías y conciliación | Revisión de cada alerta; aprobación de ajustes contables por el controller |
| IA-3 Copiloto comercial | Revisión y envío personal de toda comunicación externa; aprobación de descuentos y plazos fuera de política |

## 15. Prevención de discriminación y sesgos
- Las reglas de crédito usan variables financieras objetivas (historial de pagos, deuda vencida, puntaje de buró obtenido por canal contractual); se prohíben datos sensibles y sus aproximaciones (p. ej., región como sustituto de origen).
- Auditoría semestral de tasas de aprobación y rechazo por segmento; cualquier diferencia no justificada se escala al Comité.

## 16. Prevención de alucinaciones
- Las salidas que contienen cifras, nombres, fechas o normativa se verifican contra la fuente.
- Los resúmenes del expediente de crédito citan el registro de origen.
- Se prohíbe usar la IA como única fuente para decisiones.

## 17. Seguridad
Acceso por rol y con autenticación multifactor; registro de uso; cifrado en tránsito y reposo; prohibición de compartir credenciales; revisión de permisos trimestral.

## 18. Retención de datos
Prompts y salidas con información confidencial o personal se conservan solo el tiempo necesario para auditoría (propuesta: 12 meses) o según obligación legal; luego se eliminan.

## 19. Registro de decisiones
Toda decisión de crédito, facturación o ajuste contable asistida por IA registra: entrada, salida de la IA, decisión humana, responsable, fecha y justificación de cualquier diferencia con la recomendación.

## 20. Gestión de incidentes
1. Detección y reporte inmediato a Seguridad y al DPO.
2. Contención (bloqueo de accesos, suspensión del caso de uso).
3. Evaluación de riesgo para los titulares.
4. Comunicación a la ANPD y a los titulares cuando corresponda, en el plazo regulatorio (3 días hábiles, Res. CD/ANPD 15/2024).
5. Análisis de causa raíz y acciones correctivas.

## 21. Responsabilidades
| Rol | Responsabilidad |
|---|---|
| Comité de Gobernanza de IA | Aprobar casos de uso, herramientas, excepciones y cambios de la política |
| Dueños de proceso | Cumplimiento operativo, métricas y supervisión humana |
| TI y Seguridad | Arquitectura, accesos, registros e incidentes |
| DPO (encarregado, LGPD art. 41) | Bases legales, derechos de titulares, evaluaciones de impacto |
| Colaboradores | Usar solo herramientas autorizadas y verificar las salidas |

## 22. Comité de Gobernanza de IA
Presidencia (directora ejecutiva o delegado), Finanzas, TI, Seguridad de la información, Protección de datos (DPO), Legal y cumplimiento, Personas (RR. HH.) y representantes rotativos de Operaciones y Comercial. Reunión mensual durante pilotos y trimestral en operación; convocatoria extraordinaria en 24 h ante incidentes graves.

## 23. Auditorías
Interna semestral (muestreo de decisiones asistidas, sesgo, accesos, proveedores y cumplimiento de la política); externa anual recomendada; informe al Comité y a la Dirección.

## 24. Capacitación
Obligatoria al ingreso y anual (1 h) para todo el personal; específica por rol para usuarios de IA-1, IA-2 e IA-3 (ver plan de gestión del cambio).

## 25. Actualización periódica
Revisión anual y ante: entrada en vigencia de la Ley 21.719 (15-10-2027), aprobación del PL 2338/2023, nuevas resoluciones de la ANPD, incidentes graves o nuevos casos de uso de alto riesgo.

## 26. Mecanismos de escalamiento
Colaborador → dueño de proceso → DPO o Seguridad (según el caso) → Comité de IA → Dirección. Canal confidencial para reportar usos indebidos sin represalias.

Matriz de riesgos detallada: [matriz_riesgos.md](matriz_riesgos.md).
