#!/usr/bin/env python3
"""OEIP · CIS 3587: percepción de vivienda y empleo frente a datos oficiales.

Fuente: CIS 3587 (Barómetro de noviembre de 2026), PDF y XLSX verificados
con SHA-256 en data/raw/cis/3587/. No se usan microdatos: el expediente
trabaja con tabulaciones publicadas y compara solo agregados con INE.
"""
from __future__ import annotations




def stacked_problems_svg() -> str:
    """Gráfico de barras horizontales apiladas: 1.º, 2.º y 3.º problema (CIS 3587)."""
    rows = [
        ("La vivienda", 33.3, 18.1, 8.0, 59.5, "Vivienda: 33,3 % primero; 18,1 % segundo; 8,0 % tercero; total 59,5 %"),
        ("Crisis económica y problemas económicos", 7.2, 9.6, 7.9, 24.7, "Crisis económica: 7,2 %; 9,6 %; 7.9 %; total 24,7 %"),
        ("Calidad del empleo", 4.9, 12.2, 6.8, 23.9, "Calidad del empleo: 4,9 %; 12,2 %; 6,8 %; total 23,9 %"),
        ("Inmigración", 5.7, 9.7, 7.6, 23.1, "Inmigración: 5,7 %; 9,7 %; 7,6 %; total 23,1 %"),
        ("Problemas políticos en general", 6.9, 3.1, 3.2, 13.2, "Problemas políticos: 6,9 %; 3,1 %; 3,2 %; total 13,2 %"),
        ("Sanidad", 1.3, 4.5, 6.9, 12.7, "Sanidad: 1,3 %; 4,5 %; 6,9 %; total 12,7 %"),
        ("El paro", 2.7, 3.6, 2.9, 9.1, "El paro: 2,7 %; 3,6 %; 2,9 %; total 9,1 %"),
    ]
    width, height = 920, 505
    left, label_w, plot_w = 18, 264, 560
    x0 = left + label_w
    row_y0, row_h, bar_h = 102, 45, 24
    colors = ("#123c46", "#4b8a84", "#a8c9c2")
    scale = plot_w / 60.0
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="p3587-title p3587-desc" style="display:block;width:100%;height:auto;min-width:680px;font-family:Inter,system-ui,sans-serif">',
        '<title id="p3587-title">Problemas principales del país (respuesta espontánea, top 3) · CIS 3587 · noviembre 2026</title>',
        '<desc id="p3587-desc">Barras horizontales apiladas de los siete problemas más mencionados: vivienda 59,5 por ciento, crisis económica 24,7, calidad del empleo 23,9, inmigración 23,1, problemas políticos 13,2, sanidad 12,7 y paro 9,1. Cada barra desglosa primera, segunda y tercera mención.</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<text x="18" y="27" font-size="15" font-weight="800" fill="#123c46">Problemas principales del país (respuesta espontánea, top 3)</text>',
        '<text x="18" y="47" font-size="10.5" fill="#556568">CIS 3587 · noviembre 2026 · Base: 8.034 entrevistas CATI · Campo 10–17 nov 2026 · Error ±1,1 %</text>',
    ]
    # legend
    lx = 18
    for label, color in zip(("Primer problema", "Segundo problema", "Tercer problema"), colors):
        parts.append(f'<rect x="{lx}" y="62" width="12" height="12" rx="2" fill="{color}"/>')
        parts.append(f'<text x="{lx+17}" y="72" font-size="10.5" fill="#1e292d">{label}</text>')
        lx += 150 if label == "Primer problema" else 155
    # grid + x ticks
    for tick in range(0, 61, 10):
        x = x0 + tick * scale
        parts.append(f'<line x1="{x:.1f}" y1="86" x2="{x:.1f}" y2="{row_y0 + len(rows)*row_h - 12}" stroke="#e4ddd0" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{row_y0 + len(rows)*row_h + 4}" text-anchor="middle" font-size="10" fill="#556568">{tick} %</text>')
    parts.append(f'<line x1="{x0}" y1="{row_y0 + len(rows)*row_h - 12}" x2="{x0 + plot_w}" y2="{row_y0 + len(rows)*row_h - 12}" stroke="#123c46" stroke-width="1.2"/>')
    for i, (label, first, second, third, total, title) in enumerate(rows):
        y = row_y0 + i * row_h
        parts.append(f'<text x="{x0 - 12}" y="{y + 16}" text-anchor="end" font-size="12" font-weight="{700 if i == 0 else 600}" fill="#1e292d">{label}</text>')
        x = x0
        for value, color in ((first, colors[0]), (second, colors[1]), (third, colors[2])):
            w = value * scale
            parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{color}"><title>{title}</title></rect>')
            if w >= 36:
                txt_color = "#fffdf8" if color != colors[2] else "#123c46"
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 16}" text-anchor="middle" font-size="10" font-weight="700" fill="{txt_color}">{value:.1f} %</text>')
            x += w
        parts.append(f'<text x="{x0 + plot_w + 9:.1f}" y="{y + 16}" font-size="12" font-weight="800" fill="#123c46">{total:.1f} %</text>')
    note_y = row_y0 + len(rows) * row_h + 28
    parts.append(f'<text x="18" y="{note_y}" font-size="10.5" fill="#556568">Cada porcentaje es la proporción que menciona el problema en 1.º, 2.º o 3.º lugar. El total no suma personas distintas.</text>')
    parts.append(f'<text x="18" y="{note_y + 17}" font-size="10.5" fill="#556568">Total top 3 según la tabulación oficial; la suma de segmentos redondeados puede diferir en 0,1 pp.</text>')
    parts.append('</svg>')
    return "".join(parts)


