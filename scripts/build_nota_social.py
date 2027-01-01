#!/usr/bin/env python3
"""Nota de coyuntura: inmigración y coste de la vida (CIS 3594 y Eurobarómetro 106)."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))


def page(layout, pagehero) -> str:
    body = pagehero(
        "Nota de coyuntura · CIS 3594 y Eurobarómetro 106",
        "Inmigración y coste de la vida: dos problemas, dos preguntas.",
        "Qué posición ocupan la inmigración y el coste de la vida cuando se pregunta por el país y cuando se pregunta por lo personal. Dos fuentes, dos formas de preguntar y fechas distintas; no se restan porcentajes entre encuestas.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> Nota de coyuntura',
    ) + '''
<section class="page-section" aria-label="Resumen">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Nota de coyuntura · sin dataset propio</strong><span>CIS 3594 (avance de resultados, campo 1–9 dic 2026) y Eurobarómetro Estándar 106 (campo 29 oct–22 nov 2026). Las cifras se publican con su pregunta, universo y fecha; no se comparan como si fueran la misma encuesta.</span></div></div>
  <p class="lede"><strong>Dos planos.</strong> El CIS 3594 pregunta por los tres principales problemas del país y por los tres que afectan personalmente. El Eurobarómetro 106 pregunta por los dos principales problemas del país (QA3), por los dos personales (QA4) y por los dos de la UE (QA5). Las preguntas no son idénticas y los porcentajes no se restan entre fuentes.</p>
</section>

<section class="page-section" id="inmigracion">
  <div class="sectionhead"><div><p class="eyebrow">01 · Inmigración</p><h2>Problema del país, problema personal.</h2></div><p class="lede">La inmigración ocupa una posición distinta según el plano de la pregunta. Los datos se muestran por separado; la diferencia entre país y persona es descriptiva y no una resta entre encuestas.</p></div>
  <div class="analysis-grid">
    <div class="panel"><h3>CIS 3594 · problema del país</h3><p class="small"><strong>22,0 %</strong> menciona la inmigración entre los tres principales problemas del país (6,3 % primero, 8,9 % segundo, 6,8 % tercero).</p><p class="small">CIS 3594, <strong>avance de resultados</strong> · campo 1–9 dic 2026 · 5.030 entrevistas · ±1,4 % · CATI · ponderación PESO. Pregunta de problemas del país con hasta tres menciones.</p></div>
    <div class="panel"><h3>CIS 3594 · problema personal</h3><p class="small"><strong>9,4 %</strong> menciona la inmigración entre los tres problemas que le afectan personalmente (2,8 % primero, 3,3 % segundo, 3,3 % tercero).</p><p class="small">Misma encuesta y mismo campo · 5.030 entrevistas · ±1,4 %. Pregunta personal con hasta tres menciones; no es una resta respecto al dato del país.</p></div>
    <div class="panel"><h3>Eurobarómetro 106 · país</h3><p class="small">Cómo uno de los dos principales problemas del país (QA3, máximo dos respuestas): <strong>23 % en España</strong> y <strong>14 % en la UE-27</strong> mencionan la inmigración.</p><p class="small">Eurobarómetro Estándar 106 · campo 29 oct–22 nov 2026 · España 1.028 entrevistas; UE-27 26.336. El Eurobarómetro admite dos respuestas; el CIS, tres.</p></div>
    <div class="panel dark"><h3>Eurobarómetro 106 · personal</h3><p class="small">Cómo uno de los dos principales problemas personales (QA4, máximo dos respuestas): <strong>7 % en España</strong> y <strong>5 % en la UE-27</strong> mencionan la inmigración.</p><p class="small">Mismo campo y muestras que QA3; pregunta personal. No se compara con el 9,4 % del CIS como si fueran la misma pregunta: cambian encuesta, redacción y número máximo de respuestas.</p></div>
  </div>
  <div class="note-box"><strong>Cómo leerlo.</strong> En el CIS 3594, la inmigración pasa del 22,0 % como problema del país al 9,4 % como problema personal. En el Eurobarómetro 106, del 23 % al 7 %. Son dos encuestas con preguntas y escalas de respuesta distintas; la caída se describe dentro de cada fuente y no se calcula una diferencia entre fuentes.</div>
  <p class="source-line">Fuentes: <a href="https://www.cis.es/documents/d/guest/es3594mar_A-pdf" target="_blank" rel="noopener">CIS 3594 · avance de resultados (PDF)</a> · <a href="https://data.europa.eu/88u/dataset/s3683_106_2_std106_eng" target="_blank" rel="noopener">Eurobarómetro Estándar 106 · datos</a>.</p>
</section>

<section class="page-section" id="coste-de-la-vida">
  <div class="sectionhead"><div><p class="eyebrow">02 · Coste de la vida</p><h2>El CIS no pregunta con esas palabras.</h2></div><p class="lede">«Coste de la vida» es la categoría del Eurobarómetro 106; el CIS 3594 recoge «crisis económica y problemas de índole económica». No son la misma pregunta y no se equiparan. Los precios se consultan aparte, con el HICP de Eurostat.</p></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Fuente y pregunta</th><th class="num">España</th><th class="num">UE-27</th><th>Campo / base</th></tr></thead><tbody>
    <tr><td>Eurobarómetro 106 · QA3 país: «subida de precios / inflación / coste de la vida» (máx. 2)</td><td class="num"><strong>29 %</strong></td><td class="num">40 %</td><td>29 oct–22 nov 2026 · España 1.028; UE-27 26.336</td></tr>
    <tr><td>Eurobarómetro 106 · QA4 personal: «subida de precios / inflación / coste de la vida» (máx. 2)</td><td class="num"><strong>45 %</strong></td><td class="num">54 %</td><td>29 oct–22 nov 2026 · España 1.028; UE-27 26.336</td></tr>
    <tr><td>CIS 3594 · país: «crisis económica, problemas de índole económica» (top 3)</td><td class="num"><strong>23,3 %</strong></td><td class="num">—</td><td>1–9 dic 2026 · 5.030 entrevistas · ±1,4 %</td></tr>
    <tr><td>CIS 3594 · personal: «crisis económica, problemas de índole económica» (top 3)</td><td class="num"><strong>30,9 %</strong></td><td class="num">—</td><td>1–9 dic 2026 · 5.030 entrevistas · ±1,4 %</td></tr>
    <tr><td>Eurostat · HICP ECOICOP 2, tasa anual (último dato disponible: nov-2026)</td><td class="num"><strong>4,1 %</strong></td><td class="num">3,7 %</td><td>nov-2026 · total · prc_hicp_minr</td></tr>
  </tbody></table></div>
  <div class="note-box"><strong>No mezclar.</strong> «Crisis económica» del CIS y «coste de la vida» del Eurobarómetro no son categorías equivalentes; además, las encuestas usan distinto número máximo de respuestas y distinto método. El HICP de Eurostat mide la variación anual de precios de la cesta de consumo, no cuánta gente menciona el coste de la vida como problema. Las tres cosas se muestran separadas.</div>
  <p class="source-line">Fuentes: <a href="https://www.cis.es/documents/d/guest/es3594mar_A-pdf" target="_blank" rel="noopener">CIS 3594 · avance de resultados (PDF)</a> · <a href="https://data.europa.eu/88u/dataset/s3683_106_2_std106_eng" target="_blank" rel="noopener">Eurobarómetro Estándar 106 · datos</a> · <a href="https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table?lang=en" target="_blank" rel="noopener">Eurostat · prc_hicp_minr</a> (ECOICOP 2, actualización 17-dic-2026). La serie antigua <code>prc_hicp_manr</code> termina en dic-2025 y no se usa aquí.</p>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Límites</p><h2>Lo que esta nota no dice.</h2></div><p class="lede">La precisión también consiste en no convertir dos fuentes distintas en una serie común.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Qué se puede afirmar</h3><ul class="small"><li>En CIS 3594, la inmigración es problema del país para el 22,0 % y personal para el 9,4 %.</li><li>En Eurobarómetro 106, país 23 % y personal 7 % en España; país 14 % y personal 5 % en la UE-27.</li><li>En Eurobarómetro 106, el coste de la vida es problema del país para el 29 % en España y el 40 % en la UE-27; personal, 45 % y 54 %.</li><li>El HICP de Eurostat (ECOICOP 2, total) sitúa la tasa anual en el <strong>4,1 % en España</strong> y el <strong>3,7 % en la UE-27</strong> en noviembre de 2026, último dato disponible.</li></ul></div>
    <div class="panel"><h3>Qué no se puede afirmar</h3><ul class="small"><li>Que el CIS y el Eurobarómetro midan lo mismo con preguntas idénticas.</li><li>Que «crisis económica» del CIS sea «coste de la vida» del Eurobarómetro.</li><li>Que el HICP mida preocupación ciudadana o que las encuestas midan precios.</li><li>Que la diferencia entre país y persona sea una relación causal o una resta entre encuestas.</li></ul></div>
  </div>
  <p class="source-line">Nota de coyuntura OEIP · fuentes citadas con enlace y fecha de campo. No sustituye a los expedientes de <a href="/estudios/vivienda-2026.html">Vivienda 2026</a> ni de <a href="/estudios/ciberseguridad-2026.html">Ciberseguridad 2026</a>.</p>
</section>
</main>'''
    return layout(
        "Inmigración y coste de la vida: dos problemas, dos preguntas",
        "Nota de coyuntura OEIP con CIS 3594 y Eurobarómetro 106 sobre inmigración y coste de la vida: problema del país frente a problema personal, con fechas de campo y límites.",
        body,
        "/estudios.html",
        canonical="/estudios/inmigracion-coste-vida-2026.html",
        date_published="2027-01-01",
        date_modified="2027-01-01",
    )


if __name__ == "__main__":
    from build_web import layout, pagehero
    out = ROOT / "web" / "estudios" / "inmigracion-coste-vida-2026.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(layout, pagehero), encoding="utf-8")
    print(out)
