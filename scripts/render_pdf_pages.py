"""Renderiza páginas de un PDF a PNG para revisión visual. Uso: python scripts/render_pdf_pages.py archivo.pdf carpeta [dpi]"""
import sys
from pathlib import Path

import pdfplumber

pdf, out = sys.argv[1], Path(sys.argv[2])
dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 60
out.mkdir(parents=True, exist_ok=True)
with pdfplumber.open(pdf) as d:
    for i, p in enumerate(d.pages, 1):
        p.to_image(resolution=dpi).save(out / f"p{i:02d}.png")
    print(f"{len(d.pages)} páginas")