def page(layout, pagehero) -> str:
    body = pagehero(
        "05 · CIS 3587",
        "Vivienda y empleo: lo que percibe la ciudadanía.",
        "El Barómetro de noviembre de 2026 sitúa la vivienda y la calidad del empleo entre los principales problemas del país. Se contrasta esa percepción declarada con los datos oficiales de precios y mercado laboral, sin convertirla en una encuesta de acceso ni en una estimación electoral.",
        "Inicio <span>/</span> Estudios <span>/</span> CIS 3587",
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Documento verificado · análisis con tabulaciones publicadas</strong><span>CIS 3587 · Barómetro de noviembre de 2026 · 8.034 entrevistas · campo 10–17 nov 2026 · CATI · ±1,1 %. PDF y XLSX con SHA-256 comprobado. No se dispone de microdatos en este conjunto documental: no hay cruces individuales.</span></div></div>
  <div class="kpi-grid">
    <div class="kpi"><span class="kpi-label">Muestra</span><strong>8.034</strong><span class="kpi-note">entrevistas CATI</span></div>
    <div class="kpi"><span class="kpi-label">Campo</span><strong>10–17</strong><span class="kpi-note">noviembre 2026</span></div>
    <div class="kpi"><span class="kpi-label">Vivienda · primer problema</span><strong>33,3 %</strong><span class="kpi-note">en el conjunto de España</span></div>
    <div class="kpi"><span class="kpi-label">Vivienda · top 3</span><strong>59,5 %</strong><span class="kpi-note">primer, segundo o tercer problema</span></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · Ficha del documento</p><h2>Qué dice la fuente y qué no.</h2></div><p class="lede">El CIS 3587 es un barómetro de actualidad y percepción. No es una encuesta específica de acceso a la vivienda ni un registro de empleo; sirve para medir la saliencia declarada de los problemas.</p></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Elemento</th><th>Contenido</th></tr></thead><tbody>
    <tr><td>Estudio</td><td>CIS 3587 · Barómetro de noviembre de 2026</td></tr>
    <tr><td>Organismo</td><td>Centro de Investigaciones Sociológicas (CIS)</td></tr>
    <tr><td>Universo</td><td>Población española, ambos sexos, 18 años y más</td></tr>
    <tr><td>Muestra</td><td>8.034 entrevistas realizadas</td></tr>
    <tr><td>Campo</td><td>10–17 de noviembre de 2026</td></tr>
    <tr><td>Modo y error</td><td>CATI · ±1,1 % (95,5 %, p=q, muestreo aleatorio simple)</td></tr>
    <tr><td>Documentos verificados</td><td><a href="https://www.cis.es/documents/d/guest/es3587mar_A-pdf" target="_blank" rel="noopener">Resultados (PDF)</a> · <a href="https://www.cis.es/documents/d/guest/3587-multi_A-xlsx" target="_blank" rel="noopener">Tabulaciones (XLSX)</a></td></tr>
    <tr><td>SHA-256</td><td><span class="hash">6e36865f…330126</span> (PDF) · <span class="hash">38864f9b…6aa667</span> (XLSX) · hashes completos en <a href="/reproducibilidad.html">Cómo se obtuvo</a></td></tr>
    <tr><td>Estado</td><td>Documental verificado · sin microdatos en el conjunto publicado · análisis descriptivo</td></tr>
  </tbody></table></div>
  <p class="source-line">La ficha técnica y el manifiesto están en <code>data/raw/cis/3587/manifest.json</code>. Los originales no se redistribuyen; se enlazan a la fuente oficial.</p>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · Agenda percibida</p><h2>La vivienda lidera; el empleo aparece por calidad, no solo por paro.</h2></div><p class="lede">Pregunta de problemas principales: respuesta espontánea, multirrespuesta y recodificada. Cada porcentaje es la proporción que menciona ese problema en primer, segundo o tercer lugar; la columna total no es una suma de personas distintas.</p></div>
  <div class="viz">{stacked_problems_svg()}<div class="viz-caption"><strong>Problemas principales del país (respuesta espontánea, top 3).</strong> CIS 3587 · noviembre 2026 · Base: 8.034 entrevistas CATI · Campo 10–17 nov 2026 · Error ±1,1 %. Cada porcentaje es la proporción que menciona el problema en 1.º, 2.º o 3.º lugar; el total no suma personas distintas. Fuente: CIS 3587, tabulaciones oficiales.</div></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Problema mencionado</th><th class="num">Primero</th><th class="num">Segundo</th><th class="num">Tercero</th><th class="num">Total top 3</th></tr></thead><tbody>
    <tr><td>La vivienda</td><td class="num">33,3 %</td><td class="num">18,1 %</td><td class="num">8,0 %</td><td class="num"><b>59,5 %</b></td></tr>
    <tr><td>La crisis económica y problemas económicos</td><td class="num">7,2 %</td><td class="num">9,6 %</td><td class="num">7,9 %</td><td class="num">24,7 %</td></tr>
    <tr><td>La calidad del empleo</td><td class="num">4,9 %</td><td class="num">12,2 %</td><td class="num">6,8 %</td><td class="num"><b>23,9 %</b></td></tr>
    <tr><td>La inmigración</td><td class="num">5,7 %</td><td class="num">9,7 %</td><td class="num">7,6 %</td><td class="num">23,1 %</td></tr>
    <tr><td>Los problemas políticos en general</td><td class="num">6,9 %</td><td class="num">3,1 %</td><td class="num">3,2 %</td><td class="num">13,2 %</td></tr>
    <tr><td>La sanidad</td><td class="num">1,3 %</td><td class="num">4,5 %</td><td class="num">6,9 %</td><td class="num">12,7 %</td></tr>
    <tr><td>El paro</td><td class="num">2,7 %</td><td class="num">3,6 %</td><td class="num">2,9 %</td><td class="num">9,1 %</td></tr>
  </tbody></table></div>
  <p class="source-line">CIS 3587 · pregunta de problemas principales (recodificada) · base: 8.034 entrevistas · top 3 = primero + segundo + tercero. Cifras tomadas de la tabulación oficial.</p>
  <div class="two-col" style="margin-top:18px">
    <div class="panel"><h3>Vivienda: más que una mención</h3><p class="small">La vivienda es el primer problema para el <b>33,3 %</b> y aparece en el top 3 para el <b>59,5 %</b>. Cuando se pregunta por el problema que afecta personalmente, la vivienda sube al <b>35,1 %</b> del top 3 y el 15,1 % la sitúa en primer lugar.</p></div>
    <div class="panel"><h3>Empleo: calidad antes que paro</h3><p class="small">La calidad del empleo alcanza el <b>23,9 %</b> en el top 3 (20,5 % en la pregunta personal), por encima del paro como problema general (<b>9,1 %</b>). Es una señal de percepción: no mide temporalidad, salarios ni contratos.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Vivienda</p><h2>Percepción frente a precios, renta y esfuerzo.</h2></div><p class="lede">La encuesta mide preocupación; el IPV mide variación de precios de adquisición; la ECV y el ETCL miden renta y coste salarial. Son tres objetos distintos y no se pueden fundir en una sola cifra.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Lo que aporta el CIS 3587</h3><p class="small">La vivienda es el primer problema para el 33,3 % y está en el top 3 para el 59,5 %; en la pregunta personal, el top 3 es del 35,1 %. Es saliencia declarada, no una tasa de esfuerzo ni una medida de acceso.</p><p class="small">El barómetro no pregunta por renta, alquiler, hipoteca, tenencia ni esfuerzo económico con la precisión necesaria para calcular una ratio. No se usa como si lo hiciera.</p></div>
    <div class="panel"><h3>Lo que aportan los datos oficiales</h3><p class="small">El IPV del INE subió un <b>11,9 %</b> interanual en el 3T 2026 y un <b>2,7 %</b> en el trimestre. En 2024, el IPV general creció más que la renta neta media por hogar; en el 4T 2025, más que el coste salarial: es una señal de presión, no una prueba de causalidad.</p><p class="small"><a href="/estudios/vivienda-2026.html">Vivienda 2026 · precios, renta y territorio</a> contiene la serie y los límites completos.</p></div>
  </div>
  <div class="note-box"><strong>Qué no se puede concluir.</strong> Que la vivienda lidere la agenda no demuestra que el precio cause la preocupación, ni que toda la preocupación sea por compra: el CIS 3587 no desglosa alquiler, hipoteca, acceso o emancipación. Tampoco autoriza a comparar la vivienda con el alquiler retirado del antiguo índice de viaje: aquí no se reintroduce.</div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">04 · Empleo</p><h2>La percepción de precariedad no es una tasa de paro.</h2></div><p class="lede">El CIS 3587 mide preocupación por la calidad del empleo; la EPA mide ocupados, parados y tasa de paro con definiciones estadísticas. Se comparan como capas distintas.</p></div>
  <div class="two-col">
    <div class="panel"><h3>CIS 3587 · percepción</h3><p class="small">La calidad del empleo es el tercer problema más mencionado en el top 3 (<b>23,9 %</b>) y el 20,5 % lo lleva al top 3 de los problemas personales. El paro, como problema general, queda en <b>9,1 %</b> del top 3 (5,9 % en personal).</p><p class="small">No hay en esta fuente una tasa de temporalidad, salario o precariedad objetiva: es una opinión declarada.</p></div>
    <div class="panel"><h3>EPA 3T 2026 · mercado de trabajo</h3><p class="small">La EPA registra <b>22.852.600</b> ocupados y <b>2.591.200</b> parados, con una tasa de paro del <b>10,18 %</b>. En el trimestre, la ocupación sube en 73.600 personas y el paro en 95.900; en un año, la ocupación crece en 465.500 personas.</p><p class="small"><a href="/estudios/epa-3t-2026.html">EPA 3T 2026 · empleo, paro y hogares</a> detalla definiciones, tablas y límites.</p></div>
  </div>
  <div class="note-box"><strong>Qué no se puede concluir.</strong> La EPA no es un registro administrativo y sus definiciones de ocupado y parado no coinciden con la percepción de «calidad del empleo» ni con el paro registrado del SEPE. No se cruzan encuestas individualmente ni se infiere que una variación de la EPA explique la percepción del CIS.</div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">05 · Límites y uso</p><h2>Lo que este expediente no es.</h2></div></div>
  <div class="two-col">
    <div class="panel"><h3>No es</h3><ul class="small"><li>Una encuesta de acceso a la vivienda ni de esfuerzo económico.</li><li>Una estimación electoral ni una evaluación del 29N.</li><li>Un cruce individual con INE, EPA o registros administrativos.</li><li>Una serie temporal: es un corte del 10–17 de noviembre de 2026.</li></ul></div>
    <div class="panel"><h3>Uso responsable</h3><ul class="small"><li>Citar la pregunta, la base y el campo; no aislar el porcentaje de su contexto.</li><li>Separar percepción de dato oficial y no presentar la primera como causalidad.</li><li>No usar microdatos inexistentes ni simular cruces que la fuente no permite.</li><li>Enlazar la fuente original del CIS y los análisis de vivienda y empleo de OEIP.</li></ul></div>
  </div>
  <p class="source-line">Este expediente no duplica <a href="/estudios/vivienda-2026.html">Vivienda 2026</a> ni <a href="/estudios/epa-3t-2026.html">EPA 3T 2026</a>: añade la capa de percepción del CIS 3587 y declara la distancia entre ambas. Ficha documental: <a href="/fichas.html">Fichas técnicas</a> · trazabilidad: <a href="/reproducibilidad.html">Cómo se obtuvo</a> · datos: <a href="/datos.html">Datos y descargas</a>.</p>
</section>
</main>'''
    return layout(
        "CIS 3587 · vivienda y empleo en la agenda pública",
        "Análisis del CIS 3587: vivienda y calidad del empleo en la percepción ciudadana, contrastadas con IPV, ECV, ETCL y EPA. Sin microdatos ni causalidad.",
        body,
        "/estudios.html",
        canonical="/estudios/cis-3587.html",
        og_image="/assets/og/cis-3587.png",
        date_published="2026-12-19",
        date_modified="2026-12-19",
    )
