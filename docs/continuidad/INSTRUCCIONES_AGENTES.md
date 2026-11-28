# Instrucciones comunes para agentes (Codex y Claude Code)

Este archivo es la **fuente única** de instrucciones; `AGENTS.md` y `CLAUDE.md` solo remiten aquí para evitar divergencias.

## Al iniciar o reanudar una sesión
1. `git status` y `git log --oneline -5`; confirmar la rama.
2. Leer [ESTADO_ACTUAL.md](../../ESTADO_ACTUAL.md) y la [matriz de trazabilidad](matriz_trazabilidad.md).
3. Contrastar los estados registrados con los archivos reales y con `pytest`.
4. Continuar desde la primera tarea pendiente; no rehacer trabajo validado.

## Reglas del proyecto
- Idioma de los entregables: español profesional. Moneda: USD.
- Alcance aprobado: Ruta 0 completa + Ruta 4 (obligatoria y opcional). No desarrollar otras rutas.
- Fuente de verdad: kit oficial en `private/source/kit` (local, excluido de Git). No modificar originales.
- No publicar: materiales del curso, datos personales, correos, credenciales, tokens, el informe con datos personales (`private/entrega`).
- Distinguir dato observado, estimación del kit, cálculo propio y supuesto. No sumar pérdidas superpuestas. No entrenar modelos con 4 trimestres.
- Supervisión humana obligatoria en crédito, facturación, pagos y comunicaciones externas.
- No inventar accesos, capturas, enlaces, resultados ni ejecuciones.
- Sin force push; trabajar en rama de desarrollo y fusionar en `main` tras pruebas.

## Comandos
```powershell
.venv\Scripts\python scripts\build_data.py          # datos procesados (requiere kit)
.venv\Scripts\python scripts\build_figures.py       # visualizaciones
.venv\Scripts\python scripts\build_roi_workbook.py  # Excel ROI con fórmulas
.venv\Scripts\python scripts\build_docs.py          # documentación derivada + índice de evidencias
.venv\Scripts\python scripts\build_report.py        # informe DOCX (privado)
.venv\Scripts\python scripts\capture_dashboard.py   # capturas reales (dashboard corriendo en :8501)
.venv\Scripts\python -m pytest                      # pruebas
```

## Informe en Google Docs (ya creado)
- Existe un documento nativo de Google Docs con el nombre recomendado, compartido como Lector. Su URL está solo en `private/entrega/ENTREGA_FINAL.md`: no publicarla.
- Si el informe cambia: regenerar el DOCX y el PDF y actualizar **ese** documento; no crear duplicados. El navegador integrado no puede usar el selector de archivos ni abrir pestañas nuevas por sí solo: la subida y "Guardar como Documentos de Google" requieren un clic del estudiante.
- Verificar el enlace sin sesión con un contexto de navegador sin cookies (Playwright) y comprobar la exportación `export?format=pdf`.

## Después de cada fase validada
Actualizar documentación, matriz de trazabilidad y ESTADO_ACTUAL.md; ejecutar pruebas; commit coherente; sincronizar con GitHub.
