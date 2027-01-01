#!/usr/bin/env python3
"""OEIP · Confianza, seguridad y desinformación.

Diseño integrado en la plantilla OEIP (sin JS en los gráficos). Todos los datos
viven en el bloque DATA; si se cambia un valor y se ejecuta build_web.py se
regeneran barras, tablas plegables, diferencias y lecturas.
"""
from __future__ import annotations

from html import escape

# ---------------------------------------------------------------- DATOS
CIS = {
    "actitud": [
        ("P11", "Cree que hay partidos que usan la desinformación", 91.7),
        ("P2", "Percibe muchos bulos circulando en España", 91.1),
        ("P6", "Código obligatorio contra la desinformación para plataformas", 88.0),
        ("P4", "Regular y sancionar más la difusión de bulos", 86.0),
        ("P3", "La desinformación es una amenaza para la democracia", 85.1),
        ("P5", "Hacen falta verificadores de datos", 84.3),
        ("P1", "Le preocupan las noticias falsas y los bulos", 81.9),
    ],
    "efectos": [
        ("P7_1", "Manipular la opinión pública", 90.9),
        ("P7_4", "Crear polarización política", 86.5),
        ("P7_3", "Generar conflictos de convivencia", 86.0),
        ("P7_2", "Erosionar la estabilidad de las instituciones", 79.7),
    ],
    "riesgos": [
        ("P12_2", "Convivencia", 83.2),
        ("P12_4", "Seguridad ciudadana", 77.7),
        ("P12_5", "Democracia", 77.3),
        ("P12_1", "Salud", 75.0),
        ("P12_3", "Medio ambiente", 65.3),
    ],
}
P9 = 6.5
P11A = [("VOX", 34.2, 31.4), ("PSOE", 23.7, 21.7), ("PP", 7.7, 7.0)]
EUROSTAT = {
    "medidas": [
        ("Al menos 3 medidas de seguridad TIC", 71.66, 76.47),
        ("Al menos 5 medidas de seguridad TIC", 47.16, 56.85),
        ("Documentos sobre medidas o procedimientos", 30.72, 35.50),
        ("Conciencian al personal sobre sus obligaciones", 57.14, 59.97),
        ("Copia de seguridad en ubicación separada o nube", 80.10, 79.23),
        ("Autenticación con contraseña fuerte", 82.54, 83.69),
        ("Evaluación de riesgos TIC", 25.66, 34.10),
        ("Pruebas de seguridad TIC", 30.66, 34.64),
    ],
    # Encuesta 2024; los incidentes se refieren al año anterior (2023).
    "incidentes": [
        ("Algún incidente de seguridad TIC con consecuencias", 15.88, 21.54),
        ("Servicios no disponibles por ataque externo", 3.57, 3.43),
        ("Destrucción o corrupción de datos (malware, intrusión)", 2.47, 1.89),
        ("Revelación de datos confidenciales", 1.22, 1.57),
    ],
}

