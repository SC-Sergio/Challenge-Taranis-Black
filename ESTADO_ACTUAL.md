# Estado actual del proyecto

Actualizado: 2026-11-27 (fin de sesión 1).

## Objetivo y alcance
Entregar el Challenge Taranis Black (ONE AI for Business G11) como informe en Google Docs con enlace público de lectura, más un repositorio reproducible. Alcance aprobado: **Ruta 0 completa + Ruta 4 (etapa obligatoria y opcional)** con dashboard funcional. Fecha límite indicada en los materiales: 29-11-2026 (hora exacta de cierre no verificada en la plataforma).

## Decisiones aprobadas y tomadas
- Ruta 4 — IA para Finanzas y Operaciones; moneda USD; español.
- Casos de uso: IA-1 pedidos + precalificación crediticia; IA-2 anomalías + conciliación; IA-3 copiloto comercial con validación en origen. Orden IA-1 → IA-3 → IA-2.
- Proyección por escenarios (sin modelos estadísticos: 4 trimestres).
- ROI solo con pérdidas del kit asignadas a una iniciativa; capacidad liberada aparte.
- Materiales originales del curso retirados del árbol publicado (permanecen en el historial anterior a `2724f34`; reescribir el historial no se hizo para no usar force push).

## Fases
| Fase | Estado |
|---|---|
| 0 Preparación y auditoría | Completa |
| 1 Datos y calidad | Completa (205/205 controles; 17 incidencias) |
| 2–4 Ruta 0 (canvas, priorización/ROI/cambio, gobernanza) | Completa |
| 5 Ruta 4 obligatoria (SIPOC, Ishikawa, causas, AS-IS/TO-BE) | Completa |
| 6 Ruta 4 opcional (análisis, anomalías, proyección, prompts) | Completa (declarado: se usó Claude Code, no claude.ai) |
| 7 Dashboard | Completo y probado (7 vistas; capturas reales en 3 tamaños) |
| 8 QA | 96/96 pruebas aprobadas |
| 9 Evidencias | 18 evidencias; 28 enlaces públicos verificados sin sesión (HTTP 200) |
| 10 Informe Google Docs | **Pendiente**: DOCX listo en `private/entrega`; falta acceso a la cuenta Google del estudiante |
| 11 Permisos y verificación | **Pendiente** (depende de la fase 10) |
| 12 Continuidad | Completa |
| 13 Auditoría final | Pendiente |

## Artefactos
- Informe DOCX y PDF de respaldo: `private/entrega/` (privado, con datos personales).
- Datos del estudiante para el informe: `private/entrega/datos_estudiante.json` (privado).
- Kit y plantillas originales: `private/source/` (privado).

## Problemas abiertos
1. Conector de Google Drive no autenticado y extensión Claude in Chrome no conectada; el navegador integrado no tiene sesión de Google.
2. Correo electrónico del estudiante para la plantilla: debe confirmarlo el estudiante.
3. Texto oficial de la Ley 21.855 no leído (verificado en fuentes secundarias múltiples).

## Siguiente acción concreta
Con acceso a Google: subir el DOCX a Drive como documento de Google con el nombre "[Reto Taranis Black] — Ruta 4 (Finanzas y Operaciones) — <nombre>", revisar la conversión, configurar "Cualquier persona con el enlace · Lector" y verificar sin sesión.

## Recuperación
Leer [docs/continuidad/INSTRUCCIONES_AGENTES.md](docs/continuidad/INSTRUCCIONES_AGENTES.md), ejecutar `pytest` y continuar desde la siguiente acción.
