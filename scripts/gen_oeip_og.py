#!/usr/bin/env python3
"""Genera las tarjetas OG 1200x630 del micrositio OEIP.

Se renderizan con Chromium para conservar tipografía y composición. No usa
imágenes externas: todo el fondo y los gráficos son CSS.
"""
from __future__ import annotations

import html
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "assets" / "og"
CHROME = "/usr/bin/google-chrome"

CARDS = [
    {
        "slug": "oeip",
        "brand": "OEIP",
        "kicker": "Observatorio de Encuestas e Indicadores Públicos",
        "title": "Vivienda, encuestas",
        "title2": "e indicadores públicos.",
        "sub": "Siete análisis publicados. Datos verificables, método abierto y límites declarados.",
        "metric": "7",
        "metric_label": "análisis publicados",
        "footer": "CIS 3587 · CIS 3574 · CIS 3586 · TIC 2026 · EPA 3T 2026 · Vivienda · SP573",
        "tone": "amber",
    },
    {
        "slug": "cis-3587",
        "brand": "OEIP · CIS 3587",
        "kicker": "Barómetro de noviembre 2026",
        "title": "La vivienda lidera",
        "title2": "la agenda pública.",
        "sub": "33,3 % la menciona como primer problema; 59,5 % en el top 3. Calidad del empleo 23,9 %; paro 9,1 %. Percepción, no dato de acceso.",
        "metric": "59,5 %",
        "metric_label": "vivienda · top 3",
        "footer": "CIS 3587 · 8.034 entrevistas · 10–17 nov 2026",
        "tone": "amber",
    },
    {
        "slug": "vivienda-2026",
        "brand": "OEIP · INE",
        "kicker": "IPV · tercer trimestre de 2026",
        "title": "La vivienda sube.",
        "title2": "La renta no sigue el mismo ritmo.",
        "sub": "IPV 11,9 % anual; segunda mano 12,1 %. Precios, renta de los hogares y territorio, sin confundirlo con el alquiler.",
        "metric": "11,9 %",
        "metric_label": "IPV general anual",
        "footer": "INE IPV 3T 2026 · ECV 2025 · ETCL",
        "tone": "teal",
    },
    {
        "slug": "cis-3574",
        "brand": "OEIP · CIS 3574",
        "kicker": "Barómetro Sanitario 2026 · 2.ª oleada",
        "title": "La sanidad funciona.",
        "title2": "No siempre llega a tiempo.",
        "sub": "Valoración, listas de espera, acceso y IA con 2.644 entrevistas.",
        "metric": "52,7 %",
        "metric_label": "valoración positiva del sistema",
        "footer": "CIS · Sanidad · julio 2026",
        "tone": "amber",
    },
    {
        "slug": "cis-3586",
        "brand": "OEIP · CIS 3586",
        "kicker": "Tendencias sociales · contexto",
        "title": "La sociedad que viene.",
        "title2": "Confianza, empleo y tecnología.",
        "sub": "Qué piensa una muestra de 8.044 personas sobre instituciones, robots y futuro.",
        "metric": "8.044",
        "metric_label": "entrevistas",
        "footer": "CIS · contexto · 2026",
        "tone": "teal",
    },
    {
        "slug": "tic-2026",
        "brand": "OEIP · INE + CIS",
        "kicker": "TIC en los hogares 2026",
        "title": "Usar IA no es",
        "title2": "esperar robots.",
        "sub": "El 54,8 % ya usa IA generativa; el CIS 3586 mide otro miedo: empleo y automatización.",
        "metric": "54,8 %",
        "metric_label": "usó IA generativa",
        "footer": "INE TIC 2026 · CIS 3586",
        "tone": "amber",
    },
    {
        "slug": "epa-3t-2026",
        "brand": "OEIP · INE EPA",
        "kicker": "EPA · tercer trimestre de 2026",
        "title": "Más empleo.",
        "title2": "Más paro.",
        "sub": "La ocupación crece, pero la entrada al mercado supera la absorción.",
        "metric": "10,18 %",
        "metric_label": "tasa de paro",
        "footer": "EPA 3T 2026 · 27 oct 2026",
        "tone": "teal",
    },
]


