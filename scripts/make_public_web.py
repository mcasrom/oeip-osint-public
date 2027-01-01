#!/usr/bin/env python3
"""Genera web_public a partir de web, sin datos ni estado privado."""
from __future__ import annotations
import shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "web"
OUT = ROOT / "web_public"
if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(SRC, OUT)
for internal in ("README.md",):
    (OUT / internal).unlink(missing_ok=True)
for path in OUT.rglob("*.html"):
    text = path.read_text(encoding="utf-8")
    text = text.replace("noindex,nofollow,noarchive", "index,follow,max-image-preview:large")
    text = text.replace("Privado · v0.5.0", "Público · v0.5.0")
    text = text.replace("Fase 0 · desarrollo editorial privado", "Fase 0 · investigación abierta")
    text = text.replace("Privado · no indexable", "Público · indexable")
    text = text.replace("No indexable · investigación en curso", "Investigación abierta")
    path.write_text(text, encoding="utf-8")
paths = ["", "estudios.html", "estudios/cis-3586.html", "estudios/cis-3587.html", "estudios/cis-3574.html", "estudios/confianza-seguridad.html", "estudios/tic-ia-2026.html", "estudios/epa-3t-2026.html", "estudios/vivienda-2026.html", "estudios/inmigracion-coste-vida-2026.html", "estudios/matriz-evidencia-2027.html", "estudios/eurobarometer-573.html", "recientes.html", "investigaciones.html", "fichas.html", "reproducibilidad.html", "evaluaciones.html", "casos/29n.html", "evaluaciones/metodologica-cis-3574.html", "evaluaciones/electoral-cis-3411-2023.html", "metodologia.html", "datos.html", "tarjetas.html", "cambios.html", "sobre.html", "glosario.html", "privacidad.html", "suscribirse.html"]
urls = "\n".join(f"  <url><loc>https://oeip.pruebapublica.com/{p}</loc></url>" for p in paths)
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls+'\n</urlset>\n', encoding="utf-8")
(OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: https://oeip.pruebapublica.com/sitemap.xml\n", encoding="utf-8")
print(f"public: {OUT} · {len(paths)} URLs")