# ---------------------------------------------------------------- CSS (ámbito .cs)
RAW_CSS = r"""
.cs{color-scheme:light dark;--bg:#eef2f2;--surface:#fff;--ink:#14262b;--ink2:#566a70;--line:#dbe3e4;--track:#e6ecee;--brand:#123c46;--brand-ink:#fff;--series:#257de0;--series-ink:#1757ac;--ref:#8a979b;--accent-soft:#e8f1fc;--r:14px;--shadow:0 1px 2px rgba(18,60,70,.06),0 6px 20px rgba(18,60,70,.05)}
@media (prefers-color-scheme:dark){.cs{--bg:#0d1a1e;--surface:#142328;--ink:#e8f0f1;--ink2:#9fb2b7;--line:#243a41;--track:#223940;--brand:#0a2a32;--series:#338ced;--series-ink:#84b9f3;--ref:#7d8d92;--accent-soft:#162f44;--shadow:none}}
.cs *{box-sizing:border-box}
.cs a{color:var(--series-ink)}
.cs{background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:20px;padding:22px 22px 26px;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.cs .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:0 0 28px;padding:0;list-style:none}
.cs .kpi{background:var(--surface);border-radius:var(--r);padding:18px 18px 16px;box-shadow:var(--shadow);border:1px solid var(--line)}
.cs .kpi .src{font-size:.7rem;letter-spacing:.08em;text-transform:uppercase;color:var(--ink2);margin:0 0 8px}
.cs .kpi .big{font-size:2.5rem;line-height:1;font-weight:750;letter-spacing:-.02em;font-variant-numeric:tabular-nums;margin:0}
.cs .kpi .big small{font-size:1.1rem;font-weight:600;color:var(--ink2);margin-left:2px}
.cs .kpi p.txt{margin:8px 0 12px;font-size:.88rem;color:var(--ink2);line-height:1.4}
.cs .meter{height:6px;border-radius:3px;background:var(--track);overflow:hidden;position:relative}
.cs .meter i{position:absolute;inset:0 auto 0 0;background:var(--series);border-radius:0 3px 3px 0}
.cs .meter i.ref{background:var(--ref);height:100%;opacity:.55}
.cs .kpi .duo{display:flex;gap:14px;align-items:baseline}
.cs .kpi .duo .big{font-size:2.2rem}
.cs .kpi .duo span.vs{font-size:.8rem;color:var(--ink2)}
.cs h2{font-size:1.35rem;margin:36px 0 4px;letter-spacing:-.01em;color:var(--ink)}
.cs .sub{color:var(--ink2);margin:0 0 16px;max-width:70ch;font-size:.95rem}
.cs .grid3{display:grid;grid-template-columns:1.25fr 1fr;gap:16px;align-items:start}
.cs .card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:20px;box-shadow:var(--shadow)}
.cs .card h3{margin:0 0 2px;font-size:1rem;color:var(--ink)}
.cs .card .cap{margin:0 0 14px;color:var(--ink2);font-size:.82rem}
.cs .stack{display:grid;gap:16px}
.cs .grid2{margin-top:16px;grid-template-columns:1fr 1fr}
.cs .bars,.cs .dumb{list-style:none;margin:0;padding:0}
.cs .bars li{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr) 58px;gap:10px;align-items:center;padding:7px 6px;border-radius:8px;position:relative}
.cs .b-label{font-size:.86rem;line-height:1.3}
.cs .b-label em{font-style:normal;font-size:.68rem;font-weight:700;color:var(--ink2);margin-right:7px;letter-spacing:.04em}
.cs .b-track{height:10px;background:var(--track);border-radius:0 5px 5px 0;overflow:hidden}
.cs .b-fill{display:block;height:100%;background:var(--series);border-radius:0 4px 4px 0;min-width:2px}
.cs .b-val{text-align:right;font-variant-numeric:tabular-nums;font-size:.9rem;color:var(--ink)}
.cs [data-tip]{cursor:default;outline:none;position:relative}
.cs [data-tip]:hover,.cs [data-tip]:focus-visible{background:var(--accent-soft)}
.cs [data-tip]:hover::after,.cs [data-tip]:focus-visible::after{content:attr(data-tip);position:absolute;left:8px;bottom:calc(100% - 2px);z-index:5;max-width:min(380px,88vw);background:var(--ink);color:var(--surface);font-size:.78rem;line-height:1.35;padding:7px 10px;border-radius:7px;pointer-events:none;box-shadow:0 6px 18px rgba(0,0,0,.25)}
.cs .callout{display:flex;gap:16px;align-items:center;margin-top:6px}
.cs .callout .big{font-size:2.4rem;font-weight:750;color:var(--series-ink);font-variant-numeric:tabular-nums;line-height:1}
.cs .callout p{margin:0;font-size:.88rem;color:var(--ink2)}
.cs .warn{font-size:.8rem;color:var(--ink2);border-left:3px solid var(--ref);padding:2px 0 2px 10px;margin:12px 0 0}
.cs .legend{display:flex;gap:18px;font-size:.82rem;color:var(--ink2);margin:0 0 10px;flex-wrap:wrap}
.cs .legend i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:6px;vertical-align:-1px}
.cs .legend .es{background:var(--series)}
.cs .legend .eu{background:var(--surface);border:2px solid var(--ref)}
.cs .dumb li{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1.6fr) 96px 66px;gap:12px;align-items:center;padding:8px 6px;border-radius:8px;position:relative}
.cs .d-label{font-size:.86rem;line-height:1.3}
.cs .d-track{position:relative;height:16px;background:linear-gradient(90deg,var(--line) 1px,transparent 1px) 0 0/25% 100%;border-bottom:1px solid var(--line)}
.cs .d-link{position:absolute;top:7px;height:2px;background:var(--ref);opacity:.7}
.cs .d-dot{position:absolute;top:2px;width:12px;height:12px;margin-left:-6px;border-radius:50%;box-sizing:border-box}
.cs .d-dot.es{background:var(--series);border:2px solid var(--surface);z-index:2}
.cs .d-dot.eu{background:var(--surface);border:2px solid var(--ref);z-index:1}
.cs .d-vals{font-size:.82rem;color:var(--ink2);font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.cs .d-vals b{color:var(--ink)}
.cs .d-vals i{font-style:normal;font-size:.7rem}
.cs .d-gap{font-size:.78rem;font-weight:650;text-align:right;font-variant-numeric:tabular-nums;color:var(--ink2)}
.cs .d-axis{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1.6fr) 96px 66px;gap:12px;padding:0 6px;font-size:.68rem;color:var(--ink2)}
.cs .d-axis .ax{position:relative;height:14px}
.cs .d-axis .ax span{position:absolute;transform:translateX(-50%)}
.cs .d-axis .ax span:first-child{transform:none}
.cs .d-axis .ax span:last-child{transform:translateX(-100%)}
.cs .takeaways{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:16px}
.cs .take{background:var(--accent-soft);border-radius:12px;padding:14px 16px;font-size:.88rem}
.cs .take b{display:block;font-size:1.25rem;margin-bottom:2px;font-variant-numeric:tabular-nums;color:var(--series-ink)}
.cs details.tv{margin-top:14px;border-top:1px solid var(--line);padding-top:10px;font-size:.84rem}
.cs details.tv summary{cursor:pointer;color:var(--series-ink);font-weight:600}
.cs .tv-wrap{overflow-x:auto;margin-top:8px}
.cs table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}
.cs caption{text-align:left;color:var(--ink2);padding-bottom:6px}
.cs th,.cs td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left}
.cs th{color:var(--ink2);font-weight:600;font-size:.76rem}
.cs .limits{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;list-style:none;margin:0;padding:0}
.cs .limits li{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 14px 12px 40px;font-size:.88rem;position:relative}
.cs .limits li::before{content:"!";position:absolute;left:12px;top:12px;width:20px;height:20px;border-radius:50%;background:var(--track);color:var(--ink2);font-weight:700;font-size:.8rem;text-align:center;line-height:20px}
.cs .links{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}
.cs .links a{display:inline-block;padding:8px 14px;border:1px solid var(--line);border-radius:99px;background:var(--surface);text-decoration:none;font-size:.86rem;font-weight:600}
.cs .links a:hover{border-color:var(--series)}
@media (max-width:860px){.cs .grid3.grid2{grid-template-columns:1fr}.cs .kpis{grid-template-columns:repeat(2,1fr)}.cs .grid3{grid-template-columns:1fr}.cs .takeaways,.cs .limits{grid-template-columns:1fr}}
@media (max-width:620px){.cs .bars li{grid-template-columns:1fr 54px}.cs .bars .b-label{grid-column:1/3}.cs .bars .b-track{grid-column:1}.cs .dumb li{grid-template-columns:1fr auto}.cs .d-label{grid-column:1/3}.cs .d-track{grid-column:1/3}.cs .d-vals{text-align:left}.cs .d-axis{display:none}}
@media (forced-colors:active){.cs .b-fill,.cs .d-dot.es{forced-color-adjust:none;background:Highlight}}
@media print{.cs{border:0;padding:0;background:none}.cs .card,.cs .kpi{box-shadow:none}}
"""


