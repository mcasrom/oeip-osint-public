#!/usr/bin/env python3
"""Expediente OEIP · Special Eurobarometer 573 (SP573), corrupción 2026.

Solo agregados oficiales. No se publican microdatos ni los PDF originales.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WEB = ROOT / "web"
BASE = "https://oeip.pruebapublica.com"
CANONICAL = "/estudios/eurobarometer-573.html"
SOURCE = "https://europa.eu/eurobarometer/surveys/detail/3693"
REPORT = "https://europa.eu/eurobarometer/api/deliverable/download/file?deliverableId=105813"
FACTSHEET_ES = "https://europa.eu/eurobarometer/api/deliverable/download/file?deliverableId=105782"
DOI = "10.2838/8867731"

ROWS = [
    ("SP573", "QC2", "Corrupción extendida", "España", 92, "%", 1017, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC2", "Corrupción extendida", "UE-27", 71, "%", 26494, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC12a.4", "Afectación personal", "España", 53, "%", 1017, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC12a.4", "Afectación personal", "UE-27", 30, "%", 26494, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC12a", "Corrupción en instituciones nacionales", "España", 90, "%", 1017, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC12a", "Corrupción en instituciones nacionales", "UE-27", 76, "%", 26494, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC12a", "Corrupción en instituciones locales o regionales", "España", 85, "%", 1017, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC12a", "Corrupción en instituciones locales o regionales", "UE-27", 74, "%", 26494, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC4", "Sobornos y abuso entre partidos políticos", "España", 75, "%", 1017, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
    ("SP573", "QC4", "Sobornos y abuso entre partidos políticos", "UE-27", 53, "%", 26494, "PESO UE27", "Eurobarómetro SP573, feb–mar 2026"),
]


def write_csv(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["estudio", "pregunta", "indicador", "categoria", "valor", "unidad", "base", "ponderacion", "procedencia"])
        writer.writerows(ROWS)


def page(layout, pagehero) -> str:
    kpis = [
        ("Corrupción extendida", "92 %", "71 %", "percepción ciudadana"),
        ("Afectación personal", "53 %", "30 %", "experiencia declarada"),
        ("Instituciones nacionales", "90 %", "76 %", "corrupción percibida"),
        ("Instituciones locales", "85 %", "74 %", "corrupción percibida"),
    ]
    cards = "".join(
        f'<div class="kpi"><span class="kpi-label">{esc(label)}</span><strong>{esc(es)}</strong><span class="kpi-note">España · UE-27 {esc(ue)} · {esc(note)}</span></div>'
        for label, es, ue, note in kpis
    )
    table = "".join(
        f'<tr><td>{esc(ind)}</td><td class="num">{es} %</td><td class="num">{ue} %</td><td class="num">{es - ue:+d} pp</td><td>{esc(q)}</td></tr>'
        for ind, es, ue, q in [
            ("Corrupción extendida", 92, 71, "QC2"),
            ("Afectación personal", 53, 30, "QC12a.4"),
            ("Corrupción en instituciones nacionales", 90, 76, "QC12a"),
            ("Corrupción en instituciones locales/regionales", 85, 74, "QC12a"),
            ("Sobornos entre partidos políticos", 75, 53, "QC4"),
        ]
    )
    body = pagehero(
        "Estudio · Eurobarómetro SP573",
        "Corrupción percibida y sufrida: España frente a la UE.",
        "El 92 % de los españoles cree que la corrupción está extendida, frente al 71 % de la UE-27. El 53 % se siente personalmente afectado, frente al 30 % europeo. Son dos capas distintas: percepción y experiencia declarada.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> Eurobarómetro 573',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Análisis de opinión · no evaluación electoral</strong><span>Datos agregados del Eurobarómetro SP573 (Comisión Europea). No se comparan con el CIS, con el CPI ni con delitos registrados.</span></div></div>
  <div class="kpi-grid">{cards}</div>
  <div class="study-actions">
    <a class="btn primary" href="/data/v1/eurobarometer-573-2026.csv" download>Descargar datos (CSV)</a>
    <a class="btn ghost" href="/datos.html">Ver datos y método</a>
    <a class="btn ghost" href="{SOURCE}" target="_blank" rel="noopener">Ficha oficial ↗</a>
    <span class="next"><a href="/fichas.html">Ficha técnica</a> · <a href="/reproducibilidad.html">Cómo se obtuvo</a></span>
  </div>
  <details><summary>Citar</summary><p>Castillo, M. (2026). «Eurobarómetro 573: corrupción percibida y sufrida en España y la UE». OEIP. {BASE}{CANONICAL} · Fuente: Comisión Europea, Special Eurobarometer SP573 (2026), DOI {DOI}.</p></details>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · España y UE</p><h2>Mucha percepción, menos experiencia declarada.</h2></div><p class="lede">Porcentajes ponderados. La diferencia es descriptiva; no implica causalidad ni una medida única de corrupción.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Indicador</th><th class="num">España</th><th class="num">UE-27</th><th class="num">Diferencia</th><th>Pregunta</th></tr></thead>
    <tbody>{table}</tbody>
  </table></div>
  <p class="source-line">Fuente: Comisión Europea, <a href="{SOURCE}" target="_blank" rel="noopener">Special Eurobarometer SP573</a> (feb–mar 2026; publicación junio 2026). España: 1.017 entrevistas. UE-27: 26.494. Entrevistas presenciales y CAVI en algunos países; población de 15 años y más; media UE ponderada.</p>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Qué mide</h3><p class="small">Percepción de extensión de la corrupción, afectación personal declarada y percepción de corrupción en instituciones y partidos. Son opiniones, no expedientes ni condenas.</p></div>
    <div class="panel"><h3>Qué no mide</h3><p class="small">No mide corrupción real, no cuenta delitos, no sustituye al CPI y no permite comparar España con el CIS 3574/3586: universos, campos, modos y preguntas son distintos.</p></div>
    <div class="panel"><h3>Muestra</h3><p class="small">1.017 entrevistas en España; 26.494 en la UE-27. Entrevistas presenciales y CAVI en algunos países. La ficha no publica el error muestral de cada país en esta página; no se inventa.</p></div>
    <div class="panel"><h3>Lectura</h3><p class="small">La brecha entre percepción y experiencia es el dato más útil. Puede reflejar tanto corrupción no detectada como una conversación pública muy centrada en casos de alto nivel; la encuesta no resuelve esa disyuntiva.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · Fuente y límites</p><h2>Un dato oficial, tres capas que no se mezclan.</h2></div></div>
  <div class="note-box"><strong>Fuente primaria.</strong> <a href="{SOURCE}" target="_blank" rel="noopener">Ficha oficial SP573</a> · <a href="{FACTSHEET_ES}" target="_blank" rel="noopener">Factsheet España (ES/EN)</a> · <a href="{REPORT}" target="_blank" rel="noopener">Informe EN</a> · DOI <code>{DOI}</code>. Los PDF originales no se redistribuyen; se conservan fuera de la web con su hash.</div>
</section>
</main>'''
    return layout("Eurobarómetro 573 · corrupción percibida y sufrida", "Análisis agregado del Eurobarómetro SP573: percepción, afectación personal e instituciones en España y la UE-27. No es una evaluación electoral.", body, "/estudios.html", canonical=CANONICAL, og_image="/assets/og/eurobarometer-573.jpg")


def esc(value: object) -> str:
    import html
    return html.escape(str(value), quote=True)
