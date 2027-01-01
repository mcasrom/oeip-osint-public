#!/usr/bin/env python3
"""Genera la matriz de evidencia Eurostat + Eurobarómetro 106 + CIS (sin índice agregado)."""
from __future__ import annotations

import html
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
SOURCE = ROOT / "data" / "processed" / "matriz-evidencia-2027.json"
OUT = ROOT / "web" / "estudios" / "matriz-evidencia-2027.html"


def page(layout, pagehero) -> str:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    rows = "".join(
        "<tr>"
        f"<td><strong>{html.escape(r['tema'])}</strong></td>"
        f"<td>{r['eurostat']}</td>"
        f"<td>{r['eb106']}</td>"
        f"<td>{r['cis']}</td>"
        f"<td>{r['rezago']}</td>"
        "</tr>"
        for r in data["rows"]
    )
    body = pagehero(
        "Matriz de evidencia · corte 2027-01-01",
        "Vivienda, coste de vida, ciberseguridad e inmigración: tres capas, no un índice.",
        "Una tabla para comparar exposición estructural (Eurostat), encuadre comparado (Eurobarómetro 106) y agenda doméstica (CIS). Cada celda conserva fuente, pregunta, universo y fecha; los huecos se marcan como n/d. No se suman porcentajes ni se construye un índice agregado.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> Matriz de evidencia',
    ) + f'''
<section class="page-section" aria-label="Matriz de evidencia">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Matriz de evidencia · sin dataset propio</strong><span>Corte de referencia: 2027-01-01. Compara fuentes distintas sin convertir percepciones en precios ni empresas en población. Las celdas n/d no se rellenan.</span></div></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Tema</th><th>Exposición estructural · Eurostat</th><th>Encuadre comparado · Eurobarómetro 106</th><th>Agenda doméstica · CIS</th><th>Rezago al corte 2027-01-01</th></tr></thead><tbody>{rows}</tbody></table></div>
  <div class="note-box"><strong>Cómo leerla.</strong> No es un índice agregado ni una comparación causal. Cada columna responde a una pregunta distinta (precio/empresa, percepción comparada país-UE, saliencia doméstica) y tiene su propio campo. El rezago se muestra de forma aproximada respecto al corte de enero de 2027: los datos de 2023–2024 no son «de hoy»; los de CIS 3594 y EB106 son los más recientes. En ciberseguridad, Eurostat mide empresas y FL576 empleados; CIS 3594 mide preocupación por IA, no incidentes. En inmigración no se fuerza una serie Eurostat que no está incorporada.</div>
  <div class="note-box"><strong>Fuentes y enlaces.</strong> <a href="https://ec.europa.eu/eurostat/databrowser/view/prc_hpi_q/default/table?lang=en" target="_blank" rel="noopener">Eurostat prc_hpi_q</a> · <a href="https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_manr/default/table?lang=en" target="_blank" rel="noopener">Eurostat prc_hicp_manr</a> · <a href="https://ec.europa.eu/eurostat/databrowser/view/isoc_cisce_ra/default/table" target="_blank" rel="noopener">Eurostat isoc_cisce_ra</a> · <a href="https://ec.europa.eu/eurostat/databrowser/view/isoc_cisce_ic/default/table" target="_blank" rel="noopener">isoc_cisce_ic</a> · <a href="https://data.europa.eu/88u/dataset/s3683_106_2_std106_eng" target="_blank" rel="noopener">Eurobarómetro Estándar 106</a> · <a href="https://www.cis.es/documents/d/guest/es3594mar_A-pdf" target="_blank" rel="noopener">CIS 3594 (PDF)</a> · <a href="https://www.cis.es/es/estudios/barometro-de-vivienda-2026" target="_blank" rel="noopener">CIS 3532</a>.</div>
  <p class="source-line">Elaboración OEIP · v0.5.0 · corte 2027-01-01 · sin índice agregado. Esta matriz no sustituye a los expedientes de <a href="/estudios/vivienda-2026.html">Vivienda 2026</a>, <a href="/estudios/ciberseguridad-2026.html">Ciberseguridad 2026</a>, <a href="/estudios/cis-3587.html">CIS 3587</a> ni a la <a href="/estudios/inmigracion-coste-vida-2026.html">nota de coyuntura</a>.</p>
</section>
</main>'''
    return layout(
        "Matriz de evidencia: vivienda, coste de vida, ciberseguridad e inmigración",
        "Matriz comparativa OEIP con Eurostat, Eurobarómetro 106 y CIS 3594/3532: exposición estructural, encuadre comparado y agenda doméstica, con rezago temporal y sin índice agregado.",
        body,
        "/estudios.html",
        canonical="/estudios/matriz-evidencia-2027.html",
        date_published="2027-01-01",
        date_modified=data["updated"],
    )


def main() -> int:
    from build_web import layout, pagehero
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page(layout, pagehero), encoding="utf-8")
    print(OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