def f(v, d=1):
    return f"{v:.{d}f}".replace(".", ",")


def pct(v, d=1):
    return f"{f(v, d)}\u00a0%"


def bars(rows):
    out = ['<ul class="bars">']
    for code, label, v in rows:
        tip = f"{code} · {label}: {pct(v)}"
        out.append(
            f'<li data-tip="{escape(tip)}" tabindex="0">'
            f'<span class="b-label"><em>{code}</em>{escape(label)}</span>'
            f'<span class="b-track" aria-hidden="true"><span class="b-fill" style="width:{v}%"></span></span>'
            f'<strong class="b-val">{pct(v)}</strong></li>'
        )
    out.append("</ul>")
    return "".join(out)


def table(headers, rows, caption):
    h = "".join(f"<th scope='col'>{escape(x)}</th>" for x in headers)
    b = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return (
        '<details class="tv"><summary>Ver como tabla</summary>'
        f'<div class="tv-wrap"><table><caption>{escape(caption)}</caption>'
        f"<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div></details>"
    )


def dumbbell(rows, scale_max):
    out = ['<ul class="dumb">']
    for label, es, ue in rows:
        gap = es - ue
        lo, hi = sorted([es, ue])
        sign = "+" if gap > 0 else "−" if gap < 0 else ""
        gtxt = f"{sign}{f(abs(gap))} pp"
        tip = f"{label}: España {pct(es, 2)} · UE-27 {pct(ue, 2)} · diferencia {gtxt}"
        out.append(
            f'<li data-tip="{escape(tip)}" tabindex="0">'
            f'<span class="d-label">{escape(label)}</span>'
            '<span class="d-track" aria-hidden="true">'
            f'<span class="d-link" style="left:{lo / scale_max * 100}%;width:{(hi - lo) / scale_max * 100}%"></span>'
            f'<span class="d-dot eu" style="left:{ue / scale_max * 100}%"></span>'
            f'<span class="d-dot es" style="left:{es / scale_max * 100}%"></span></span>'
            f'<span class="d-vals"><b>{f(es)}</b> <i>vs</i> {f(ue)}</span>'
            f'<span class="d-gap {"neg" if gap < 0 else "pos"}">{gtxt}</span></li>'
        )
    out.append("</ul>")
    return "".join(out)


