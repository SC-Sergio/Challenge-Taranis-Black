# Matriz de trazabilidad de requisitos

Estados: PENDIENTE · EN PROGRESO · VALIDADO · BLOQUEADO · NO APLICA. Un requisito se marca VALIDADO solo con evidencia verificada.

| ID | Fuente oficial | Descripción | Carácter | Entregable | Evidencia | Estado | Validación |
|---|---|---|---|---|---|---|---|
| R0-1.1 | Plantilla R4 / Guía 2.1 | Mínimo 3 casos de uso de IA | Obligatorio | AI Canvas | EV-001 | VALIDADO | 3 canvas con 20 campos; revisión de contenido |
| R0-1.2 | Plantilla R4 | Clasificación generativa/predictiva/tradicional justificada | Obligatorio | AI Canvas, informe | EV-001 | VALIDADO | Tabla de clasificación separa IA y reglas |
| R0-1.3 | Plantilla R4 | Supervisión humana (HITL) | Obligatorio | Canvas, TO-BE, política | EV-001, EV-017 | VALIDADO | Puntos de control por iniciativa |
| R0-2.1 | Plantilla R4 / Guía 2.1 | Matriz Esfuerzo × Impacto con orden de implementación | Obligatorio | Matriz, priorización | EV-002 | VALIDADO | Pruebas de pesos y orden |
| R0-2.2 | Plantilla R4 | Métricas: ROI, horas ahorradas, metas de adopción | Obligatorio | ROI, plan de métricas, Excel | EV-003, EV-004 | VALIDADO | Excel recalculado por motor independiente |
| R0-2.3 | Plantilla R4 | Plan de gestión del cambio | Obligatorio | Plan ADKAR 30-60-90 | EV-004 | VALIDADO | Revisión de contenido |
| R0-3.1 | Plantilla R4 / Guía 2.1 | Política de IA responsable (permitido/prohibido) | Obligatorio | Política | EV-005 | VALIDADO | 26 secciones; ejemplos ChatGPT/Claude/Gemini |
| R0-3.2 | Plantilla R4 | Riesgos de sesgo y protección de datos del país | Obligatorio | Política, matriz de riesgos | EV-005, EV-006 | VALIDADO | Normativa verificada en texto oficial (BCN, Planalto) el 28-11-2026 |
| R0-3.3 | Plantilla R4 | Comité y frecuencia de auditoría | Obligatorio | Política | EV-005 | VALIDADO | Comité de 8; auditoría semestral |
| R0-PAG | Plantilla R4 | Hasta 2 páginas por etapa de Ruta 0 | Obligatorio | Informe | PDF de respaldo | VALIDADO | Etapas 1–3 ocupan < 2 páginas cada una en el PDF |
| R4-1.1 | Plantilla R4 / Guía 2.2 | Matriz SIPOC | Obligatorio | SIPOC | EV-007 | VALIDADO | Tabla nativa en el informe |
| R4-1.2 | Plantilla R4 | Diagrama de Ishikawa | Obligatorio | Ishikawa | EV-008 | VALIDADO | PNG + texto estructurado |
| R4-1.3 | Plantilla R4 | 3 causas principales | Obligatorio | Ishikawa | EV-008 | VALIDADO | Justificación con evidencia |
| R4-1.4 | Plantilla R4 | Intervención prioritaria | Obligatorio | Procesos | EV-009 | VALIDADO | Fases, TO-BE y alternativas ERP |
| R4-2.1 | Plantilla R4 | Prompts usados en Claude | Opcional | Registro de prompts | EV-015 | VALIDADO (con aclaración) | Uso real de Claude Code; no se usó claude.ai/Live Artifacts (declarado) |
| R4-2.2 | Plantilla R4 | Panel o informe generado | Opcional | Dashboard | EV-013, EV-014 | VALIDADO | 7 vistas; pruebas y capturas reales |
| R4-2.3 | Plantilla R4 | Anomalías identificadas | Opcional | Anomalías | EV-011 | VALIDADO | Criterios y pruebas de materialidad |
| R4-2.4 | Plantilla R4 | Proyección próximo trimestre en USD con supuestos | Opcional | Proyección | EV-012 | VALIDADO | Segunda implementación coincide |
| EV-1 | Guía 2.3 / Plantilla | Anexo de evidencias con enlaces accesibles | Obligatorio | Índice de evidencias | evidencias/ | VALIDADO | 28 URL únicas / 40 hipervínculos HTTP 200 sin sesión (28-11-2026) |
| ENT-1 | Guía pasos 1–3 | Copia propia en Google Docs con nombre recomendado | Obligatorio | Informe Google Docs | URL privada (private/entrega) | VALIDADO | Documento nativo; conversión revisada (14 págs., 5 imágenes, enlaces conservados) |
| ENT-2 | Guía paso 3 | Acceso "Cualquier persona con el enlace" como Lector, probado sin sesión | Obligatorio | Informe Google Docs | — | VALIDADO | Abierto sin cookies: modo lector, sin edición |
| ENT-3 | Plantilla | Correo electrónico del estudiante | Obligatorio | Informe | — | VALIDADO | Confirmado por el estudiante (28-11-2026) |
| ENT-4 | Guía paso 4 | Envío en Alura | Obligatorio | — | — | NO APLICA (lo hace el estudiante) | — |
| VID | Plantilla | Video de demostración (≤ 5 min) | Opcional | — | — | NO APLICA (no elaborado) | — |
| QA | Misión | Pruebas automatizadas, informe QA y auditoría final | Complementario | tests/, informe QA, auditoria_final.md | EV-016 | VALIDADO | 97/97 pytest; auditoría independiente con hallazgos corregidos |
| GH | Misión | Repositorio actualizado sin material privado | Complementario | GitHub | test_artifacts | VALIDADO (con salvedad) | Árbol actual limpio; materiales del curso aún en el historial (commit 85ab806), saneamiento pendiente de autorización |
