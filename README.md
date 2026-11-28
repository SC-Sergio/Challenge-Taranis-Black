# Taranis Black — AI Business Transformation

**Challenge Taranis Black — ONE AI for Business G11** (Oracle Next Education + Alura Latam) · Ruta 0 (base estratégica) + **Ruta 4: IA para Finanzas y Operaciones**, incluida la etapa opcional.

> **Taranis Black es una empresa ficticia.** Todos los datos provienen del kit simulado oficial del desafío. La identidad visual del dashboard es conceptual y no representa ninguna marca real. Los materiales originales del curso (plantillas, guía y kit) **no se redistribuyen** en este repositorio.

![Dashboard — resumen ejecutivo](evidencias/capturas/dashboard_1_resumen_1920x1080.png)

## Contexto
Taranis Black (ergonomía corporativa: sillas ErgoPro, escritorios SmartDesk, cabinas Silence y accesorios) factura ~USD 48 M al año con 280 colaboradores y crece más de 35 % anual. Sus procesos de Finanzas y Operaciones son manuales: conciliación entre tres planillas y un ERP heredado sin API, aprobaciones de crédito por correo y facturación con transcripción manual.

## Objetivos
1. Identificar, priorizar y gobernar casos de uso de IA (Ruta 0: AI Canvas, Esfuerzo × Impacto, ROI, gestión del cambio, política de IA responsable).
2. Diagnosticar el flujo pedido → facturación → despacho con SIPOC e Ishikawa y proponer una intervención (Ruta 4, etapa obligatoria).
3. Analizar el presupuesto vs real, detectar anomalías y proyectar el próximo trimestre, con un panel funcional (Ruta 4, etapa opcional).

## Principales hallazgos
- Ingresos brutos reales **USD 48,5 M** (−0,2 % vs presupuesto), pero **EBITDA USD 5,77 M (−41 %)** y resultado líquido USD 3,11 M (−48 %).
- La brecha es **operativa**: fletes (−USD 1,36 M), cancelaciones (−USD 675 mil), provisión por morosidad (−USD 670 mil), reentregas (−USD 515 mil) y gastos administrativos (−USD 260 mil), todas **empeorando trimestre a trimestre**.
- Indicadores entre 2,8× y 13,6× sobre su meta: cierre contable 7 días (meta 2), crédito 48 h (meta 4), divergencias de facturación 6,8 % (meta < 0,5 %).
- Causas raíz prioritarias: aprobación de crédito centralizada sin matriz de alzada; captura manual de datos de la propuesta; datos maestros fragmentados.
- Recomendación: **IA-1 procesamiento inteligente de pedidos y precalificación crediticia** → IA-3 copiloto comercial con validación en origen → IA-2 anomalías y conciliación asistida. El primer paso (matriz de alzada + formulario + SLA) no requiere IA.

## Solución y arquitectura
```
private/source/kit (no publicado) ──► src/taranis/data.py (lectura + validación de esquema)
                                         │
                                         ├─► finance.py   variaciones, verificación (205 controles), márgenes,
                                         │                 puente EBITDA, anomalías, proyección y sensibilidad
                                         ├─► roi.py       ROI por escenario, priorización Esfuerzo × Impacto
                                         ├─► quality.py   registro de incidencias y diccionario de datos
                                         └─► content.py   fuente única del contenido cualitativo
scripts/build_data.py ──► data/processed/*.csv|json (agregados publicables)
scripts/build_figures.py ──► assets/figures/*.png        scripts/build_docs.py ──► docs/**.md
scripts/build_roi_workbook.py ──► Modelo_ROI (fórmulas)   scripts/build_report.py ──► informe DOCX (privado)
dashboard/app.py (Streamlit + Plotly) ◄── data/processed     tests/ (pytest + streamlit.testing)
```

