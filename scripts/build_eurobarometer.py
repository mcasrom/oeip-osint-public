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
    """Publica la matriz agregada extraída; no microdatos."""
    matrix = ROOT / "data" / "processed" / "sp573-matriz.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with matrix.open(encoding="utf-8", newline="") as src, path.open("w", encoding="utf-8", newline="") as dst:
        reader = csv.DictReader(src)
        fields = ["id", "pregunta", "indicador", "bloque", "categoria", "espana_2026", "ue27_2026", "espana_2025", "ue27_2025", "diferencia_es_ue", "fuente_pagina", "estado", "nota"]
        writer = csv.DictWriter(dst, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in reader:
            writer.writerow({field: row.get(field, "") for field in fields})
    for name in ("sp573-paises-qc2.csv", "sp573-paises-dimensiones.csv", "sp573-validacion-externa.csv", "trazabilidad-sp573.csv"):
        src = ROOT / "data" / "processed" / name
        (path.parent / name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")


def country_rows() -> list[dict[str, str]]:
    ranking = ROOT / "data" / "processed" / "sp573-paises-qc2.csv"
    with ranking.open(encoding="utf-8", newline="") as fh:
        return [r for r in csv.DictReader(fh) if r["codigo"] != "EU27"]


def dimension_rows() -> list[dict[str, str]]:
    src = ROOT / "data" / "processed" / "sp573-paises-dimensiones.csv"
    with src.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def page(layout, pagehero) -> str:
    kpis = [
        ("Corrupción extendida", "92 %", "71 %", "percepción ciudadana"),
        ("Afectación personal", "53 %", "30 %", "se siente afectado"),
        ("Experiencia reciente", "4 %", "5 %", "experimentado o presenciado · 12 meses"),
        ("Instituciones nacionales", "90 %", "76 %", "corrupción percibida"),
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
            ("Experiencia o testimonio reciente", 4, 5, "QC9a"),
            ("Corrupción en instituciones nacionales", 90, 76, "QC12a"),
            ("Corrupción en instituciones locales/regionales", 85, 74, "QC12a"),
            ("Sobornos entre partidos políticos", 75, 53, "QC4"),
        ]
    )
    countries = sorted(country_rows(), key=lambda r: int(r["rank_2026"]))
    top = countries[:5]
    spain = next(r for r in countries if r["codigo"] == "ES")
    bottom = countries[-5:]
    def rankrow(r: dict[str, str], kind: str = "") -> str:
        diff = int(r["diff_2025"])
        return (
            f'<tr class="{kind}"><td class="num">{esc(r["rank_2026"])}</td>'
            f'<td>{esc(r["pais"])}</td><td class="num">{esc(r["qc2_2026"])} %</td>'
            f'<td class="num">{diff:+d} pp</td><td class="num">{esc(r["qc2_2025"])} %</td></tr>'
        )
    rank_table = "".join(rankrow(r, "is-current" if r["codigo"] == "ES" else "") for r in top)
    if spain not in top:
        rank_table += rankrow(spain, "is-current")
    rank_table += '<tr class="rank-gap"><td colspan="5">…</td></tr>'
    rank_table += "".join(rankrow(r) for r in bottom)
    dims = {r["codigo"]: r for r in dimension_rows()}
    es = dims["ES"]
    ue = dims["EU27"]
    max_country = {}
    for key in ("qc12a4", "qc12a1", "qc12a2", "qc4p", "qc1t_unacc", "qc8j"):
        max_country[key] = max((r for r in dims.values() if r["codigo"] != "EU27"), key=lambda r: int(r[f"{key}_2026"]))["pais"]
    def dimrow(label: str, key: str, rank_key: str) -> str:
        diff = int(es[f"{key}_diff"])
        diff_label = f"{diff:+d}" if diff else "0"
        return (
            f'<tr><td>{esc(label)}</td><td class="num">{esc(es[f"{key}_2026"])} %</td>'
            f'<td class="num">{esc(ue[f"{key}_2026"])} %</td><td class="num">{esc(es[rank_key])}/27</td>'
            f'<td class="num">{diff_label} pp</td><td>{esc(max_country[key])}</td></tr>'
        )
    dim_table = ''.join([
        dimrow("Afectación personal", "qc12a4", "qc12a4_rank"),
        dimrow("Instituciones locales", "qc12a1", "qc12a1_rank"),
        dimrow("Instituciones nacionales", "qc12a2", "qc12a2_rank"),
        dimrow("Partidos políticos", "qc4p", "qc4p_rank"),
        dimrow("Tolerancia (inaceptable)", "qc1t_unacc", "qc1t_unacc_rank"),
        dimrow("Confianza en la justicia", "qc8j", "qc8j_rank"),
    ])
    scatter = scatter_svg()
    paired = paired_bars_svg()
    denuncia = denuncia_svg()
    delta = delta_svg()
    politica = politica_svg()
    politica_table = "".join(
        f'<tr><td>{esc(r["label_corto"])}</td><td class="num">{r["espana_2026"]} %</td>'
        f'<td class="num">{r["ue27_2026"]} %</td><td class="num">{int(r["diferencia_es_ue"]):+d} pp</td>'
        f'<td class="num">{r["espana_2025"]} %</td><td class="num">{r["ue27_2025"]} %</td></tr>'
        for r in politica_rows()
    )
    body = pagehero(
        "Estudio · Eurobarómetro SP573",
        "Corrupción en España: percepción, afectación y experiencia.",
        "El 92 % cree que la corrupción está extendida (UE-27: 71 %). El 53 % se siente personalmente afectado (30 %). Solo el 4 % declara haberla experimentado o presenciado en los últimos 12 meses (5 %). Son tres preguntas distintas: no se suman ni miden lo mismo.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> Eurobarómetro 573',
    ) + f'''
<section class="page-section">
  <div class="note-box" style="margin-top:0"><strong>Versión de trabajo · reconstrucción en curso.</strong> Esta ficha resume seis indicadores y seis rankings de país del SP573. No es el estudio completo: la matriz de <strong>30 indicadores</strong> ya está extraída; el análisis por dimensiones está en curso y ya hay cinco visualizaciones publicadas; el resto se incorporará en esta misma URL.</div>
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Ficha preliminar · no evaluación electoral</strong><span>Datos agregados del Eurobarómetro SP573 (Comisión Europea). No se comparan con el CIS, con el CPI ni con delitos registrados.</span></div></div>
  <div class="kpi-grid">{cards}</div>
  <div class="note-box"><strong>53 % no es 4 %.</strong> El 53 % se siente personalmente afectado por la corrupción en su vida diaria; el 4 % declara haber experimentado o presenciado un caso en los últimos doce meses. Son preguntas distintas y no hay contradicción: la afectación puede incluir preocupación, conversación pública o percepción de riesgo sin experiencia directa.</div>
  <div class="study-actions">
    <a class="btn primary" href="/data/v1/eurobarometer-573-2026.csv" download>Descargar datos (CSV)</a>
    <a class="btn ghost" href="/datos.html">Ver datos y método</a>
    <a class="btn ghost" href="{SOURCE}" target="_blank" rel="noopener">Ficha oficial ↗</a>
    <span class="next"><a href="/fichas.html">Ficha técnica</a> · <a href="/reproducibilidad.html">Cómo se obtuvo</a></span>
  </div>
  <details><summary>Citar</summary><p>Castillo, M. (2026). «Corrupción en España: percepción, afectación y experiencia. Eurobarómetro SP573». OEIP. {BASE}{CANONICAL} · Fuente: Comisión Europea, Special Eurobarometer SP573 (2026), DOI {DOI}.</p></details>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · España y UE</p><h2>Tres preguntas, tres cifras, ninguna suma.</h2></div><p class="lede">Percepción, afectación subjetiva y experiencia reciente no son la misma cosa. Las tres se publican por separado; la diferencia entre ellas es descriptiva y no implica causalidad.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Indicador</th><th class="num">España</th><th class="num">UE-27</th><th class="num">Diferencia</th><th>Pregunta</th></tr></thead>
    <tbody>{table}</tbody>
  </table></div>
  <p class="source-line">Fuente: Comisión Europea, <a href="{SOURCE}" target="_blank" rel="noopener">Special Eurobarometer 573</a> (feb–mar 2026; publicación junio 2026). España: 1.017 entrevistas. UE-27: 26.494. Entrevistas presenciales y CAVI en algunos países; población de 15 años y más; media UE ponderada.</p>
  <div class="viz">{scatter}<div class="viz-caption">Cada punto es un país. El eje horizontal mide la percepción de corrupción extendida; el vertical, la afectación personal declarada. La cruz discontinua marca la media UE-27 (71 % / 30 %). España se sitúa en el extremo alto de ambos ejes; la relación es descriptiva y no implica causalidad.</div></div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · España en los 27</p><h2>Cuarta percepción más alta de la UE.</h2></div><p class="lede">Solo Grecia (99 %), Chipre (95 %) y Portugal (94 %) superan a España (92 %) en la percepción de que la corrupción está extendida. Finlandia y Dinamarca marcan el extremo bajo (25 %).</p></div>
  <div class="table-wrap"><table class="data-table ranking-table">
    <thead><tr><th class="num">Puesto</th><th>País</th><th class="num">2026</th><th class="num">Δ 2025</th><th class="num">2025</th></tr></thead>
    <tbody>{rank_table}</tbody>
  </table></div>
  <p class="source-line">Ranking completo de 27 países en <a href="/data/v1/sp573-paises-qc2.csv" download>CSV</a>. Pregunta QC2, «corrupción bastante o muy extendida». Δ = 2026 − 2025; los valores de 2025 se derivan de la variación publicada en el anexo. España sube 3 pp (89 → 92). Los empates comparten puesto (Estonia y Suecia, 23.º; Dinamarca y Finlandia, 26.º).</p>
  <div class="two-col">
    <div class="panel"><h3>Lo que cambia</h3><p class="small">La media UE sube 2 pp (69 → 71). Bélgica (+10) y Francia (+9) registran las subidas mayores; Hungría (−5), Croacia (−4), Luxemburgo (−4) y Rumanía (−4), las bajadas mayores. Son cambios de opinión, no de corrupción observada.</p></div>
    <div class="panel"><h3>Lectura</h3><p class="small">España ya estaba en el grupo alto en 2025; el ascenso de 3 pp la mantiene cuarta. España supera en 21 pp la media europea; también supera a Francia en 15 pp y a Alemania en 34 pp.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Qué mide</h3><p class="small">Percepción de extensión de la corrupción, afectación personal declarada, experiencia o testimonio reciente y percepción de corrupción en instituciones y partidos. Son opiniones, no expedientes ni condenas.</p></div>
    <div class="panel"><h3>Qué no mide</h3><p class="small">No mide corrupción real, no cuenta delitos, no sustituye al CPI y no permite comparar España con el CIS 3574/3586: universos, campos, modos y preguntas son distintos.</p></div>
    <div class="panel"><h3>Muestra</h3><p class="small">1.017 entrevistas en España; 26.494 en la UE-27. Entrevistas presenciales y CAVI en algunos países. La ficha no publica el error muestral de cada país en esta página; no se inventa.</p></div>
    <div class="panel"><h3>Lectura</h3><p class="small">La brecha entre percepción y experiencia es el dato más útil. Puede reflejar tanto corrupción no detectada como una conversación pública muy centrada en casos de alto nivel; la encuesta no resuelve esa disyuntiva.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Afectación, instituciones y confianza</p><h2>Seis indicadores de país, puestos distintos.</h2></div><p class="lede">España es sexta en afectación personal, sexta en instituciones locales, segunda en instituciones nacionales, segunda en partidos, segunda en rechazo de la corrupción y quinta en confianza en la justicia. No es una escala única: cada fila mide una cosa.</p></div>
  <div class="viz">{paired}<div class="viz-caption">España frente a la UE-27 en los seis indicadores. Ámbar: España; petróleo: UE-27. La tolerancia se muestra como porcentaje que considera inaceptable dar dinero, regalos o favores; la confianza, como porcentaje que confiaría en la justicia para denunciar.</div></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Indicador</th><th class="num">España 2026</th><th class="num">UE-27</th><th class="num">Puesto</th><th class="num">Δ 2025</th><th>Máximo</th></tr></thead>
    <tbody>{dim_table}</tbody>
  </table></div>
  <h3 style="margin-top:26px">Cambio 2025 → 2026</h3>
  <div class="viz">{delta}<div class="viz-caption">Cambio en puntos porcentuales. Ámbar: España; petróleo: UE-27. No es una escala de mejora: en tolerancia, bajar significa menos rechazo; en confianza, bajar significa menos confianza. La comparación es descriptiva.</div></div>
  <p class="source-line">Ranking completo en <a href="/data/v1/sp573-paises-dimensiones.csv" download>CSV</a>. Afectación personal: QC12a.4 («totalmente + tiende a estar de acuerdo»). Instituciones: QC12a.1 local/regional y QC12a.2 nacional («totalmente + tiende a estar de acuerdo» con que hay corrupción). Puestos con empates: local, España e Italia comparten el 6.º; nacional, España y Portugal comparten el 2.º. En partidos España es 2.ª (75 %, Grecia 78 %); en tolerancia, 2.ª en «inaceptable» (77 %, Portugal 81 %); en confianza en la justicia, 5.ª (33 %, Suecia 63 %). Tolerancia: QC1T, porcentaje que considera inaceptable dar dinero, regalos o favores; confianza: QC8, confianza en la justicia para denunciar. Δ = 2026 − 2025; 2025 derivado de la variación publicada.</p>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">04 · Política y economía</p><h2>La corrupción como problema de funcionamiento.</h2></div><p class="lede">Cuatro percepciones sobre cómo se relacionan política, empresas y control. No miden captura institucional ni casos probados; miden lo que los entrevistados creen que ocurre.</p></div>
  <div class="viz">{politica}<div class="viz-caption">Barras emparejadas. Ámbar: España; petróleo: UE-27. Afirmaciones QC12a.12 a QC12a.15: relaciones empresas-política, impunidad de altos cargos, favoritismo/competencia y necesidad de conexiones.</div></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Indicador</th><th class="num">España 2026</th><th class="num">UE-27</th><th class="num">Diferencia</th><th class="num">España 2025</th><th class="num">UE-27 2025</th></tr></thead>
    <tbody>{politica_table}</tbody>
  </table></div>
  <div class="two-col">
    <div class="panel"><h3>Lo que destaca</h3><p class="small">El 83 % ve riesgo en las relaciones demasiado estrechas entre empresas y política (+4 pp sobre la UE-27). El 78 % cree que los casos de alto nivel no se persiguen suficientemente (+9 pp) y que el favoritismo obstaculiza la competencia (+11 pp).</p></div>
    <div class="panel"><h3>Límite</h3><p class="small">Son opiniones sobre el entorno, no una prueba de captura, financiación irregular o impunidad. La única forma de prosperar con conexiones se queda en el 54 %, igual que la media europea.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">05 · Denunciar</p><h2>El coste de denunciar no es el mismo.</h2></div><p class="lede">La barrera más citada en España es demostrar los hechos (36 %), pero queda 8 pp por debajo de la UE-27 (44 %). España destaca en miedo a problemas con la policía (25 % vs 20 %) y en «no merece la pena» (24 % vs 18 %). La menor es «nadie quiere traicionar» (8 % vs 19 %).</p></div>
  <div class="viz">{denuncia}<div class="viz-caption">Pregunta QC11, respuesta múltiple: porcentaje que considera cada motivo entre los más importantes para no denunciar. Punto ámbar: España; punto petróleo: UE-27. La línea no es una escala de gravedad: cada barrera es independiente y las respuestas no suman 100 %.</div></div>
  <div class="two-col">
    <div class="panel"><h3>Lo que más pesa</h3><p class="small">Demostrar los hechos (36 %), la falta de protección (32 %) y la impunidad percibida (32 %) concentran las respuestas en España. La UE-27 prioriza más la dificultad de prueba (44 %).</p></div>
    <div class="panel"><h3>Lo que menos</h3><p class="small">Solo el 8 % cita «nadie quiere traicionar», 11 pp menos que la UE-27. El miedo a problemas con la policía o las autoridades sube 5 pp respecto a 2025 y queda 5 pp por encima de la UE-27.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">06 · Reconstrucción en curso</p><h2>Treinta indicadores, cuatro dimensiones y una pregunta.</h2></div><p class="lede">La matriz de extracción ya cubre percepción, experiencia, instituciones, política y economía, tolerancia, denuncia y confianza. La página publicará el análisis completo cuando esté validado.</p></div>
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Matriz 30/30 · contraste con la fuente oficial</strong><span>30 filas cotejadas contra factsheet y anexo; 1 incidencia corregida (QC8: agencia anticorrupción y Defensor del Pueblo estaban invertidos). Es un contraste documental, no una auditoría independiente.</span></div></div>
  <div class="two-col">
    <div class="panel"><h3>Ya extraído</h3><ul class="small"><li>Percepción y evolución (QC2).</li><li>Afectación personal, experiencia y conocimiento indirecto.</li><li>Instituciones y partidos (QC4, QC12a).</li><li>Política y economía (QC12a).</li><li>Tolerancia (QC1T).</li><li>Denuncia (QC11).</li><li>Confianza institucional (QC8).</li></ul></div>
    <div class="panel"><h3>Pendiente</h3><ul class="small"><li>Validación externa pregunta por pregunta contra el informe.</li><li>Comparación 2025–2026 por país y por dimensión.</li><li>Análisis por dimensiones y redacción.</li><li>Diez visualizaciones propias.</li><li>Sustitución de la ficha por el estudio completo.</li></ul></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">07 · Fuente y límites</p><h2>Un dato oficial, tres capas que no se mezclan.</h2></div></div>
  <div class="note-box"><strong>Fuente primaria.</strong> <a href="{SOURCE}" target="_blank" rel="noopener">Ficha oficial SP573</a> · <a href="{FACTSHEET_ES}" target="_blank" rel="noopener">Factsheet España (ES/EN)</a> · <a href="{REPORT}" target="_blank" rel="noopener">Informe EN</a> · DOI <code>{DOI}</code>. Los PDF originales no se redistribuyen; se conservan fuera de la web con su hash.</div>
  <p class="source-line"><strong>Contraste externo:</strong> <a href="/data/v1/sp573-validacion-externa.csv" download>CSV de validación</a> · <a href="/data/v1/trazabilidad-sp573.csv" download>registro de trazabilidad</a> · 30/30 filas cotejadas; 1 incidencia corregida. No es una auditoría independiente ni una réplica con microdatos.</p>
</section>
</main>'''
    return layout("Corrupción en España: percepción, afectación y experiencia", "Tres capas del Eurobarómetro SP573: corrupción percibida (92 %), afectación personal (53 %) y experiencia o testimonio reciente (4 %) en España, frente a la UE-27. No es una evaluación electoral.", body, "/estudios.html", canonical=CANONICAL, og_image="/assets/og/eurobarometer-573.jpg", date_published="2026-12-10", date_modified="2026-12-10")


def esc(value: object) -> str:
    import html
    return html.escape(str(value), quote=True)


def _fmt_int(value: object) -> str:
    return f"{int(value)}"


def scatter_svg() -> str:
    """Mapa de países: percepción (QC2) frente a afectación personal (QC12a.4)."""
    qc2 = {r["codigo"]: r for r in country_rows()}
    dims = {r["codigo"]: r for r in dimension_rows()}
    width, height = 780, 470
    left, right, top, bottom = 58, 104, 54, 54
    plot_w, plot_h = width - left - right, height - top - bottom
    def x(v: float) -> float:
        return left + plot_w * v / 100
    def y(v: float) -> float:
        return top + plot_h * (1 - v / 80)
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="scatter-title scatter-desc">',
        '<title id="scatter-title">Percepción de corrupción y afectación personal por país, 2026</title>',
        '<desc id="scatter-desc">Cada punto es un país. El eje horizontal mide el porcentaje que cree que la corrupción está extendida; el vertical, el porcentaje que se siente personalmente afectado. España está en el extremo alto de ambos ejes. La cruz discontinua marca la media UE-27.</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g font-family="Inter,system-ui,sans-serif">',
    ]
    for tick in (0, 20, 40, 60, 80, 100):
        xx = x(tick)
        parts.append(f'<line x1="{xx:.1f}" y1="{top}" x2="{xx:.1f}" y2="{height-bottom}" stroke="#e7dfd1" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{height-bottom+18}" text-anchor="middle" font-size="10" fill="#69777a">{tick} %</text>')
    for tick in (0, 20, 40, 60, 80):
        yy = y(tick)
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="#e7dfd1" stroke-width="1"/>')
        parts.append(f'<text x="{left-9}" y="{yy+3:.1f}" text-anchor="end" font-size="10" fill="#69777a">{tick} %</text>')
    # EU reference
    eu_x, eu_y = x(71), y(30)
    parts.append(f'<line x1="{eu_x:.1f}" y1="{top}" x2="{eu_x:.1f}" y2="{height-bottom}" stroke="#123c46" stroke-width="1" stroke-dasharray="4 4" opacity=".35"/>')
    parts.append(f'<line x1="{left}" y1="{eu_y:.1f}" x2="{width-right}" y2="{eu_y:.1f}" stroke="#123c46" stroke-width="1" stroke-dasharray="4 4" opacity=".35"/>')
    parts.append(f'<text x="{eu_x+5:.1f}" y="{top+14}" font-size="9" fill="#69777a">UE-27: 71 %</text>')
    parts.append(f'<text x="{left+4}" y="{eu_y-6:.1f}" font-size="9" fill="#69777a">UE-27: 30 %</text>')
    label_offsets = {
        "ES": (10, -10), "EL": (7, -7), "CY": (-18, 16), "PT": (-25, -7),
        "FI": (9, 3), "DK": (9, 12), "RO": (-25, 4), "MT": (-18, 16),
    }
    for code, row in sorted(qc2.items(), key=lambda item: int(item[1]["qc2_2026"])):
        if code not in dims:
            continue
        xx, yy = x(int(row["qc2_2026"])), y(int(dims[code]["qc12a4_2026"]))
        is_spain = code == "ES"
        parts.append(
            f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="{7 if is_spain else 4.2}" '
            f'fill="{"#d99532" if is_spain else "#123c46"}" stroke="#fffdf8" stroke-width="1.5">'
            f'<title>{esc(row["pais"])}: {row["qc2_2026"]} % percepción; {dims[code]["qc12a4_2026"]} % afectación</title></circle>'
        )
        if code in label_offsets:
            dx, dy = label_offsets[code]
            parts.append(
                f'<text x="{xx+dx:.1f}" y="{yy+dy:.1f}" font-size="9.5" font-weight="{"800" if is_spain else "600"}" '
                f'fill="{"#8a5a12" if is_spain else "#1e292d"}">{esc(row["pais"])}</text>'
            )
    # EU marker
    parts.append(f'<path d="M {eu_x:.1f} {eu_y-5:.1f} L {eu_x+5:.1f} {eu_y:.1f} L {eu_x:.1f} {eu_y+5:.1f} L {eu_x-5:.1f} {eu_y:.1f} Z" fill="#fffdf8" stroke="#123c46" stroke-width="1.5"/>')
    parts.append(f'<text x="{eu_x+10:.1f}" y="{eu_y+3:.1f}" font-size="9" fill="#123c46">UE-27</text>')
    parts.append(f'<text x="{left}" y="20" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">AFECTACIÓN PERSONAL ↗</text>')
    parts.append(f'<text x="{width-right}" y="{height-12}" text-anchor="end" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">PERCEPCIÓN DE CORRUPCIÓN →</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def paired_bars_svg() -> str:
    """Barras emparejadas España/UE para los seis indicadores de país."""
    dims = {r["codigo"]: r for r in dimension_rows()}
    es, ue = dims["ES"], dims["EU27"]
    rows = [
        ("Afectación personal", "qc12a4"),
        ("Instituciones locales", "qc12a1"),
        ("Instituciones nacionales", "qc12a2"),
        ("Partidos políticos", "qc4p"),
        ("Tolerancia: inaceptable", "qc1t_unacc"),
        ("Confianza en la justicia", "qc8j"),
    ]
    width, height = 780, 430
    left, right, top, row_h = 218, 78, 44, 54
    bar_w = width - left - right
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="paired-title paired-desc">',
        '<title id="paired-title">España y UE-27 en seis indicadores del Eurobarómetro 573</title>',
        '<desc id="paired-desc">Barras emparejadas. La barra ámbar es España; la barra petróleo, la media UE-27. Cada fila usa la misma escala de 0 a 100.</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g font-family="Inter,system-ui,sans-serif">',
        '<rect x="480" y="14" width="9" height="9" fill="#d99532"/><text x="494" y="22" font-size="9" fill="#69777a">España</text>',
        '<rect x="550" y="14" width="9" height="9" fill="#123c46"/><text x="564" y="22" font-size="9" fill="#69777a">UE-27</text>',
    ]
    for i, (label, key) in enumerate(rows):
        y0 = top + i * row_h
        es_v, ue_v = int(es[f"{key}_2026"]), int(ue[f"{key}_2026"])
        parts.append(f'<text x="4" y="{y0+25}" font-size="11.5" fill="#1e292d">{esc(label)}</text>')
        parts.append(f'<rect x="{left}" y="{y0+10}" width="{bar_w}" height="26" rx="3" fill="#f1eadf"/>')
        parts.append(f'<rect x="{left}" y="{y0+12}" width="{bar_w*es_v/100:.1f}" height="9" rx="4" fill="#d99532"/>')
        parts.append(f'<rect x="{left}" y="{y0+24}" width="{bar_w*ue_v/100:.1f}" height="9" rx="4" fill="#123c46"/>')
        parts.append(f'<text x="{left+bar_w+8}" y="{y0+18}" font-size="10.5" font-weight="800" fill="#8a5a12">{es_v} %</text>')
        parts.append(f'<text x="{left+bar_w+8}" y="{y0+31}" font-size="9.5" fill="#69777a">{ue_v} %</text>')
    parts.append(f'<text x="{left}" y="{height-10}" font-size="9" fill="#69777a">0 %</text>')
    parts.append(f'<text x="{left+bar_w}" y="{height-10}" text-anchor="end" font-size="9" fill="#69777a">100 %</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def denuncia_svg() -> str:
    """Dumbbell de barreras para denunciar, España frente a UE-27."""
    labels = {
        "SP573-16": "Difícil demostrar los hechos",
        "SP573-17": "Falta de protección",
        "SP573-18": "No se castiga a los responsables",
        "SP573-19": "No sabe dónde denunciar",
        "SP573-20": "Miedo a problemas con la policía",
        "SP573-21": "Todos lo saben y nadie denuncia",
        "SP573-22": "Nadie quiere traicionar",
        "SP573-23": "No merece la pena el esfuerzo",
    }
    with (ROOT / "data" / "processed" / "sp573-matriz.csv").open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["id"] in labels]
    rows.sort(key=lambda r: int(r["espana_2026"]), reverse=True)
    width, height = 780, 500
    left, right, top, row_h = 230, 118, 54, 47
    plot_w = width - left - right
    def x(v: float) -> float:
        return left + plot_w * v / 50
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="denuncia-title denuncia-desc">',
        '<title id="denuncia-title">Barreras para denunciar corrupción, España y UE-27, 2026</title>',
        '<desc id="denuncia-desc">Gráfico de puntos y líneas. Para cada barrera, el punto petróleo es la UE-27 y el punto ámbar España. La línea muestra la distancia entre ambos. España destaca en miedo a problemas con la policía y en «no merece la pena»; está por debajo en «nadie quiere traicionar».</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g font-family="Inter,system-ui,sans-serif">',
        '<rect x="630" y="14" width="9" height="9" fill="#d99532"/><text x="644" y="22" font-size="9" fill="#69777a">España</text>',
        '<rect x="694" y="14" width="9" height="9" fill="#123c46"/><text x="708" y="22" font-size="9" fill="#69777a">UE-27</text>',
    ]
    for tick in range(0, 51, 10):
        xx = x(tick)
        parts.append(f'<line x1="{xx:.1f}" y1="{top-5}" x2="{xx:.1f}" y2="{height-42}" stroke="#e7dfd1" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{height-25}" text-anchor="middle" font-size="9" fill="#69777a">{tick} %</text>')
    for i, row in enumerate(rows):
        y = top + i * row_h
        es_v, ue_v = int(row["espana_2026"]), int(row["ue27_2026"])
        parts.append(f'<text x="4" y="{y+4}" font-size="10.5" fill="#1e292d">{esc(labels[row["id"]])}</text>')
        parts.append(f'<line x1="{x(ue_v):.1f}" y1="{y:.1f}" x2="{x(es_v):.1f}" y2="{y:.1f}" stroke="#c9bfae" stroke-width="2"/>')
        parts.append(f'<circle cx="{x(ue_v):.1f}" cy="{y:.1f}" r="4" fill="#123c46"><title>UE-27: {ue_v} %</title></circle>')
        parts.append(f'<circle cx="{x(es_v):.1f}" cy="{y:.1f}" r="5.5" fill="#d99532" stroke="#fffdf8" stroke-width="1"><title>España: {es_v} %</title></circle>')
        parts.append(f'<text x="{width-right+8}" y="{y+4}" font-size="10.5" font-weight="800" fill="#8a5a12">{es_v} %</text>')
        parts.append(f'<text x="{width-right+52}" y="{y+4}" font-size="10" fill="#69777a">{ue_v} %</text>')
    parts.append(f'<text x="{left}" y="20" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">BARRERAS PARA DENUNCIAR</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def delta_svg() -> str:
    """Cambio 2025→2026 por indicador, España y UE-27, en puntos porcentuales."""
    dims = {r["codigo"]: r for r in dimension_rows()}
    es, ue = dims["ES"], dims["EU27"]
    rows = [
        ("Afectación personal", "qc12a4"),
        ("Instituciones locales", "qc12a1"),
        ("Instituciones nacionales", "qc12a2"),
        ("Partidos políticos", "qc4p"),
        ("Tolerancia: inaceptable", "qc1t_unacc"),
        ("Confianza en la justicia", "qc8j"),
    ]
    width, height = 780, 430
    left, right, top, row_h = 218, 150, 52, 56
    plot_w = width - left - right
    center = left + plot_w / 2
    half = plot_w / 2
    def x(v: float) -> float:
        return center + half * v / 8
    def label(value: int) -> str:
        return f"{value:+d}" if value else "0"
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="delta-title delta-desc">',
        '<title id="delta-title">Cambio 2025-2026 en seis indicadores, España y UE-27</title>',
        '<desc id="delta-desc">Barras divergentes centradas en cero. La barra ámbar es el cambio de España en puntos porcentuales; la barra petróleo, el de la UE-27. No implican mejora o empeoramiento por sí solos: cada indicador tiene una dirección normativa distinta.</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g font-family="Inter,system-ui,sans-serif">',
        '<rect x="218" y="14" width="9" height="9" fill="#d99532"/><text x="232" y="22" font-size="9" fill="#69777a">España</text>',
        '<rect x="284" y="14" width="9" height="9" fill="#123c46"/><text x="298" y="22" font-size="9" fill="#69777a">UE-27</text>',
        '<text x="650" y="22" font-size="9" fill="#8a5a12" font-weight="700">ES</text>',
        '<text x="710" y="22" font-size="9" fill="#123c46" font-weight="700">UE</text>',
    ]
    for tick in (-8, -4, 0, 4, 8):
        xx = x(tick)
        stroke = "#123c46" if tick == 0 else "#e7dfd1"
        parts.append(f'<line x1="{xx:.1f}" y1="{top-8}" x2="{xx:.1f}" y2="{height-48}" stroke="{stroke}" stroke-width="{1.4 if tick == 0 else 1}"/>')
        tick_label = f"{tick:+d}" if tick else "0"
        parts.append(f'<text x="{xx:.1f}" y="{height-30}" text-anchor="middle" font-size="9" fill="#69777a">{tick_label}</text>')
    for i, (label_text, key) in enumerate(rows):
        y = top + i * row_h
        es_d, ue_d = int(es[f"{key}_diff"]), int(ue[f"{key}_diff"])
        parts.append(f'<text x="4" y="{y+25}" font-size="10.5" fill="#1e292d">{esc(label_text)}</text>')
        for value, color, yy in ((es_d, "#d99532", y + 12), (ue_d, "#123c46", y + 26)):
            x0, x1 = center, x(value)
            left_x = min(x0, x1)
            bar_len = max(2.0, abs(x1 - x0))
            parts.append(f'<rect x="{left_x:.1f}" y="{yy}" width="{bar_len:.1f}" height="7" rx="3" fill="{color}"/>')
        parts.append(f'<text x="650" y="{y+18}" font-size="10" font-weight="800" fill="#8a5a12">{label(es_d)}</text>')
        parts.append(f'<text x="710" y="{y+18}" font-size="10" font-weight="700" fill="#123c46">{label(ue_d)}</text>')
    parts.append(f'<text x="{center:.1f}" y="{height-8}" text-anchor="middle" font-size="9" fill="#69777a">PUNTOS PORCENTUALES</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def politica_rows() -> list[dict[str, str]]:
    """Indicadores QC12a de política y economía (filas 12-15 de la matriz)."""
    ids = {"SP573-12", "SP573-13", "SP573-14", "SP573-15"}
    with (ROOT / "data" / "processed" / "sp573-matriz.csv").open(encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["id"] in ids]
    labels = {
        "SP573-12": "Empresas y política",
        "SP573-13": "Impunidad de altos cargos",
        "SP573-14": "Favoritismo y competencia",
        "SP573-15": "Solo con conexiones",
    }
    for row in rows:
        row["label_corto"] = labels[row["id"]]
    return sorted(rows, key=lambda r: r["id"])


def politica_svg() -> str:
    rows = politica_rows()
    width, height = 780, 340
    left, right, top, row_h = 258, 82, 46, 58
    bar_w = width - left - right
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="politica-title politica-desc">',
        '<title id="politica-title">Percepción de política y economía, España y UE-27, 2026</title>',
        '<desc id="politica-desc">Barras emparejadas para cuatro afirmaciones: relaciones empresas-política, impunidad de altos cargos, favoritismo y competencia, y necesidad de conexiones. Barra ámbar: España; barra petróleo: UE-27.</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g font-family="Inter,system-ui,sans-serif">',
        '<rect x="470" y="14" width="9" height="9" fill="#d99532"/><text x="484" y="22" font-size="9" fill="#69777a">España</text>',
        '<rect x="550" y="14" width="9" height="9" fill="#123c46"/><text x="564" y="22" font-size="9" fill="#69777a">UE-27</text>',
    ]
    for i, row in enumerate(rows):
        y = top + i * row_h
        es_v, ue_v = int(row["espana_2026"]), int(row["ue27_2026"])
        parts.append(f'<text x="4" y="{y+25}" font-size="11" fill="#1e292d">{esc(row["label_corto"])}</text>')
        parts.append(f'<rect x="{left}" y="{y+10}" width="{bar_w}" height="26" rx="3" fill="#f1eadf"/>')
        parts.append(f'<rect x="{left}" y="{y+12}" width="{bar_w*es_v/100:.1f}" height="9" rx="4" fill="#d99532"/>')
        parts.append(f'<rect x="{left}" y="{y+24}" width="{bar_w*ue_v/100:.1f}" height="9" rx="4" fill="#123c46"/>')
        parts.append(f'<text x="{left+bar_w+8}" y="{y+18}" font-size="10.5" font-weight="800" fill="#8a5a12">{es_v} %</text>')
        parts.append(f'<text x="{left+bar_w+8}" y="{y+31}" font-size="9.5" fill="#69777a">{ue_v} %</text>')
    parts.append(f'<text x="{left}" y="{height-12}" font-size="9" fill="#69777a">0 %</text>')
    parts.append(f'<text x="{left+bar_w}" y="{height-12}" text-anchor="end" font-size="9" fill="#69777a">100 %</text>')
    parts.append(f'<text x="4" y="18" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">POLÍTICA Y ECONOMÍA</text>')
    parts.append("</g></svg>")
    return "".join(parts)