def axis(max_v):
    step = 25 if max_v > 50 else 10
    ticks = "".join(f'<span style="left:{t / max_v * 100}%">{t}</span>' for t in range(0, int(max_v) + 1, step))
    return f'<div class="d-axis" aria-hidden="true"><span class="sp"></span><span class="ax">{ticks}</span><span class="sp2"></span></div>'


def page(layout, pagehero, esc) -> str:
    med = EUROSTAT["medidas"]
    inc = EUROSTAT["incidentes"]
    kpis = f"""
<ul class="kpis">
 <li class="kpi"><p class="src">CIS 3563 · P2</p><p class="big">91,1<small>%</small></p>
  <p class="txt">percibe que circulan muchos bulos en España</p><div class="meter"><i style="width:91.1%"></i></div></li>
 <li class="kpi"><p class="src">CIS 3563 · P3</p><p class="big">85,1<small>%</small></p>
  <p class="txt">ve la desinformación como amenaza para la democracia</p><div class="meter"><i style="width:85.1%"></i></div></li>
 <li class="kpi"><p class="src">CIS 3563 · P9</p><p class="big">6,5<small>%</small></p>
  <p class="txt">dice reenviar sin dudar de la veracidad, siempre o casi siempre</p><div class="meter"><i style="width:6.5%"></i></div></li>
 <li class="kpi"><p class="src">Eurostat · encuesta 2024 · incidentes 2023</p>
  <div class="duo"><p class="big">{f(inc[0][1])}<small>%</small></p><span class="vs">España</span></div>
  <p class="txt">con incidentes TIC con consecuencias en 2023; UE-27: {pct(inc[0][2])}</p>
  <div class="meter"><i class="ref" style="width:{inc[0][2]}%"></i><i style="width:{inc[0][1]}%"></i></div></li>
</ul>"""

    s1 = f"""
<h2>Qué percibe la población sobre la desinformación</h2>
<p class="sub">CIS 3563 · «Desinformación y humor» (mayo 2026; 3.493 entrevistas; CATI; ±1,7 %). Porcentajes de respuesta afirmativa o «mucho + bastante». Son percepciones declaradas, no mediciones de exposición real.</p>
<div class="grid3">
 <section class="card"><h3>Actitud y apoyo a medidas</h3><p class="cap">Ordenado de mayor a menor</p>
  {bars(CIS['actitud'])}
  {table(['Código','Pregunta','%'],[(c,l,pct(v)) for c,l,v in CIS['actitud']],'CIS 3563 · actitud y regulación')}
 </section>
 <div class="stack">
  <section class="card"><h3>Efectos atribuidos a la desinformación</h3><p class="cap">P7 · en qué medida contribuye a…</p>
   {bars(CIS['efectos'])}
   {table(['Código','Efecto','%'],[(c,l,pct(v)) for c,l,v in CIS['efectos']],'CIS 3563 · efectos')}
  </section>
  <section class="card"><h3>Ámbitos en riesgo</h3><p class="cap">P12 · riesgo para…</p>
   {bars(CIS['riesgos'])}
   {table(['Código','Ámbito','%'],[(c,l,pct(v)) for c,l,v in CIS['riesgos']],'CIS 3563 · riesgos')}
  </section>
 </div>
</div>
<div class="grid3 grid2">
 <section class="card"><h3>Comportamiento declarado</h3><p class="cap">P9 · reenvío de mensajes sin verificar</p>
  <div class="callout"><span class="big">{pct(P9)}</span><p>reenvía mensajes sin dudar de su veracidad siempre o casi siempre. Es respuesta declarada: puede infraestimar la conducta real.</p></div>
  <div class="meter" style="margin-top:14px"><i style="width:{P9}%"></i></div>
 </section>
 <section class="card"><h3>¿Qué partido usa más la desinformación?</h3><p class="cap">P11a · percepción declarada, base: 3.202 personas que creen que hay partidos que lo hacen</p>
  <ul class="bars">{''.join(
      f'<li data-tip="{escape(n)}: {pct(b)} sobre la base; {pct(t)} sobre el total" tabindex="0"><span class="b-label">{escape(n)}</span><span class="b-track" aria-hidden="true"><span class="b-fill" style="width:{b}%"></span></span><strong class="b-val">{pct(b)}</strong></li>'
      for n, b, t in P11A)}</ul>
  <p class="warn">Percepciones de la ciudadanía, no atribuciones verificadas. Sobre el total de la muestra: {', '.join(f'{n} {pct(t)}' for n, b, t in P11A)}.</p>
  {table(['Partido','% sobre base','% sobre total'],[(n,pct(b),pct(t)) for n,b,t in P11A],'CIS 3563 · P11a')}
 </section>
</div>"""

    def eu_block(title, cap, rows, mx):
        return (
            f'<section class="card" style="margin-top:16px"><h3>{title}</h3><p class="cap">{cap}</p>'
            '<div class="legend"><span><i class="es"></i>España</span><span><i class="eu"></i>UE-27</span><span>Diferencia en puntos porcentuales (pp)</span></div>'
            f"{axis(mx)}{dumbbell(rows, mx)}"
            f"{table(['Indicador','España','UE-27','Dif. (pp)'], [(l, pct(e, 2), pct(u, 2), f(e - u, 2)) for l, e, u in rows], title)}</section>"
        )

    gap_med = {l: e - u for l, e, u in med}
    s2 = f"""
<h2>Ciberseguridad empresarial: España frente a la UE-27</h2>
<p class="sub">Eurostat, empresas de 10 o más empleados (% de empresas). Medidas: encuesta 2024. Incidentes: encuesta 2024, año anterior (2023). Mide medidas declaradas por empresas, no población, y no se cruza con el CIS.</p>
<div class="takeaways">
 <div class="take"><b>{f(abs(gap_med['Al menos 5 medidas de seguridad TIC']))} pp</b>menos empresas españolas usan 5 o más medidas de seguridad que la media UE.</div>
 <div class="take"><b>{f(abs(gap_med['Evaluación de riesgos TIC']))} pp</b>de distancia en evaluación de riesgos TIC, la segunda mayor brecha de las medidas analizadas.</div>
 <div class="take"><b>{f(abs(inc[0][1]-inc[0][2]))} pp</b>menos incidentes con consecuencias declarados (2023). No equivale a más seguridad: puede reflejar menor detección.</div>
</div>
{eu_block('Medidas de seguridad TIC', 'Encuesta 2024 · más a la derecha = mayor adopción', med, 100)}
{eu_block('Incidentes con consecuencias', 'Encuesta 2024 · incidentes del año anterior (2023) · menos a la derecha = menos incidentes declarados', inc, 25)}"""

    limits = """
<h2>Límites de lectura</h2>
<ul class="limits">
 <li>El CIS 3563 mide percepciones sobre desinformación. No incluye ciberestafas ni IA ni confianza en medios o instituciones, y no es una estimación electoral. La confianza institucional está en <a href="/estudios/cis-3586.html">CIS 3586</a>.</li>
 <li>Eurostat mide medidas declaradas por empresas, no población. No se cruza con el CIS.</li>
 <li>Eurostat: las medidas son de la encuesta de 2024. Los incidentes de la encuesta de 2024 se refieren al año anterior (2023), según Statistics Explained. La API etiqueta ambos como 2024; aquí se explicita el periodo de referencia.</li>
 <li>El Flash Eurobarómetro 584 está pendiente de verificación y no se publican cifras suyas. La confianza institucional (CIS 3586) está en otra página.</li>
</ul>"""

    sources = """
<h2>Fuentes y datos</h2>
<ul class="links">
 <li><a href="https://www.cis.es/documents/d/guest/es3563marMT_a-pdf" target="_blank" rel="noopener">CIS 3563 · marginales y ficha técnica (PDF)</a></li>
 <li><a href="https://www.cis.es/documents/d/guest/es3563sdMT_a-pdf" target="_blank" rel="noopener">CIS 3563 · tabulación sociodemográfica (PDF)</a></li>
 <li><a href="https://ec.europa.eu/eurostat/databrowser/view/isoc_cisce_ra/default/table" target="_blank" rel="noopener">Eurostat isoc_cisce_ra</a></li>
 <li><a href="https://ec.europa.eu/eurostat/databrowser/view/isoc_cisce_ic/default/table" target="_blank" rel="noopener">Eurostat isoc_cisce_ic</a></li>
 <li><a href="/data/v1/cis-3563-agregados.csv" download>CSV agregado CIS 3563</a></li>
 <li><a href="/data/v1/eurostat-ict-security-2024.csv" download>CSV agregado Eurostat</a></li>
 <li><a href="/estudios/cis-3586.html">CIS 3586 · confianza institucional</a></li>
</ul>
<p class="source-line" style="margin-top:14px">Ficha y trazabilidad: CIS 3563, «Desinformación y humor»; PDF con SHA-256 <span class="hash">d20a6cbd…110f81</span> (marginales) y <span class="hash">f60c38e0…31a382</span> (sociodemográficas) en <code>data/raw/cis/3563/manifest.json</code> · datos Eurostat descargados de la API oficial (actualización 2026-06-15). Los originales no se redistribuyen.</p>"""

    body = pagehero(
        "Nuevo · Análisis",
        "Confianza, seguridad y desinformación.",
        "Lo que dice la ciudadanía sobre los bulos (CIS 3563) junto al estado de la ciberseguridad empresarial (Eurostat), con cada cifra trazable a su fuente y su periodo.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> Confianza, seguridad y desinformación',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Fuentes separadas · periodo explícito</strong><span>CIS 3563: PDF oficiales descargados y hasheados. Eurostat: medidas 2024 e incidentes de la encuesta 2024 referidos a 2023. Flash EB 584 pendiente de verificación; sin cifras publicadas.</span></div></div>
  <div class="cs">
  {kpis}
  {s1}
  {s2}
  {limits}
  {sources}
  </div>
</section>
<style>{RAW_CSS}</style>
</main>'''
    return layout(
        "Confianza, seguridad y desinformación · OEIP",
        "CIS 3563 sobre desinformación y Eurostat sobre seguridad TIC en empresas: KPIs, gráficos accesibles, comparativa España/UE-27, fuentes, periodos y límites.",
        body,
        "/estudios.html",
        canonical="/estudios/confianza-seguridad.html",
        og_image="/assets/og/oeip.png",
        date_published="2026-12-20",
        date_modified="2026-12-20",
    )