def card_html(card: dict) -> str:
    tone = "#d99532" if card["tone"] == "amber" else "#6fb7a5"
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#123c46}}
body{{font-family:Lato,"DejaVu Sans",Arial,sans-serif;color:#f7f2e8}}
.card{{position:relative;width:1200px;height:630px;padding:54px 60px 46px;overflow:hidden}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(247,242,232,.055) 1px,transparent 1px),linear-gradient(90deg,rgba(247,242,232,.055) 1px,transparent 1px);background-size:46px 46px;mask-image:linear-gradient(180deg,transparent 0,#000 18%,#000 78%,transparent 100%)}}
.glow{{position:absolute;right:-180px;top:-200px;width:560px;height:560px;border-radius:50%;background:radial-gradient(circle,{tone}33 0,transparent 68%)}}
.brandrow{{position:relative;display:flex;align-items:center;gap:16px;font-size:15px;letter-spacing:.16em;text-transform:uppercase;color:#d7e2df}}
.mark{{width:38px;height:38px;border:1px solid #f7f2e8aa;border-radius:50%;display:grid;place-items:center;position:relative}}
.mark:before{{content:"";position:absolute;inset:8px;border:1px solid {tone};border-radius:50%}}
.mark:after{{content:"";width:7px;height:7px;border-radius:50%;background:{tone}}}
.kicker{{position:relative;margin:46px 0 14px;color:{tone};font-size:14px;letter-spacing:.13em;text-transform:uppercase;font-weight:700}}
.title{{position:relative;font-size:78px;line-height:.96;letter-spacing:-.045em;font-weight:900;color:#fffdf8;max-width:800px}}
.title span{{color:{tone}}}
.sub{{position:relative;margin-top:24px;max-width:710px;color:#cddbd8;font-size:22px;line-height:1.28}}
.right{{position:absolute;right:62px;bottom:110px;width:300px;border:1px solid #f7f2e82e;background:#0b2b33cc;padding:26px 24px}}
.metric{{font-size:64px;line-height:.9;letter-spacing:-.06em;font-weight:900;color:{tone}}}
.metric-label{{margin-top:10px;color:#cddbd8;font-size:14px;line-height:1.3;text-transform:uppercase;letter-spacing:.1em}}
.footer{{position:absolute;left:60px;right:60px;bottom:40px;border-top:1px solid #f7f2e833;padding-top:16px;display:flex;justify-content:space-between;gap:20px;color:#aebbb8;font-size:13px;letter-spacing:.04em}}
.footer b{{color:#f7f2e8;font-weight:700}}
</style></head><body><div class="card">
<div class="grid"></div><div class="glow"></div>
<div class="brandrow"><span class="mark"></span><span>{html.escape(card['brand'])}</span></div>
<div class="kicker">{html.escape(card['kicker'])}</div>
<div class="title">{html.escape(card['title'])}<br><span>{html.escape(card['title2'])}</span></div>
<div class="sub">{html.escape(card['sub'])}</div>
<div class="right"><div class="metric">{html.escape(card['metric'])}</div><div class="metric-label">{html.escape(card['metric_label'])}</div></div>
<div class="footer"><span>{html.escape(card['footer'])}</span><b>oeip.pruebapublica.com</b></div>
</div></body></html>'''


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for card in CARDS:
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as handle:
            handle.write(card_html(card))
            source = Path(handle.name)
        target = OUT / f"{card['slug']}.png"
        subprocess.run([
            CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--window-size=1200,630", f"--screenshot={target}", source.as_uri(),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
        source.unlink(missing_ok=True)
        print(target)


if __name__ == "__main__":
    main()
