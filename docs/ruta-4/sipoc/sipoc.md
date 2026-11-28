# Matriz SIPOC — Aprobación de pedidos, facturación y despacho B2B
> Empresa ficticia (kit simulado del Challenge ONE AI for Business G11). Documento generado por `scripts/build_docs.py` el 2026-11-28.


**Alcance:** Desde la recepción de la propuesta comercial firmada hasta la expedición del pedido desde el CD de Joinville (SC).
**Volumen:** 180–220 pedidos corporativos facturados al mes (~70 % de los ingresos, USD 33,6 M/año). **Meta directiva:** ≤ 24 horas hábiles entre firma y expedición. **Situación actual:** > 5 días hábiles.

| S · Proveedores | I · Entradas | P · Proceso | O · Salidas | C · Clientes |
|---|---|---|---|---|
| Consultores de ventas B2B y SDR | Propuesta comercial firmada (PDF) | 1. Recepción y selección de propuestas en el correo de Finanzas | Orden de venta registrada en el sistema | Asistentes financieros (análisis de crédito) |
| Clientes corporativos (compradores B2B) | Datos de registro (CNPJ, inscripción estatal, dirección de entrega) | 2. Consulta al buró de crédito y al historial de compras | Expediente y dictamen de crédito del cliente | Gerente financiero (aprobador) |
| Buró de crédito (Serasa Experian) | Puntaje financiero, protestos y deudas activas | 3. Solicitud y aprobación del crédito asignado | Autorización formal de facturación a plazo | Facturación / Contabilidad |
| Gerente financiero (aprobador) | Autorización del límite de crédito por correo electrónico | 4. Emisión de NF-e y generación de boletos 30/60/90 | DANFE, XML de la NF-e y boletos bancarios | Cliente comprador (recibe boletos y NF-e) |
| CD de Santa Catarina y transportistas | Tabla de fletes homologados y rutas logísticas | 5. Transmisión de la orden de expedición y programación | Lista de picking y minuta de embarque | Equipo del CD de Joinville y transportista |

![SIPOC](../../../assets/figures/r4_01_sipoc.png)

Fuente: matriz oficial del documento 06 del kit, conservada y normalizada al español ("Datos cadastrales" → "Datos de registro"; "Dosis y dictamen" → "Expediente y dictamen").