## Entregables
| Área | Documento |
|---|---|
| Ruta 0 · Etapa 1 | [AI Canvas de los 3 casos de uso](docs/ruta-0/ai-canvas/AI_Canvas.md) |
| Ruta 0 · Etapa 2 | [Priorización, ROI y métricas](docs/ruta-0/priorizacion-roi/priorizacion_roi_metricas.md) · [Modelo ROI (Excel con fórmulas)](docs/ruta-0/priorizacion-roi/Modelo_ROI_Taranis_Black.xlsx) · [Gestión del cambio 30-60-90](docs/ruta-0/gestion-del-cambio/plan_gestion_cambio.md) |
| Ruta 0 · Etapa 3 | [Política de IA responsable](docs/ruta-0/gobernanza/politica_ia_responsable.md) · [Matriz de riesgos](docs/ruta-0/gobernanza/matriz_riesgos.md) |
| Ruta 4 · Etapa 1 | [SIPOC](docs/ruta-4/sipoc/sipoc.md) · [Ishikawa y causas raíz](docs/ruta-4/ishikawa/ishikawa.md) · [AS-IS, TO-BE e intervención](docs/ruta-4/procesos/procesos_as_is_to_be.md) |
| Ruta 4 · Etapa 2 | [Análisis financiero](docs/ruta-4/analisis-financiero/informe_financiero.md) · [Anomalías y calidad de datos](docs/ruta-4/analisis-financiero/anomalias_y_calidad.md) · [Proyección](docs/ruta-4/analisis-financiero/proyeccion.md) · [Diccionario de datos](docs/ruta-4/analisis-financiero/diccionario_datos.md) · [Registro de prompts](prompts/registro_prompts.md) |
| Evidencias y calidad | [Índice de evidencias](evidencias/INDICE_EVIDENCIAS.md) · [Informe QA](docs/qa/informe_qa.md) · [Matriz de trazabilidad](docs/continuidad/matriz_trazabilidad.md) |
| Estudio | [Guía de comprensión del proyecto](docs/guia_comprension.md) |

El informe oficial se entrega como documento de Google Docs (enlace en la plataforma de Alura); su copia con datos personales no se publica aquí.

## Instalación y ejecución (Windows)
Requisitos: Python 3.12 y Git.
```powershell
git clone https://github.com/SC-Sergio/Challenge-Taranis-Black.git
cd Challenge-Taranis-Black
.\run_dashboard.bat
```
`run_dashboard.bat` crea un entorno virtual local `.venv`, instala `requirements.txt` y abre el dashboard en `http://localhost:8501`. No requiere claves API. Para abrir una vista directamente: `http://localhost:8501/?vista=6`.

Regenerar todo (requiere el kit oficial en `private/source/kit`, no incluido):
```powershell
.venv\Scripts\python scripts\build_data.py
.venv\Scripts\python scripts\build_figures.py
.venv\Scripts\python scripts\build_roi_workbook.py
.venv\Scripts\python scripts\build_docs.py
```

## Pruebas
```powershell
.venv\Scripts\python -m pytest
```
Cubren lectura y esquema del Excel, 205 controles de recálculo, variaciones, márgenes, división por cero, anomalías, proyección (con una segunda implementación independiente), ROI, la hoja Excel (recalculada con un motor de fórmulas independiente), las 7 vistas del dashboard y sus filtros y simuladores, la existencia de artefactos, enlaces internos y la ausencia de secretos o materiales privados. Las pruebas que necesitan el kit privado se omiten automáticamente si no está disponible. Resultados: [informe QA](docs/qa/informe_qa.md) (97/97 aprobadas) y [auditoría final independiente](docs/qa/auditoria_final.md).

**Estado de la entrega:** el informe académico fue creado en Google Docs, compartido como lector y verificado sin sesión (28-11-2026). Su enlace no se publica en este repositorio.

## Tecnologías
Python 3.12 · pandas · openpyxl · matplotlib · Plotly · Streamlit · pytest · python-docx · formulas · Playwright (capturas con Microsoft Edge) · Git/GitHub.

## Limitaciones
- Solo cuatro trimestres agregados: sin datos por pedido, cliente ni mes. No se entrenan modelos predictivos; la proyección es por escenarios.
- Las hojas del Excel tienen alcances distintos (p. ej., ingresos USD 48,5 M vs 47,4 M por producto); se documentan sin ajustarlas.
- El ROI usa supuestos académicos explícitos; no son ahorros garantizados.
- La política de IA es una propuesta académica, no asesoría jurídica.

## Uso de IA
Proyecto desarrollado con asistencia de **Claude (Anthropic) en Claude Code**, con el modelo Claude Opus 5.5: análisis, código, documentación y pruebas. Toda cifra se verifica con pruebas automatizadas reproducibles. Detalle en el [registro de prompts](prompts/registro_prompts.md). El dashboard no ejecuta IA en tiempo real.

## Atribuciones y licencia
- Caso, kit de datos y plantillas: © Alura Latam / Oracle Next Education, usados con fines educativos y **no redistribuidos**.
- Normativa y marcos citados: ver [FUENTES.md](FUENTES.md).
- El código original de este repositorio (carpetas `src/`, `scripts/`, `dashboard/`, `tests/`) puede reutilizarse con atribución. Esto no concede derechos sobre los materiales educativos de terceros.

## Estado
Ver [ESTADO_ACTUAL.md](ESTADO_ACTUAL.md).
