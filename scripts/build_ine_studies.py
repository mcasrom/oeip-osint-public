#!/usr/bin/env python3
"""Páginas OEIP para TIC 2026 + CIS 3586 y EPA 3T 2026.

Los datos se transcriben de las tablas y notas oficiales del INE. No se
publican microdatos ni documentos originales; solo análisis, tablas y enlaces.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ine"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fmt(value: float, decimals: int = 1) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def load_manifest(folder: str) -> dict:
    return json.loads((RAW / folder / "manifest.json").read_text(encoding="utf-8"))


def hash_table(folder: str) -> str:
    manifest = load_manifest(folder)
    rows = []
    for name, item in manifest["files"].items():
        rows.append(
            f'<tr><td>{esc(name)}</td><td class="num">{item["bytes"] / 1024:.0f} KB</td>'
            f'<td class="hash">{esc(item["sha256"])}</td>'
            f'<td><a href="{esc(item["url"])}" target="_blank" rel="noopener">INE ↗</a></td></tr>'
        )
    return "".join(rows)


def bar_svg(items: list[tuple[str, float]], *, max_value: float = 100, unit: str = "%", width: int = 760, label_width: int = 260, color: str = "#123c46") -> str:
    height = 48 + len(items) * 40
    left = label_width + 14
    bar_width = width - left - 80
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Gráfico de barras">',
             '<title>Gráfico de barras</title>', '<rect width="100%" height="100%" fill="#fffdf8"/>']
    for i, (label, value) in enumerate(items):
        y = 28 + i * 40
        length = max(2, min(bar_width, bar_width * value / max_value))
        parts.append(f'<text x="8" y="{y + 15}" font-family="Inter,system-ui,sans-serif" font-size="12" fill="#1e292d">{esc(label)}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{bar_width}" height="22" fill="#efe8da"/>')
        parts.append(f'<rect x="{left}" y="{y}" width="{length:.1f}" height="22" fill="{color}"/>')
        parts.append(f'<text x="{left + length + 7:.1f}" y="{y + 15}" font-family="Inter,system-ui,sans-serif" font-size="12" font-weight="700" fill="#123c46">{fmt(value)}{unit}</text>')
    parts.append("</svg>")
    return "".join(parts)


def diverging_svg(items: list[tuple[str, float]], *, width: int = 760, label_width: int = 210) -> str:
    height = 48 + len(items) * 40
    center = label_width + (width - label_width - 90) / 2
    half = (width - label_width - 90) / 2 - 20
    max_value = max(abs(v) for _, v in items) or 1
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Gráfico de barras divergentes">',
             '<title>Variación anual por sector</title>', '<rect width="100%" height="100%" fill="#fffdf8"/>',
             f'<line x1="{center}" y1="20" x2="{center}" y2="{height - 12}" stroke="#c9bfae"/>']
    for i, (label, value) in enumerate(items):
        y = 28 + i * 40
        length = half * abs(value) / max_value
        if value >= 0:
            x = center
            fill = "#2f7d62"
        else:
            x = center - length
            fill = "#a55b32"
        parts.append(f'<text x="8" y="{y + 15}" font-family="Inter,system-ui,sans-serif" font-size="12" fill="#1e292d">{esc(label)}</text>')
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{max(2, length):.1f}" height="22" fill="{fill}"/>')
        tx = center + length + 6 if value >= 0 else center - length - 6
        anchor = "start" if value >= 0 else "end"
        parts.append(f'<text x="{tx:.1f}" y="{y + 15}" text-anchor="{anchor}" font-family="Inter,system-ui,sans-serif" font-size="11" font-weight="700" fill="#123c46">{fmt(value)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def source(question: str, base: str, weight: str, extra: str = "", provider: str = "INE") -> str:
    tail = f" · {extra}" if extra else ""
    return (
        f'<p class="source-line"><b>Pregunta:</b> {esc(question)} · <b>Base:</b> {esc(base)} · '
        f'<b>Ponderación:</b> {esc(weight)} · <b>Procedencia:</b> {esc(provider)}{esc(tail)}.</p>'
    )


def ficha(folder: str, items: list[tuple[str, str, str]]) -> str:
    cells = "".join(f'<div class="meta-item"><dt>{esc(k)}</dt><dd>{v}<small>{esc(s)}</small></dd></div>' for k, v, s in items)
    return f'''<div class="meta-grid">{cells}</div>
<div class="table-wrap"><table class="data-table"><thead><tr><th>Documento</th><th class="num">Tamaño</th><th>SHA-256</th><th>Fuente oficial</th></tr></thead><tbody>{hash_table(folder)}</tbody></table></div>
<p class="source-line">Los originales se conservan fuera de la web pública. Los enlaces apuntan al INE; los hashes corresponden a las copias usadas para el análisis.</p>'''


def page_css() -> str:
    return '''<style>
.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border:1px solid var(--line);background:var(--line);margin:0 0 24px}
.kpi{background:var(--white);padding:18px 18px 15px;min-height:132px;position:relative}.kpi:before{content:"";position:absolute;left:0;top:0;height:3px;width:100%;background:var(--petrol)}
.kpi:nth-child(2):before{background:var(--amber)}.kpi:nth-child(3):before{background:#2f7d62}.kpi:nth-child(4):before{background:#69777a}
.kpi-label{display:block;font-size:9px;letter-spacing:.13em;text-transform:uppercase;color:var(--muted);font-weight:850}
.kpi strong{display:block;font-size:38px;line-height:1;letter-spacing:-.05em;color:var(--petrol);margin:10px 0 8px}.kpi strong small{font-size:13px;letter-spacing:0;color:var(--muted);font-weight:600;margin-left:3px}
.kpi-note{display:block;font-size:10px;color:var(--muted);line-height:1.4}
.viz{border:1px solid var(--line);background:var(--white);padding:12px;margin:16px 0 8px;overflow-x:auto}.viz svg{display:block;min-width:620px;width:100%;height:auto}
.viz-caption{font-size:10.5px;color:var(--muted);line-height:1.5;padding:6px 4px 0}
.pull{border-left:4px solid var(--amber);padding:5px 0 5px 18px;margin:22px 0;font-size:17px;line-height:1.55;color:var(--petrol);max-width:78ch}
.section-note{font-size:11px;color:var(--muted);line-height:1.6;margin-top:8px}
.analysis-grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}
@media(max-width:900px){.kpi-grid{grid-template-columns:1fr 1fr}.analysis-grid{grid-template-columns:1fr}}
@media(max-width:560px){.kpi-grid{grid-template-columns:1fr}.kpi strong{font-size:32px}.viz svg{min-width:640px}}
</style>'''


TIC_AGE = [("16–24 años", 83.3), ("25–34 años", 76.3), ("35–44 años", 64.6), ("45–54 años", 53.9), ("55–64 años", 36.0), ("65–74 años", 19.5)]
TIC_SKILLS = [("16–24 años", 85.8), ("25–34 años", 83.6), ("35–44 años", 79.0), ("45–54 años", 73.7), ("55–64 años", 61.0), ("65–74 años", 43.3)]
TIC_EDU = [("Analfabetos / primaria incompleta", 11.6), ("Educación primaria", 17.8), ("1.ª etapa secundaria", 41.9), ("2.ª etapa secundaria", 57.3), ("FP superior", 63.7), ("Diplomatura", 67.3), ("Licenciatura / máster", 74.2)]
CIS_ROBOTS = [("Robots aumentarán el paro", 58.2), ("Robots crearán empleo", 9.9), ("Habrá más robots que sustituyan", 84.2)]
CIS_ROBOTS_TREND = [("2024", 52.4), ("2025", 55.1), ("2026", 58.2)]


def miles(value: float) -> str:
    return f"{value:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def epa_summary_svg() -> str:
    """Niveles y composición del aumento trimestral de la EPA."""
    levels = [("Activos", 25443.8, "#123c46"), ("Ocupados", 22852.6, "#2f7d62"), ("Parados", 2591.2, "#d99532")]
    width, height = 760, 430
    left, bar_w, max_v = 150, 545, 26000
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="epa-summary-title epa-summary-desc">',
        '<title id="epa-summary-title">EPA 3T 2026: niveles y aumento trimestral de activos</title>',
        '<desc id="epa-summary-desc">Panel superior: niveles de activos, ocupados y parados en miles. Panel inferior: el aumento trimestral de activos se descompone en ocupados y parados.</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g font-family="Inter,system-ui,sans-serif">',
        '<text x="8" y="20" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">NIVELES · MILES</text>',
    ]
    for i, (label, value, color) in enumerate(levels):
        y = 42 + i * 46
        length = bar_w * value / max_v
        parts.append(f'<text x="8" y="{y+17}" font-size="11.5" fill="#1e292d">{esc(label)}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{bar_w}" height="26" rx="3" fill="#f1eadf"/>')
        parts.append(f'<rect x="{left}" y="{y}" width="{length:.1f}" height="26" rx="3" fill="{color}"/>')
        parts.append(f'<text x="{left+length+7:.1f}" y="{y+17}" font-size="10.5" font-weight="800" fill="{color}">{miles(value)}</text>')
    parts.append('<line x1="8" y1="205" x2="752" y2="205" stroke="#e7dfd1"/>')
    parts.append('<text x="8" y="232" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">AUMENTO TRIMESTRAL · MILES</text>')
    total, occupied, unemployed = 169.5, 73.6, 95.9
    x0 = left
    x1 = x0 + bar_w * occupied / total
    x2 = x0 + bar_w
    y = 258
    parts.append(f'<text x="{x0}" y="{y-10}" font-size="10" fill="#69777a">0</text>')
    parts.append(f'<text x="{x2}" y="{y-10}" text-anchor="end" font-size="10" fill="#69777a">+{miles(total)}</text>')
    parts.append(f'<rect x="{x0}" y="{y}" width="{bar_w}" height="34" rx="4" fill="#f1eadf"/>')
    parts.append(f'<rect x="{x0}" y="{y}" width="{x1-x0:.1f}" height="34" rx="4" fill="#2f7d62"/>')
    parts.append(f'<rect x="{x1:.1f}" y="{y}" width="{x2-x1:.1f}" height="34" rx="4" fill="#d99532"/>')
    parts.append(f'<text x="{(x0+x1)/2:.1f}" y="{y+22}" text-anchor="middle" font-size="10" font-weight="800" fill="#fffdf8">Ocupados +{miles(occupied)}</text>')
    parts.append(f'<text x="{(x1+x2)/2:.1f}" y="{y+22}" text-anchor="middle" font-size="10" font-weight="800" fill="#fffdf8">Parados +{miles(unemployed)}</text>')
    parts.append(f'<text x="{x2}" y="{y+62}" text-anchor="end" font-size="11" font-weight="800" fill="#123c46">Total activos +{miles(total)}</text>')
    parts.append(f'<text x="{x0}" y="{y+62}" font-size="10" fill="#69777a">+{miles(occupied)} + {miles(unemployed)} = +{miles(total)}</text>')
    parts.append('</g></svg>')
    return "".join(parts)


def tic_page(layout, pagehero) -> str:
    body = pagehero(
        "Análisis · INE TIC 2026 + CIS 3586",
        "Uso de IA en España 2026: datos del INE y CIS",
        "La IA generativa ya la usa más de la mitad de la población de 16 a 74 años, pero el CIS 3586 muestra una expectativa mucho más pesimista sobre robots y empleo. Son dos capas distintas: uso declarado y expectativa social. No se cruzan personas.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> TIC + CIS 3586',
    )
    body += page_css()
    body += '''
<div class="study-actions">
  <a class="btn primary" href="/data/v1/ine-tic-2026-agregados.csv" download>Descargar datos (CSV)</a>
  <a class="btn ghost" href="/datos.html">Ver datos y método</a>
  <details><summary>Citar</summary><p>Castillo, M. (2026). «Uso de IA en España 2026: datos del INE y CIS». OEIP. https://oeip.pruebapublica.com/estudios/tic-ia-2026.html · Fuentes: INE TIC-H 2026 y CIS 3586.</p></details>
  <span class="next">Siguiente: <a href="/estudios/epa-3t-2026.html">EPA 3T 2026, empleo</a></span>
</div>'''
    body += f'''
<section class="page-section" aria-label="Resumen">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Dos encuestas distintas · comparación agregada</strong><span>TIC-H 2026 mide uso y habilidades; CIS 3586 mide expectativas sobre robots y empleo. No hay enlace individual entre ambas encuestas ni una misma población.</span></div></div>
  <div class="kpi-grid">
    <div class="kpi"><span class="kpi-label">Usó IA generativa</span><strong>54,8 %</strong><span class="kpi-note">TIC-H · 16–74 años · últimos 3 meses</span></div>
    <div class="kpi"><span class="kpi-label">Cambio frente a 2025</span><strong>+16,9<small>pp</small></strong><span class="kpi-note">misma encuesta, año anterior</span></div>
    <div class="kpi"><span class="kpi-label">Habilidades digitales</span><strong>70,9 %</strong><span class="kpi-note">básicas o avanzadas · +4,4 pp</span></div>
    <div class="kpi"><span class="kpi-label">Brecha de uso por sexo</span><strong>1,1<small>pp</small></strong><span class="kpi-note">55,3 % hombres · 54,2 % mujeres</span></div>
  </div>
  <p class="lede"><strong>Qué se puede afirmar.</strong> El uso de IA generativa es mayoritario y crece con fuerza; también lo hace la base de habilidades digitales. <strong>Qué no se puede afirmar.</strong> Que ese uso explique el temor laboral del CIS 3586, ni que la IA generativa sea la misma tecnología que los robots o la automatización industrial.</p>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · Uso declarado</p><h2>La IA ya está en la vida cotidiana.</h2></div><p class="lede">El 54,8 % de la población de 16–74 años usó alguna herramienta de IA generativa en los últimos tres meses. Un año antes era el 37,9 %: 16,9 puntos menos.</p></div>
  <div class="viz">{bar_svg(TIC_AGE, max_value=100, color="#123c46")}<div class="viz-caption">Uso de IA generativa en los últimos tres meses por edad. Año 2026.</div></div>
  <p class="source-line">El 37,9 % de 2025 procede de la misma pregunta y población en <a href="https://www.ine.es/dyngs/Prensa/TICH2025.htm" target="_blank" rel="noopener">TIC-H 2025</a>, no de una estimación propia.</p>
  {source("TIC-H 2026, tabla de uso de IA generativa", "Población de 16 a 74 años", "ponderación INE")}
  <div class="note-box"><strong>Contexto europeo.</strong> En 2025, el uso de IA en España era <strong>37,9 %</strong>, frente al <strong>32,7 %</strong> de la UE-27 en la misma encuesta armonizada (<a href="https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Digital_economy_and_society_statistics_-_households_and_individuals" target="_blank" rel="noopener">Eurostat</a>). El dato europeo de 2026 aún no está publicado; no se compara con el 54,8 % de 2026.</div>
  <div class="analysis-grid" style="margin-top:20px">
    <div class="panel"><h3>No es solo ocio</h3><p class="small">Del total, <strong>48,7 %</strong> la usó para fines privados, <strong>27,6 %</strong> por motivos profesionales y <strong>22,7 %</strong> para educación formal. Los usos se solapan: una persona puede aparecer en más de una categoría.</p>{source("TIC-H 2026, finalidad de uso", "Población de 16 a 74 años", "ponderación INE")}</div>
    <div class="panel"><h3>La brecha relevante es la educativa</h3><p class="small">El uso va del <strong>11,6 %</strong> entre personas sin estudios o con primaria incompleta al <strong>74,2 %</strong> entre licenciatura o máster. La brecha por sexo es de solo 1,1 puntos.</p>{source("TIC-H 2026, tabla 5", "Población de 16 a 74 años", "ponderación INE")}</div>
  </div>
  <div class="table-wrap" style="margin-top:20px"><table class="data-table"><thead><tr><th>Nivel de estudios</th><th class="num">Uso de IA generativa</th></tr></thead><tbody>{''.join(f'<tr><td>{esc(k)}</td><td class="num">{fmt(v)} %</td></tr>' for k,v in TIC_EDU)}</tbody></table></div>
  {source("TIC-H 2026, tabla 5", "Población de 16 a 74 años", "ponderación INE")}
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · Habilidades digitales</p><h2>Más uso, pero no la misma base.</h2></div><p class="lede">El 70,9 % tiene habilidades digitales básicas o avanzadas. La diferencia por edad es enorme: del 85,8 % entre 16–24 años al 43,3 % entre 65–74.</p></div>
  <div class="viz">{bar_svg(TIC_SKILLS, max_value=100, color="#2f7d62")}<div class="viz-caption">Habilidades digitales básicas o avanzadas por edad. Año 2026.</div></div>
  {source("TIC-H 2026, tabla 6", "Población de 16 a 74 años", "ponderación INE")}
  <p class="pull">El uso crece junto a brechas educativas y generacionales en habilidades digitales; la encuesta no mide confianza ni competencia crítica. Educación y edad se solapan: sin el cruce no se puede atribuir la brecha a un solo factor.</p>
  <div class="note-box"><strong>Lo que no se cruza.</strong> Las tablas publicadas del INE separan uso por edad y por estudios, pero no ofrecen una tabla edad × estudios ni microdatos descargables en esta página. Por eso no se estima una brecha educativa «controlando» la edad: sería un cálculo inventado. La lectura correcta es descriptiva y agregada.</div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Expectativas</p><h2>El CIS 3586 mira otra tecnología y otro miedo.</h2></div><p class="lede">En el CIS 3586, el 58,2 % cree que los robots aumentarán el paro y solo el 9,9 % que crearán empleo. El 84,2 % espera más robots que sustituyan a trabajadores.</p></div>
  <div class="viz">{bar_svg(CIS_ROBOTS, max_value=100, color="#a55b32")}<div class="viz-caption">Expectativas sobre robots y empleo. CIS 3586, población de 18 años y más.</div></div>
  {source("CIS 3586, P12 y P19", "8.044 entrevistas; 18 años y más", "PESO del CIS", "OEIP: cálculo de suma de categorías", "CIS")}
  <div class="note-box"><strong>Preguntas literales del CIS 3586.</strong><br><b>P12:</b> «¿Y cree Ud. que dentro de 10 años, la utilización de robots y sistemas automáticos de trabajo van a aumentar el paro, van a crear más puestos de trabajo o cree que no tendrán influencia en el empleo?»<br><b>P19 (enunciado común):</b> «Y para terminar con estas preguntas sobre España, dentro de 10 años, ¿cree Ud. que habrá más deterioro del medio ambiente que ahora, menos que ahora o igual que ahora...?».<br><b>Ítem de la lista P19:</b> «Robots que sustituyen a trabajadores/as» (<strong>84,2 %</strong>). No es una pregunta autónoma sobre robots; es un ítem dentro de una batería. Ninguna es la pregunta «¿usa IA generativa?» ni comparte población con TIC.</div>
  <h3>La serie que sí permite ver una tendencia</h3>
  <p class="small">La misma pregunta —«¿cree Ud. que dentro de 10 años la utilización de robots y sistemas automáticos de trabajo va a aumentar el paro...?»— se repitió en 2024, 2025 y 2026. La proporción que espera más paro pasó del <strong>52,4 %</strong> al <strong>55,1 %</strong> y al <strong>58,2 %</strong>.</p>
  <div class="viz">{bar_svg(CIS_ROBOTS_TREND, max_value=100, color="#a55b32")}<div class="viz-caption">«Dará lugar a un aumento del paro» en la pregunta sobre robots y empleo. Tres encuestas transversales, no un panel.</div></div>
  {source("CIS 3486, P15; CIS 3535, P12; CIS 3586, P12", "3.800 / 4.031 / 8.044 entrevistas", "PESO del CIS", "misma redacción; cambia la numeración de la pregunta", "CIS")}
  <p class="source-line">PDF oficiales: <a href="https://www.cis.es/documents/20117/13448359/es3486mar-pdf.pdf" target="_blank" rel="noopener">CIS 3486 (2024)</a> · <a href="https://www.cis.es/documents/20117/13708575/es3535mar.pdf" target="_blank" rel="noopener">CIS 3535 (2025)</a> · <a href="https://www.cis.es/documents/d/guest/es3586mar_A-pdf" target="_blank" rel="noopener">CIS 3586 (2026)</a>. La serie es descriptiva: son muestras distintas y no permiten seguir a las mismas personas.</p>
  <div class="note-box"><strong>52,4 % y 52,2 %: dos variantes.</strong> Los resultados generales del CIS 3486 (PDF y HTML) publican <strong>52,4 %</strong>. La variante MT citada da <strong>52,2 %</strong>, pero no he localizado la MT de 2025/2026 en la web pública. Para no mezclar variantes, la serie usa los resultados generales de los tres estudios: <strong>52,4 / 55,1 / 58,2 %</strong>.</div>
  <div class="analysis-grid" style="margin-top:20px">
    <div class="panel"><h3>Qué comparten</h3><p class="small">Las dos fuentes describen una sociedad que ya convive con la tecnología y, a la vez, desconfía de su efecto sobre el empleo. La conversación pública no separa bien uso, expectativa y temor.</p></div>
    <div class="panel"><h3>Qué no se puede mezclar</h3><p class="small">TIC mide uso declarado de IA generativa; CIS mide expectativas sobre robots y empleo. No son la misma tecnología, no son la misma población y no hay enlace individual. La comparación es descriptiva y agregada.</p></div>
  </div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">04 · Lectura y límites</p><h2>La tensión no es una causa.</h2></div><p class="lede">La lectura útil es que el uso efectivo y la expectativa de sustitución pueden crecer a la vez. La lectura incorrecta es que una explique la otra.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Tensiones</h3><ul class="small"><li>Uso alto y creciente de IA generativa, sobre todo entre jóvenes.</li><li>Expectativa mayoritaria de que los robots destruyan empleo.</li><li>Brecha educativa mucho mayor que la brecha de género.</li><li>Habilidades digitales altas en jóvenes y bajas en 65–74.</li></ul></div>
    <div class="panel"><h3>Límites</h3><ul class="small"><li>TIC-H: 16–74 años; CIS 3586: 18+.</li><li>IA generativa ≠ robots ≠ automatización industrial.</li><li>Dos encuestas distintas, sin enlace individual.</li><li>Sin inferencia causal ni predicción de empleo.</li></ul></div>
  </div>
  <p class="pull">La pregunta no es “¿la IA quita empleo?”, sino “¿qué hacemos con la distancia entre uso real, expectativa y capacidad de adaptación?”.</p>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Ficha técnica · fuentes</p><h2>Qué se usó y qué se conserva.</h2></div><p class="lede">Encuesta TIC-H 2026 del INE y bloque tecnológico del CIS 3586. Los originales quedan fuera de la web; aquí se enlazan y se registran sus hashes.</p></div>
  {ficha("tic-h-2026", [
    ("Estudio", "TIC-H 2026", "Encuesta sobre equipamiento y uso de TIC en los hogares"),
    ("Organismo", "INE", "Fuente primaria"),
    ("Universo", "16–74 años", "Personas residentes en viviendas familiares"),
    ("Publicación", "11 nov 2026", "Datos anuales"),
    ("Muestra", "26.858", "Viviendas teóricas; entrevistas telefónicas e Internet"),
    ("CIS 3586", "8.044", "Encuesta transversal de 18+; no es estimación electoral"),
  ])}
  <p class="source-line">Enlace al expediente CIS 3586: <a href="/estudios/cis-3586.html">CIS 3586</a>. No se publican microdatos de TIC ni de CIS.</p>
  <p class="source-line"><a class="btn ghost" href="/data/v1/ine-tic-2026-agregados.csv" download style="border-color:var(--line);color:var(--petrol)">CSV agregado</a> · <a href="https://www.ine.es/dyngs/Prensa/TICH2026.htm" target="_blank" rel="noopener">Nota INE ↗</a> · <a href="https://www.ine.es/prensa/anexo_tablas/es/TICH2026.xlsx" target="_blank" rel="noopener">Tablas INE ↗</a></p>
</section>
</main>'''
    return layout("Uso de IA en España 2026: datos del INE y CIS", "Análisis de la Encuesta TIC en los hogares 2026 y del CIS 3586: uso de IA generativa frente a expectativas sobre robots y empleo. Comparación agregada, sin cruce individual.", body, "/estudios.html", canonical="/estudios/tic-ia-2026.html", og_image="/assets/og/tic-2026.png")


EPA_CCAA = [("Andalucía", 14.91), ("Aragón", 9.23), ("Asturias", 10.04), ("Balears", 4.63), ("Canarias", 10.92), ("Cantabria", 7.56), ("Castilla y León", 7.75), ("Castilla-La Mancha", 11.36), ("Cataluña", 8.30), ("Comunitat Valenciana", 11.82), ("Extremadura", 13.01), ("Galicia", 9.17), ("Madrid", 8.18), ("Murcia", 10.80), ("Navarra", 9.16), ("País Vasco", 7.17), ("Rioja", 8.63), ("Ceuta", 18.50), ("Melilla", 18.87)]
EPA_SECTORS = [("Servicios", 479.4), ("Construcción", 30.5), ("Industria", -25.9), ("Agricultura", -18.6)]


def epa_page(layout, pagehero) -> str:
    body = pagehero(
        "Análisis · INE EPA, tercer trimestre de 2026",
        "Paro en España 3T 2026: 10,18 % según la EPA",
        "La EPA del tercer trimestre de 2026 deja una imagen incómoda: la ocupación crece (+73.600) y el paro también (+95.900). En términos desestacionalizados, el empleo sube un 0,31 % y el paro un 0,14 %. El empleo privado cayó en 16.300 personas y el público subió en 89.900. Es una encuesta, no un registro administrativo.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> EPA 3T 2026',
    )
    body += page_css()
    body += '''
<div class="study-actions">
  <a class="btn primary" href="/data/v1/ine-epa-3t-2026-agregados.csv" download>Descargar datos (CSV)</a>
  <a class="btn ghost" href="/datos.html">Ver datos y método</a>
  <details><summary>Citar</summary><p>Castillo, M. (2026). «Paro en España 3T 2026: 10,18 % según la EPA». OEIP. https://oeip.pruebapublica.com/estudios/epa-3t-2026.html · Fuente: INE EPA 3T 2026.</p></details>
  <span class="next">Siguiente: <a href="/estudios/cis-3574.html">CIS 3574, sanidad</a></span>
</div>'''
    body += f'''
<section class="page-section" aria-label="Resumen">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Encuesta de Población Activa · tercer trimestre de 2026</strong><span>Publicada el 27 de octubre de 2026. Población en viviendas familiares; una encuesta trimestral, no el registro del SEPE.</span></div></div>
  <div class="kpi-grid">
    <div class="kpi"><span class="kpi-label">Ocupados</span><strong>22,85<small>M</small></strong><span class="kpi-note">22.852.600 · +73.600 en el trimestre</span></div>
    <div class="kpi"><span class="kpi-label">Parados</span><strong>2,59<small>M</small></strong><span class="kpi-note">2.591.200 · +95.900 en el trimestre</span></div>
    <div class="kpi"><span class="kpi-label">Tasa de paro</span><strong>10,18 %</strong><span class="kpi-note">+0,31 pp en el trimestre</span></div>
    <div class="kpi"><span class="kpi-label">Empleo anual</span><strong>+465.500</strong><span class="kpi-note">+2,08 % en 12 meses</span></div>
  </div>
  <p class="lede"><strong>La paradoja.</strong> El empleo creció en 73.600 personas y el paro subió en 95.900. No es una contradicción aritmética: la población activa aumentó en 169.500. En los últimos 12 meses el paro bajó en 21.900; en términos desestacionalizados, el paro subió un 0,14 % en el trimestre. La EPA agregada no permite atribuir trayectorias individuales a quienes entraron o salieron del empleo.</p>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · El trimestre</p><h2>La actividad crece más que el empleo.</h2></div><p class="lede">Ocupados, parados y activos se mueven juntos. La tasa de paro sube porque el paro crece más que la ocupación en términos relativos.</p></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Indicador</th><th class="num">Nivel</th><th class="num">Variación trimestral</th><th class="num">Variación anual</th></tr></thead><tbody>
    <tr><td>Ocupados</td><td class="num">22.852.600</td><td class="num">+73.600</td><td class="num">+465.500 (+2,08 %)</td></tr>
    <tr><td>Parados</td><td class="num">2.591.200</td><td class="num">+95.900</td><td class="num">−21.900 (−0,84 %)</td></tr>
    <tr><td>Activos</td><td class="num">25.443.800</td><td class="num">+169.500</td><td class="num">+443.500 (+1,77 %)</td></tr>
    <tr><td>Tasa de paro</td><td class="num">10,18 %</td><td class="num">+0,31 pp</td><td class="num">—</td></tr>
  </tbody></table></div>
  {source("EPA 3T 2026, nota de prensa y tabla 1", "Población en viviendas familiares", "diseño EPA; cifras oficiales")}
  <p class="source-line">Coeficientes de variación oficiales: <a href="https://www.ine.es/jaxiT3/Tabla.htm?t=65529&L=0" target="_blank" rel="noopener">tabla 65529 del INE</a> (parados 1,77 %; activos 0,24 %; 3T 2026).</p>
  <div class="note-box"><strong>Asalariados y ocupados no son la misma base.</strong> Indefinidos +22.100 y temporales +68.000 suman +90.100 en el trimestre; en el año, +519.200 y +48.400 suman +567.600. Supera el aumento de ocupados (+465.500) porque los no asalariados cayeron en torno a 102.100 por diferencia. Es un dato derivado, no un error de la tabla.</div>
  <div class="viz">{epa_summary_svg()}<div class="viz-caption">Arriba, niveles; abajo, de dónde sale el aumento de activos: +73.600 ocupados y +95.900 parados. Las tres magnitudes están en miles. La tasa de paro sube porque el paro crece más que la ocupación en términos relativos.</div></div>
  <div class="note-box"><strong>Contexto Eurostat, no sustituye la EPA.</strong> La tasa de paro armonizada (15–74, desestacionalizada) de septiembre de 2026 es <strong>10,3 % en España</strong> y <strong>6,2 % en la UE-27</strong> (<a href="https://ec.europa.eu/eurostat/databrowser/view/une_rt_m/default/table?lang=en" target="_blank" rel="noopener">Eurostat, une_rt_m</a>). La EPA publica 10,18 % (16+, sin desestacionalizar): son series distintas y no se restan.</div>
  <div class="note-box"><strong>Precisión.</strong> El INE no publica un margen de error oficial para la tasa. Los coeficientes de variación de sus componentes son parados <strong>1,77 %</strong> y activos <strong>0,24 %</strong> (tabla 65529, 3T 2026). Una combinación sin covarianza daría un orden de magnitud de ≈<strong>±0,36 pp</strong>, pero <strong>no incorpora el efecto de diseño</strong> y no se usa para comparar CCAA ni para declarar significación. Se mantiene solo como aproximación, no como intervalo.</div>
  <p class="pull">Ocupación y paro pueden crecer a la vez: la población activa aumentó en 169.500 personas.</p>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · Composición</p><h2>Servicios tira; industria y agricultura restan.</h2></div><p class="lede">En los últimos doce meses el empleo creció sobre todo en servicios. La construcción también aportó; industria y agricultura perdieron ocupados.</p></div>
  <div class="viz">{diverging_svg(EPA_SECTORS)}<div class="viz-caption">Variación anual de ocupados por sector, en miles. CNAE 2009; valores oficiales de la EPA.</div></div>
  {source("EPA 3T 2026, nota de prensa", "Población ocupada; variación anual", "cifras oficiales")}
  <div class="analysis-grid" style="margin-top:20px">
    <div class="panel"><h3>Contrato, jornada y sector público</h3><p class="small">En el trimestre, los asalariados con contrato indefinido aumentaron en 22.100 y los temporales en 68.000. El empleo a tiempo completo creció en 244.400 y el parcial cayó en 170.800. En el año, el indefinido sumó 519.200 y el temporal 48.400. En el trimestre, el empleo privado bajó en 16.300 personas y el público subió en 89.900.</p>{source("EPA 3T 2026, nota de prensa", "Asalariados y ocupados", "cifras oficiales")}</div>
    <div class="panel"><h3>Hogares</h3><p class="small">Los hogares con todos sus miembros activos en paro subieron en 21.800 en el trimestre, hasta <strong>786.100</strong>; en el año bajaron en 4.800. Los hogares con todos los activos ocupados cayeron en 47.600 en el trimestre, hasta <strong>12.226.100</strong>, pero subieron en 188.500 en el año.</p>{source("EPA 3T 2026, nota de prensa", "Hogares con al menos un activo", "cifras oficiales")}</div>
  </div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Territorio</p><h2>La tasa de paro no es la misma en todas partes.</h2></div><p class="lede">La EPA permite comparar comunidades, pero las muestras no son iguales. Ceuta y Melilla tienen tasas muy altas y muestras pequeñas: no se usan para concluir una tendencia.</p></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Comunidad / ciudad autónoma</th><th class="num">Tasa de paro</th></tr></thead><tbody>{''.join(f'<tr><td>{esc(k)}' + (' <span class="badge pending">muestra pequeña · no concluyente</span>' if k in {"Ceuta", "Melilla"} else '') + f'</td><td class="num">{fmt(v,2)} %</td></tr>' for k,v in sorted(EPA_CCAA,key=lambda x:x[0]))}</tbody></table></div>
  {source("EPA 3T 2026, tabla 1", "Población de 16 años y más en viviendas familiares; tasas oficiales", "diseño EPA")}
  <div class="note-box"><strong>Cautela territorial.</strong> La tabla está ordenada alfabéticamente, no por tasa. Ceuta (18,50 %) y Melilla (18,87 %) tienen muestras pequeñas y se marcan como <strong>no concluyentes</strong>; sus tasas son oficiales, pero no deben usarse como ranking estable.</div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">04 · Lectura y límites</p><h2>Qué sostiene el dato y qué no.</h2></div><p class="lede">La EPA describe el mercado de trabajo; no explica por sí sola por qué crecen empleo y paro a la vez. Para eso hacen falta más piezas: población activa, sectores, contratos y hogares.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Tensiones</h3><ul class="small"><li>Ocupación al alza y paro al alza en el mismo trimestre.</li><li>Servicios concentra la creación anual de empleo.</li><li>El indefinido crece más que el temporal en el año, pero el temporal repunta en el trimestre.</li><li>Los hogares con todos los activos en paro siguen siendo una minoría vulnerable.</li></ul></div>
    <div class="panel"><h3>Límites</h3><ul class="small"><li>EPA es una encuesta de hogares, no un registro administrativo.</li><li>No mezclar con el paro registrado del SEPE.</li><li>Las variaciones trimestrales no son una serie desestacionalizada salvo que se use la tabla correspondiente.</li><li>Diferencias territoriales con muestras distintas; no causalidad.</li></ul></div>
  </div>
  <p class="pull">El titular no es “el paro baja” ni “el paro sube”: es que la ocupación y la población activa crecen, y el paro sube porque la entrada al mercado supera la absorción.</p>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Ficha técnica · fuentes</p><h2>Qué se usó y qué se conserva.</h2></div><p class="lede">Nota de prensa, tablas provinciales y anexo de la EPA del tercer trimestre de 2026. Los originales se conservan fuera de la web y se enlazan al INE.</p></div>
  {ficha("epa-3t-2026", [
    ("Estudio", "EPA 3T 2026", "Encuesta de Población Activa"),
    ("Organismo", "INE", "Fuente primaria"),
    ("Universo", "Viviendas familiares", "Población residente"),
    ("Publicación", "27 oct 2026", "Datos trimestrales"),
    ("Muestra", "≈49.000 viviendas", "≈117.500 personas de muestra efectiva"),
    ("Tipo", "Encuesta", "No es un registro administrativo"),
  ])}
  <p class="source-line">La EPA es una encuesta continua; sus cifras no son el paro registrado del SEPE. Los datos de hogares se refieren a hogares con al menos un activo.</p>
  <p class="source-line"><a class="btn ghost" href="/data/v1/ine-epa-3t-2026-agregados.csv" download style="border-color:var(--line);color:var(--petrol)">CSV agregado</a> · <a href="https://www.ine.es/dyngs/Prensa/EPA3T26.htm" target="_blank" rel="noopener">Nota INE ↗</a> · <a href="https://www.ine.es/prensa/anexo_tablas/es/EPA3T26.zip" target="_blank" rel="noopener">Tablas INE ↗</a></p>
</section>
</main>'''
    return layout("Paro en España 3T 2026: 10,18 % según la EPA", "Análisis de la EPA del tercer trimestre de 2026: ocupación, paro, actividad, sectores, contratos, hogares y territorio. Encuesta, no registro administrativo.", body, "/estudios.html", canonical="/estudios/epa-3t-2026.html", og_image="/assets/og/epa-3t-2026.png")


def write_aggregates(folder: Path) -> None:
    import csv

    folder.mkdir(parents=True, exist_ok=True)
    tic_rows = [
        ("TIC", "IA generativa", "Uso en los últimos 3 meses", 54.8, "%", "16–74 años", "INE TIC-H 2026"),
        ("TIC", "IA generativa", "Uso en 2025", 37.9, "%", "16–74 años", "INE TIC-H 2026"),
        ("TIC", "IA generativa", "Cambio 2026 vs 2025", 16.9, "pp", "16–74 años", "INE TIC-H 2026"),
        ("TIC", "Habilidades digitales", "Básicas o avanzadas", 70.9, "%", "16–74 años", "INE TIC-H 2026"),
        ("TIC", "Habilidades digitales", "Cambio 2026 vs 2025", 4.4, "pp", "16–74 años", "INE TIC-H 2026"),
        ("TIC", "Uso por sexo", "Hombres", 55.3, "%", "16–74 años", "INE TIC-H 2026"),
        ("TIC", "Uso por sexo", "Mujeres", 54.2, "%", "16–74 años", "INE TIC-H 2026"),
    ]
    tic_rows += [("TIC", "Uso por edad", k, v, "%", "16–74 años", "INE TIC-H 2026") for k, v in TIC_AGE]
    tic_rows += [("TIC", "Uso por estudios", k, v, "%", "16–74 años", "INE TIC-H 2026") for k, v in TIC_EDU]
    tic_rows += [("TIC", "Motivo de uso", k, v, "%", "16–74 años", "INE TIC-H 2026") for k, v in [("Fines privados", 48.7), ("Motivos profesionales", 27.6), ("Educación formal", 22.7)]]
    tic_rows += [("TIC", "Habilidades por edad", k, v, "%", "16–74 años", "INE TIC-H 2026") for k, v in TIC_SKILLS]
    tic_rows += [("CIS 3586", "Expectativa robots", k, v, "%", "18+", "CIS 3586") for k, v in CIS_ROBOTS]
    tic_rows += [("CIS 3486", "Expectativa robots", "Aumento del paro 2024", 52.4, "%", "18+", "CIS 3486"),
                 ("CIS 3535", "Expectativa robots", "Aumento del paro 2025", 55.1, "%", "18+", "CIS 3535"),
                 ("CIS 3586", "Expectativa robots", "Aumento del paro 2026", 58.2, "%", "18+", "CIS 3586")]
    with (folder / "ine-tic-2026-agregados.csv").open("w", encoding="utf-8", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["estudio", "indicador", "categoria", "valor", "unidad", "base", "fuente"])
        w.writerows(tic_rows)

    epa_rows = [
        ("EPA 3T 2026", "Ocupados", "Nivel", 22852.6, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Parados", "Nivel", 2591.2, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Activos", "Nivel", 25443.8, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Tasa de paro", "Nivel", 10.18, "%", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Ocupados", "Variación trimestral", 73.6, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Parados", "Variación trimestral", 95.9, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Activos", "Variación trimestral", 169.5, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Ocupados", "Variación anual", 465.5, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Parados", "Variación anual", -21.9, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Activos", "Variación anual", 443.5, "miles", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Tasa de paro", "Variación trimestral", 0.31, "pp", "viviendas familiares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Asalariados indefinidos", "Variación trimestral", 22.1, "miles", "asalariados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Asalariados temporales", "Variación trimestral", 68.0, "miles", "asalariados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Asalariados indefinidos", "Variación anual", 519.2, "miles", "asalariados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Asalariados temporales", "Variación anual", 48.4, "miles", "asalariados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Ocupados a tiempo completo", "Variación trimestral", 244.4, "miles", "ocupados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Ocupados a tiempo parcial", "Variación trimestral", -170.8, "miles", "ocupados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Empleo privado", "Variación trimestral", -16.3, "miles", "ocupados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Empleo público", "Variación trimestral", 89.9, "miles", "ocupados", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Hogares todos activos en paro", "Nivel", 786.1, "miles", "hogares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Hogares todos activos ocupados", "Nivel", 12226.1, "miles", "hogares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Hogares todos activos en paro", "Variación trimestral", 21.8, "miles", "hogares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Hogares todos activos en paro", "Variación anual", -4.8, "miles", "hogares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Hogares todos activos ocupados", "Variación trimestral", -47.6, "miles", "hogares", "INE EPA 3T 2026"),
        ("EPA 3T 2026", "Hogares todos activos ocupados", "Variación anual", 188.5, "miles", "hogares", "INE EPA 3T 2026"),
    ]
    epa_rows += [("EPA 3T 2026", "Ocupados por sector", k, v, "miles; variación anual", "viviendas familiares", "INE EPA 3T 2026") for k, v in EPA_SECTORS]
    epa_rows += [("EPA 3T 2026", "Tasa de paro por CCAA", k, v, "%", "16+ en viviendas familiares", "INE EPA 3T 2026") for k, v in EPA_CCAA]
    with (folder / "ine-epa-3t-2026-agregados.csv").open("w", encoding="utf-8", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["estudio", "indicador", "categoria", "valor", "unidad", "base", "fuente"])
        w.writerows(epa_rows)
