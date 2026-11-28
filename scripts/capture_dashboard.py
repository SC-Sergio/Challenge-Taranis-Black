"""Capturas REALES del dashboard en ejecución (evidencias) y verificación visual básica.

Requiere el dashboard corriendo en http://localhost:8501 y Microsoft Edge instalado (Playwright, canal msedge).
Uso: .venv\\Scripts\\python scripts\\capture_dashboard.py
Genera evidencias/capturas/*.png y evidencias/capturas/verificacion_visual.json
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidencias" / "capturas"
URL = "http://localhost:8501/?vista={}"
VIEWS = {1: "resumen", 2: "financiero", 3: "operaciones", 4: "anomalias", 5: "escenarios", 6: "roi", 7: "gobernanza"}
SIZES = {"1920x1080": (1920, 1080), "1366x768": (1366, 768), "movil_390x844": (390, 844)}

CHECK_JS = """
() => {
  const exc = document.querySelectorAll('[data-testid="stException"]').length;
  const docW = document.documentElement.scrollWidth, winW = window.innerWidth;
  const main = document.querySelector('[data-testid="stMain"]') || document.body;
  // superposición de tarjetas KPI
  const cards = [...document.querySelectorAll('.kpi')].map(e => e.getBoundingClientRect());
  let overlaps = 0;
  for (let i = 0; i < cards.length; i++) for (let j = i + 1; j < cards.length; j++) {
    const a = cards[i], b = cards[j];
    if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) overlaps++;
  }
  const small = [...main.querySelectorAll('p, li, td, label')].filter(e => e.offsetParent && parseFloat(getComputedStyle(e).fontSize) < 11).length;
  return {exceptions: exc, horizontal_overflow: docW > winW + 2, kpi_overlaps: overlaps,
          plotly_charts: document.querySelectorAll('.js-plotly-plot').length,
          tables: document.querySelectorAll('[data-testid="stDataFrame"]').length, tiny_text_elements: small,
          h1: (document.querySelector('h1') || {}).innerText || ''};
}
"""


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"fecha": datetime.now().isoformat(timespec="seconds"), "navegador": "Microsoft Edge (Playwright)", "resultados": []}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        for size_name, (w, h) in SIZES.items():
            mobile = w < 768
            ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1 if not mobile else 2,
                                      is_mobile=mobile, has_touch=mobile)
            page = ctx.new_page()
            views = VIEWS if size_name == "1920x1080" else {1: "resumen", 5: "escenarios", 6: "roi"}
            for n, name in views.items():
                page.goto(URL.format(n), wait_until="networkidle")
                page.wait_for_selector("h1", timeout=30_000)
                page.wait_for_timeout(3500)
                res = page.evaluate(CHECK_JS)
                fname = f"dashboard_{n}_{name}_{size_name}.png"
                page.screenshot(path=str(OUT / fname), full_page=False)
                res.update({"vista": n, "tamano": size_name, "archivo": f"evidencias/capturas/{fname}"})
                report["resultados"].append(res)
                print(f"  {fname}: {res}")
            ctx.close()
        browser.close()
    (OUT / "verificacion_visual.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    bad = [r for r in report["resultados"] if r["exceptions"] or r["kpi_overlaps"]]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
