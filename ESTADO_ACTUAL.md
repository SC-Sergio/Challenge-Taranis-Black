# Estado actual del proyecto

Actualizado: 2026-11-28 (sesión 2: cierre y auditoría final).

## Resultado
**LISTO PARA REVISIÓN Y ENTREGA.** Todos los requisitos académicos obligatorios están preparados:
- El informe existe como documento nativo de Google Docs con el nombre recomendado.
- El acceso está configurado como "Cualquier persona con el enlace · Lector" y se comprobó sin sesión.
- La URL del informe se guarda solo en el archivo privado `private/entrega/ENTREGA_FINAL.md` (no se publica en el repositorio).
- Falta el envío en Alura, que hace el estudiante personalmente.

Fecha límite indicada en los materiales: 29-11-2026. La hora exacta de cierre no se verificó en la plataforma.

## Objetivo y alcance
Entregar el Challenge Taranis Black (ONE AI for Business G11): Ruta 0 completa más la Ruta 4 (etapas obligatoria y opcional), con dashboard funcional y un repositorio reproducible.

## Decisiones aprobadas y tomadas
- Ruta 4 — IA para Finanzas y Operaciones; moneda USD; idioma español.
- Casos de uso:
  - IA-1: pedidos + precalificación crediticia.
  - IA-2: anomalías + conciliación.
  - IA-3: copiloto comercial con validación en origen.
  - Orden de implementación: IA-1 → IA-3 → IA-2.
- Proyección por escenarios, sin modelos estadísticos (solo hay 4 trimestres). Todas las proporciones de costo parten de T4, incluido el CMV (auditoría A20).
- El ROI usa solo pérdidas del kit asignadas a una iniciativa; la capacidad liberada se informa aparte.
- Informe en Google Docs obtenido por conversión del DOCX, que se genera sobre la plantilla oficial de la Ruta 4. La plantilla original no se modificó.

## Fases
| Fase | Estado |
|---|---|
| 0 Preparación y auditoría | Completa |
| 1 Datos y calidad | Completa (205/205 controles; 17 incidencias de calidad/alcance) |
| 2–4 Ruta 0 | Completa |
| 5 Ruta 4 obligatoria | Completa |
| 6 Ruta 4 opcional | Completa (se usó Claude Code; no claude.ai ni Live Artifacts) |
| 7 Dashboard | Completo (7 vistas; capturas reales regeneradas el 28-11-2026) |
| 8 QA | 97/97 pruebas aprobadas |
| 9 Evidencias | 18 evidencias; 28 URL únicas (40 hipervínculos) verificadas sin sesión el 28-11-2026 |
| 10 Informe Google Docs | Completo: documento nativo con el nombre recomendado; conversión revisada (14 páginas, 5 imágenes, enlaces conservados) |
| 11 Permisos y verificación | Completa: "Cualquier persona con el enlace · Lector"; abierto sin cookies en modo lector |
| 12 Continuidad | Completa |
| 13 Auditoría final | Completa ([docs/qa/auditoria_final.md](docs/qa/auditoria_final.md)) |
| 14 Envío en Alura | Pendiente: lo hace el estudiante |

## Artefactos privados (no publicados)
- `private/entrega/`: DOCX y PDF finales, `ENTREGA_FINAL.md` (URL del informe e instrucciones), guía de revisión personal y datos del estudiante.
- `private/entrega/respaldo_2026-11-27/`: versiones anteriores del DOCX y el PDF.
- `private/source/`: kit y plantillas originales.

## Problemas abiertos
1. **Historial público de Git:** el commit `85ab806` ("Add files via upload") conserva 6 archivos originales del curso:
   - la guía de uso;
   - las 4 plantillas;
   - el ZIP del kit con datos sintéticos.

   No contiene secretos ni correos. Sanearlo exige reescribir el historial y hacer force push. No se hizo: necesita autorización expresa del estudiante (ver el plan abajo).
2. La evidencia de una revisión personal del informe la aporta el estudiante; no se fabricó.

## Plan de saneamiento del historial (no ejecutado; requiere autorización)
- **Afectados:**
  - `Guia_uso_plantillas_entrega_oficial_ES.pdf`
  - `Plantilla_Ruta_{1..4}_*.docx`
  - `Kit_de_datos_Taranis_Black_ES.zip`

  Son accesibles en GitHub a través del commit `85ab806` y de cualquier clon o fork existente.
- **Impacto sobre los enlaces:** los enlaces de evidencias apuntan a `blob/main/...`. Una reescritura cambia los hashes de los commits, pero no las rutas en `main`, así que los enlaces del informe seguirían funcionando.
- **Opción A:**
  1. Respaldo con `git clone --mirror` en `private/`.
  2. Limpieza con `git filter-repo --invert-paths` de los 6 archivos.
  3. `git push --force` de `main` y de `desarrollo/ruta4-entrega`.
  4. Si hace falta, pedir a GitHub Support la purga de las vistas en caché.
- **Opción B:** aceptar el riesgo. Son materiales de estudio distribuidos a los participantes, con datos sintéticos.
- **Autorizaciones necesarias:** el force push y la reescritura del historial, decididos por el estudiante.

## Siguiente acción concreta
El estudiante:
1. abre `private/entrega/ENTREGA_FINAL.md`;
2. revisa el Google Doc;
3. pega el enlace en la actividad de entrega del Challenge en Alura antes del cierre.

## Recuperación
Leer [docs/continuidad/INSTRUCCIONES_AGENTES.md](docs/continuidad/INSTRUCCIONES_AGENTES.md) y ejecutar `pytest`. Si se cambia el informe, regenerar el DOCX y el PDF y actualizar el Google Doc existente, sin crear otro.
