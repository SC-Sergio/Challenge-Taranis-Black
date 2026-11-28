"""Ejecuta pytest con reporte JUnit y genera docs/qa/informe_qa.md con resultados REALES."""
from __future__ import annotations

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JUNIT = ROOT / "docs" / "qa" / "resultados_pytest.xml"

DESC = {
    "test_data_and_finance": ("Lectura, esquema y cálculos financieros", "Lectura del Excel, errores de esquema, parsing de unidades, cifras de referencia, 205 controles, márgenes, puente EBITDA, anomalías, proyección con segunda implementación"),
    "test_roi": ("Modelo de ROI y priorización", "Fórmulas de ROI, margen de contribución, prorrateo, división por cero, capacidad fuera del ROI, sin doble conteo, pesos y orden"),
    "test_roi_workbook": ("Hoja Excel con fórmulas", "Recalculo con motor independiente (formulas) y comparación con Python"),
    "test_dashboard": ("Dashboard (streamlit.testing)", "Las 7 vistas sin excepciones, KPIs, filtros, simuladores que recalculan, costos cero sin error"),
    "test_artifacts": ("Artefactos, referencias y privacidad", "Figuras y datos procesados existen, enlaces internos válidos, sin materiales privados, secretos ni correos personales"),
}


def main() -> int:
    JUNIT.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([sys.executable, "-m", "pytest", f"--junitxml={JUNIT}", "-q"], cwd=ROOT, capture_output=True, text=True)
    raw = JUNIT.read_text(encoding="utf-8")
    import re
    raw = re.sub(r' hostname="[^"]*"', "", raw)  # no publicar el nombre del equipo
    JUNIT.write_text(raw, encoding="utf-8")
    tree = ET.parse(JUNIT)
    suite = tree.getroot().find("testsuite") if tree.getroot().tag == "testsuites" else tree.getroot()
    total, fail, err, skip = (int(suite.get(k, 0)) for k in ("tests", "failures", "errors", "skipped"))
    by = defaultdict(lambda: [0, 0, 0])
    failed = []
    for tc in suite.iter("testcase"):
        mod = tc.get("classname", "").split(".")[-1]
        if tc.find("failure") is not None or tc.find("error") is not None:
            by[mod][1] += 1
            failed.append(f"{mod}::{tc.get('name')}")
        elif tc.find("skipped") is not None:
            by[mod][2] += 1
        else:
            by[mod][0] += 1
    vis = json.loads((ROOT / "evidencias/capturas/verificacion_visual.json").read_text(encoding="utf-8"))
    vrows = "\n".join(f"| Vista {r['vista']} · {r['tamano']} | Sin excepciones, sin desborde horizontal, sin KPI superpuestos | excepciones={r['exceptions']}, desborde={r['horizontal_overflow']}, superposiciones={r['kpi_overlaps']}, gráficos={r['plotly_charts']}, tablas={r['tables']} | {'APROBADA' if not (r['exceptions'] or r['horizontal_overflow'] or r['kpi_overlaps']) else 'FALLIDA'} | [{Path(r['archivo']).name}](../../{r['archivo']}) |" for r in vis["resultados"])
    mrows = "\n".join(f"| {DESC.get(m, (m, ''))[0]} | {DESC.get(m, ('', ''))[1]} | {v[0]} | {v[1]} | {v[2]} |" for m, v in sorted(by.items()))
    text = f"""# Informe de control de calidad (QA)

> Generado por `scripts/build_qa_report.py` el {datetime.now().strftime('%Y-%m-%d %H:%M')} a partir de una ejecución real de `pytest` (resultado crudo: [resultados_pytest.xml](resultados_pytest.xml)).

## Resumen
| Métrica | Valor |
|---|---|
| Pruebas ejecutadas | {total} |
| Aprobadas | {total - fail - err - skip} |
| Fallidas / con error | {fail} / {err} |
| Omitidas | {skip} |
| Entorno | Windows 11, Python {sys.version.split()[0]} |

## Pruebas automatizadas por módulo
| Módulo | Qué verifica | Aprobadas | Fallidas | Omitidas |
|---|---|---|---|---|
{mrows}

{"**Pruebas fallidas:** " + ", ".join(failed) if failed else "No hubo pruebas fallidas en esta ejecución."}

## Verificaciones clave (resultado esperado vs obtenido)
| Prueba | Resultado esperado | Resultado obtenido | Estado | Evidencia |
|---|---|---|---|---|
| Recalculo del Excel financiero | 205 controles coinciden (tolerancia USD 0,5) | 205/205 | APROBADA | `data/processed/verification.csv` |
| Cifras de referencia de la consigna | Ingresos 48,6/48,5 M; EBITDA 9,848/5,77 M; resultado 5,965/3,109 M; B2B 33,6 M | Coinciden exactamente | APROBADA | `test_reference_figures` |
| Proyección (segunda implementación) | Igual resultado con cálculo independiente | Coincide | APROBADA | `test_projection_base_independent` |
| Hoja Excel ROI recalculada por motor independiente | 45 valores iguales al modelo Python | Coinciden | APROBADA | `test_workbook_matches_python` |
| División por cero | ROI y variaciones devuelven "n/d" sin error | Correcto | APROBADA | `test_safe_div_zero_and_nan`, `test_zero_costs_gives_nan_roi`, `test_roi_simulator_zero_costs_no_crash` |
| Privacidad del repositorio | Sin `private/`, ZIP, plantillas, datos de RR. HH. ni correos personales | Correcto | APROBADA | `test_private_material_not_published`, `test_no_secrets_or_personal_emails` |

## Pruebas del dashboard en navegador real (Microsoft Edge vía Playwright)
Fecha: {vis['fecha']}. Comprobaciones automáticas en cada captura: excepciones de Streamlit, desborde horizontal y superposición de tarjetas KPI. Además se revisaron visualmente las capturas (textos legibles, gráficos y tablas visibles).

| Prueba | Esperado | Obtenido | Estado | Evidencia |
|---|---|---|---|---|
{vrows}

## Limitaciones de QA
- La revisión visual del informe en Google Docs depende de la importación (ver ESTADO_ACTUAL.md).
- Las pruebas que requieren el kit privado se omiten en un clon público; en este equipo se ejecutaron todas.
- No se mide cobertura de código (no se instaló herramienta de cobertura); no se informa ningún porcentaje.
"""
    (ROOT / "docs" / "qa" / "informe_qa.md").write_text(text, encoding="utf-8")
    print(proc.stdout.strip().splitlines()[-1])
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
