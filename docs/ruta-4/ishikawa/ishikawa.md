# Diagrama de Ishikawa (6M) y causas raíz
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-27.


**Problema central:** Ciclo pedido–despacho > 5 días hábiles (meta 24 h) y cierre contable de 7 días (meta 2) con errores de facturación, fletes de emergencia y cancelaciones.

Manifestación **operativa**: ciclo pedido–despacho > 5 días hábiles. Manifestación **contable**: cierre mensual de 7 días (5 días de retraso sobre la meta de 2). Son indicadores distintos que comparten causas.

![Ishikawa](../../../assets/figures/r4_02_ishikawa.png)

### Método
- Sin procedimientos operativos estándar (POP)
- Flujo informal por correo electrónico
- Sin matriz de alzada: todo pedido requiere gerencia
- Reglas CIF/FOB no verificadas antes del cierre
### Máquina
- ERP heredado sin integración por API
- Sin OCR ni IA para leer propuestas en PDF
- 3 hojas de cálculo locales no sincronizadas
### Mano de obra
- Equipo financiero sobrecargado con digitación
- Desmotivación y desgaste en cierres
- Liderazgo centraliza aprobaciones y retiene el flujo
### Material
- Propuestas con campos incompletos
- Códigos de producto divergentes propuesta vs ERP
- Dirección del cliente no actualizada en la venta
### Medición
- Sin indicadores de SLA por etapa
- Directora descubre retrasos a fin de mes
- Sin visibilidad de pedidos retenidos por área
### Medio ambiente
- Distancia y fricción São Paulo ↔ Joinville
- Cultura reactiva de 'apagar incendios'

## Tres causas raíz prioritarias
Criterios de selección: evidencia oficial, impacto operativo, impacto financiero estimado, factibilidad y relación con otras causas. No hay datos de frecuencia por pedido en el kit, por lo que la priorización es cualitativa y **no demuestra causalidad empírica**.

### 1. Aprobación de crédito centralizada y sin reglas (sin matriz de alzada ni SLA)
- **Categorías:** Método + Mano de obra + Medición
- **Evidencia oficial:** Pasos 3–4 del AS-IS: todo pedido, incluso de USD 8.000 de clientes antiguos, depende del gerente; espera de 24–48 h. Homologación 48 h vs meta 4 h.
- **Impacto operativo:** Explica la mayor espera conocida del ciclo (24–48 h de las > 5 días hábiles).
- **Impacto financiero:** USD 1,25 M/año estimados en pedidos cancelados por lentitud; cancelaciones contables reales 2,2× el presupuesto.
- **Factibilidad de intervención:** Alta: requiere decisión directiva y reglas; no depende de integrar el ERP.

### 2. Captura y transcripción manual de datos de la propuesta (sin OCR, sin formulario estándar, ERP sin API)
- **Categorías:** Máquina + Material + Método
- **Evidencia oficial:** Paso 2 (40 min/pedido) y paso 5 (errores de códigos e inscripción estatal); divergencias en 6,8 % de las NF-e; fletes de emergencia 2,8 %.
- **Impacto operativo:** Genera retrabajo en tres puntos del flujo y devoluciones al vendedor.
- **Impacto financiero:** USD 960 mil/año en fletes duplicados y USD 390 mil/año en errores de facturación (estimados); reentregas 3,5× el presupuesto.
- **Factibilidad de intervención:** Media: OCR/IA y capa de validación; la integración con el ERP debe ser por archivos o RPA supervisada.

### 3. Datos maestros fragmentados (3 hojas de cálculo no sincronizadas y catálogo/precios desactualizados en el ERP)
- **Categorías:** Máquina + Material
- **Evidencia oficial:** Divergencia entre la tabla de precios comercial y el registro del ERP (hoja 3); conciliación manual de 3 planillas + ERP (cierre de 7 días).
- **Impacto operativo:** Impide validar automáticamente y alarga el cierre contable.
- **Impacto financiero:** USD 180 mil/año en horas extras y auditorías; contribuye a errores de facturación.
- **Factibilidad de intervención:** Media: requiere gobierno de datos y una fuente única, prerequisito de IA-1 e IA-2.

## Síntomas, consecuencias e hipótesis
| Elemento | Clasificación |
|---|---|
| Ciclo > 5 días hábiles | Síntoma (manifestación operativa) |
| Cierre contable de 7 días | Síntoma (manifestación contable) |
| Cancelaciones, reentregas, fletes de emergencia | Consecuencias financieras |
| Desmotivación del equipo financiero | Consecuencia y a la vez factor agravante |
| La lentitud provoca la caída de ingresos B2B en T3–T4 | Hipótesis no demostrada (evidencia descriptiva) |
