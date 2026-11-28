# Matriz de riesgos de IA (Ruta 0 · Etapa 3)
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-28.


Escala: probabilidad e impacto de 1 a 5; nivel = probabilidad × impacto (1–7 bajo, 8–14 medio, 15–25 alto). El riesgo residual supone los controles implementados y verificados.

| Riesgo | Prob. | Impacto | Nivel inherente | Medidas preventivas | Control | Responsable | Riesgo residual | Seguimiento |
|---|---|---|---|---|---|---|---|---|
| Ingreso de datos personales o confidenciales en herramientas de IA no autorizadas | 4 | 4 | 16 (Alto) | Lista de herramientas autorizadas; cuentas empresariales; capacitación; clasificación de la información. | Bloqueo de herramientas no autorizadas y revisión de registros de uso. | Seguridad de la información | 8 (Medio) | Revisión mensual de registros |
| Error de extracción que genera una factura o un despacho incorrecto | 3 | 4 | 12 (Medio) | Validación por reglas, umbral de confianza y revisión humana antes de emitir. | Muestreo semanal de pedidos y métrica de precisión por campo. | Gerencia Financiera | 6 (Bajo) | Tablero semanal |
| Alucinación en resúmenes o explicaciones que induzca una mala decisión | 3 | 4 | 12 (Medio) | Resúmenes con cita del registro de origen; prohibido usar la IA como fuente única. | Verificación humana obligatoria; registro de errores. | Dueño de cada proceso | 6 (Bajo) | Registro de incidentes |
| Sesgo o discriminación en criterios de crédito | 2 | 5 | 10 (Medio) | Reglas de crédito basadas en variables financieras objetivas; prohibido usar datos sensibles o proxies; revisión del comité. | Auditoría semestral de aprobaciones/rechazos por segmento; derecho de revisión (LGPD art. 20). | Comité de IA + DPO | 4 (Bajo) | Auditoría semestral |
| Incumplimiento de LGPD / Ley 19.628 (base legal, finalidad, transparencia) | 3 | 5 | 15 (Alto) | Inventario de tratamientos; base legal documentada; minimización; evaluación de impacto para usos de riesgo. | Revisión del DPO antes de cada piloto. | DPO / Legal | 4 (Bajo) | Revisión trimestral |
| Transferencia internacional de datos a proveedores de IA sin salvaguardas | 3 | 4 | 12 (Medio) | Contratos con cláusulas de protección de datos, sin uso de datos para entrenamiento y con región y retención definidas. | Evaluación de proveedores antes de la contratación. | Legal + TI | 4 (Bajo) | Revisión anual de proveedores |
| Fatiga de alertas por falsos positivos (IA-2) | 3 | 3 | 9 (Medio) | Umbrales de materialidad calibrados; priorización por severidad. | Métrica de precisión de alertas. | Controller | 4 (Bajo) | Mensual |
| Comunicación externa con promesas no autorizadas (IA-3) | 3 | 3 | 9 (Medio) | Sin envío automático; plantillas aprobadas; reglas de descuentos y plazos. | Revisión por muestreo de correos. | Coordinación Comercial | 3 (Bajo) | Mensual |
| Dependencia de un proveedor o caída del servicio | 2 | 3 | 6 (Bajo) | Procedimiento manual de contingencia documentado; exportación de datos. | Prueba semestral de contingencia. | TI | 4 (Bajo) | Semestral |
