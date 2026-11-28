"""Existencia de artefactos, integridad de referencias y ausencia de datos privados en el repositorio público."""
import re
import subprocess
from pathlib import Path

import pytest

FIGURES = ["fin_01_ingresos_trimestrales.png", "fin_02_puente_ebitda.png", "fin_03_tendencias_deterioro.png",
           "fin_04_proyeccion_escenarios.png", "ops_01_indicadores_vs_meta.png", "r0_01_ai_canvas_IA-1.png",
           "r0_01_ai_canvas_IA-2.png", "r0_01_ai_canvas_IA-3.png", "r0_02_matriz_esfuerzo_impacto.png",
           "r0_03_roi_escenarios.png", "r4_01_sipoc.png", "r4_02_ishikawa.png", "r4_03_proceso_as_is.png", "r4_04_proceso_to_be.png"]
PROCESSED = ["pl_wide.csv", "pl_long.csv", "products.csv", "operations.csv", "margins.csv", "ebitda_bridge.csv",
             "verification.csv", "anomalies.csv", "trends.csv", "projection.csv", "sensitivity.csv", "roi.csv",
             "prioritization.csv", "quality_issues.csv", "data_dictionary.csv", "summary.json", "cost_rates.json"]


@pytest.mark.parametrize("name", FIGURES)
def test_figure_exists_and_not_empty(root, name):
    p = root / "assets" / "figures" / name
    assert p.exists() and p.stat().st_size > 20_000


@pytest.mark.parametrize("name", PROCESSED)
def test_processed_exists(root, name):
    assert (root / "data" / "processed" / name).exists()


def test_roi_workbook_exists(root):
    assert (root / "docs/ruta-0/priorizacion-roi/Modelo_ROI_Taranis_Black.xlsx").exists()


def _tracked_files(root: Path):
    try:
        out = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True).stdout
        files = [root / f for f in out.splitlines()]
        out2 = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=root, capture_output=True, text=True).stdout
        return [f for f in files + [root / f for f in out2.splitlines()] if f.exists()]
    except Exception:
        pytest.skip("git no disponible")


def test_relative_links_in_markdown_resolve(root):
    broken = []
    for md in [f for f in _tracked_files(root) if f.suffix == ".md"]:
        text = md.read_text(encoding="utf-8", errors="ignore")
        for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
            if link.startswith(("http://", "https://", "mailto:")):
                continue
            if not (md.parent / link).resolve().exists():
                broken.append(f"{md.relative_to(root)} -> {link}")
    assert not broken, broken


def test_private_material_not_published(root):
    files = _tracked_files(root)
    rel = [f.relative_to(root).as_posix() for f in files]
    assert not any(r.startswith("private/") for r in rel)
    assert not any(r.endswith((".zip", ".env")) for r in rel)
    assert not any(Path(r).name.startswith(("Plantilla_", "Copia de Plantilla", "Guia_uso")) for r in rel)
    assert not any("Base_de_colaboradores" in r or "Prospectos_B2B" in r for r in rel)


def test_no_secrets_or_personal_emails(root):
    pat_secret = re.compile(r"(gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY)")
    pat_mail = re.compile(r"[A-Za-z0-9._%+-]+@(gmail|hotmail|outlook|yahoo)\.[a-z.]+", re.I)
    hits = []
    for f in _tracked_files(root):
        if f.suffix.lower() not in {".py", ".md", ".txt", ".csv", ".json", ".toml", ".bat", ".yml", ".yaml", ".html", ".cfg"}:
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        if pat_secret.search(t) or pat_mail.search(t):
            hits.append(f.relative_to(root).as_posix())
    assert not hits, hits


def test_gitignore_excludes_private(root):
    gi = (root / ".gitignore").read_text(encoding="utf-8")
    for entry in ["private/", ".venv/", ".env"]:
        assert entry in gi
