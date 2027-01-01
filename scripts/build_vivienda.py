#!/usr/bin/env python3
"""Análisis OEIP de vivienda: IPV 3T 2026, renta de los hogares y coste salarial.

No se calcula una tasa de esfuerzo ni un precio €/m²: el IPV es un índice y no
se publica aquí un nivel de precio. Las comparaciones de precios y renta se
hacen para el mismo periodo (IPV/renta de 2024 y coste salarial/IPV del 4T 2025) y se declaran sus límites.
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ine" / "vivienda-2026"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fmt(value: float | None, decimals: int = 1) -> str:
    if value is None:
        return "—"
    return f"{value:.{decimals}f}".replace(".", ",")


def load(name: str) -> list[dict]:
    return json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))


def row(rows: list[dict], name: str) -> dict:
    for item in rows:
        if item["Nombre"].strip() == name.strip():
            return item
    raise KeyError(name)


def value(rows: list[dict], name: str, year: int, period: int | None = None) -> float | None:
    item = row(rows, name)
    for point in item.get("Data", []):
        if point["Anyo"] == year and (period is None or point["FK_Periodo"] == period):
            return float(point["Valor"])
    return None


def period_label(period: int) -> str:
    return {19: "T1", 20: "T2", 21: "T3", 22: "T4", 28: "anual"}.get(period, str(period))


def clean_geo(name: str) -> str:
    names = {
        "Total Nacional": "España",
        "Nacional": "España",
        "Asturias, Principado de": "Asturias",
        "Balears, Illes": "Illes Balears",
        "Castilla - La Mancha": "Castilla-La Mancha",
        "Madrid, Comunidad de": "Madrid",
        "Murcia, Región de": "Murcia",
        "Navarra, Comunidad Foral de": "Navarra",
        "Rioja, La": "La Rioja",
    }
    return names.get(name, name)


def source_names(items: list[dict]) -> list[str]:
    out = []
    for item in items:
        name = item["Nombre"].split(". ")[0]
        if name not in out:
            out.append(name)
    return out


def metrics() -> dict:
    ipv_q = load("ipv-79563")
    ipv_a = load("ipv-79540")
    ecv = load("ecv-49146")
    etcl = load("etcl-6038")

    national = {
        "general_2026": value(ipv_q, "Nacional. General. Variación anual.", 2026, 21),
        "general_trim_2026": value(ipv_q, "Nacional. General. Variación trimestral.", 2026, 21),
        "nueva_2026": value(ipv_q, "Nacional. Vivienda nueva. Variación anual.", 2026, 21),
        "nueva_trim_2026": value(ipv_q, "Nacional. Vivienda nueva. Variación trimestral.", 2026, 21),
        "usada_2026": value(ipv_q, "Nacional. Vivienda segunda mano. Variación anual.", 2026, 21),
        "usada_trim_2026": value(ipv_q, "Nacional. Vivienda segunda mano. Variación trimestral.", 2026, 21),
        "general_2025": value(ipv_a, "Nacional. Variación anual. General.", 2025),
        "nueva_2025": value(ipv_a, "Nacional. Variación anual. Vivienda nueva.", 2025),
        "usada_2025": value(ipv_a, "Nacional. Variación anual. Vivienda segunda mano.", 2025),
        "general_2024": value(ipv_a, "Nacional. Variación anual. General.", 2024),
        "nueva_2024": value(ipv_a, "Nacional. Variación anual. Vivienda nueva.", 2024),
        "usada_2024": value(ipv_a, "Nacional. Variación anual. Vivienda segunda mano.", 2024),
        "renta_2024": value(ecv, "Total Nacional. Renta neta media por hogar. Base 2013.", 2025),
        "renta_2023": value(ecv, "Total Nacional. Renta neta media por hogar. Base 2013.", 2024),
    }
    national["renta_growth"] = 100 * (national["renta_2024"] / national["renta_2023"] - 1)
    national["gap_renta"] = national["general_2024"] - national["renta_growth"]

    salary_row = next(
        item for item in etcl
        if "Industria, construcción y servicios" in item["Nombre"]
        and "Coste salarial total" in item["Nombre"]
        and "Total Nacional" in item["Nombre"]
        and "Ambas jornadas" in item["Nombre"]
    )
    salary = {p["Anyo"]: float(p["Valor"]) for p in salary_row["Data"] if p["FK_Periodo"] == 22}
    national["salario_2025"] = salary.get(2025)
    national["salario_2024"] = salary.get(2024)
    national["salario_growth"] = 100 * (national["salario_2025"] / national["salario_2024"] - 1)
    national["ipv_q4_2025"] = value(ipv_q, "Nacional. General. Variación anual.", 2025, 22)
    national["gap_salario"] = national["ipv_q4_2025"] - national["salario_growth"]

    quarterly = []
    for year in (2024, 2025, 2026):
        for period in (19, 20, 21, 22):
            if year == 2026 and period > 21:
                continue
            q = {
                "label": f"{year} {period_label(period)}",
                "general": value(ipv_q, "Nacional. General. Variación anual.", year, period),
                "nueva": value(ipv_q, "Nacional. Vivienda nueva. Variación anual.", year, period),
                "usada": value(ipv_q, "Nacional. Vivienda segunda mano. Variación anual.", year, period),
            }
            if q["general"] is not None:
                quarterly.append(q)

    regions = []
    for geo in source_names(ipv_q):
        if geo in {"Nacional", "Total Nacional"}:
            continue
        latest = value(ipv_q, f"{geo}. General. Variación anual.", 2026, 21)
        p2025 = value(ipv_a, f"{geo}. Variación anual. General.", 2025)
        p2024 = value(ipv_a, f"{geo}. Variación anual. General.", 2024)
        income24 = value(ecv, f"{geo}. Renta neta media por hogar. Base 2013.", 2025)
        income23 = value(ecv, f"{geo}. Renta neta media por hogar. Base 2013.", 2024)
        income_growth = 100 * (income24 / income23 - 1) if income24 and income23 else None
        gap = p2024 - income_growth if p2024 is not None and income_growth is not None else None
        regions.append({
            "geo": clean_geo(geo),
            "ipv_2026": latest,
            "ipv_2025": p2025,
            "ipv_2024": p2024,
            "renta_2024": income24,
            "renta_growth": income_growth,
            "gap": gap,
        })
    regions.sort(key=lambda item: item["ipv_2026"] if item["ipv_2026"] is not None else -999, reverse=True)
    regions_gap = sorted(regions, key=lambda item: item["gap"] if item["gap"] is not None else -999, reverse=True)
    return {"national": national, "quarterly": quarterly, "regions": regions, "regions_gap": regions_gap}


def line_svg(series: list[dict], width: int = 760, height: int = 330) -> str:
    labels = [item["label"] for item in series]
    keys = [("general", "General", "#123c46"), ("nueva", "Vivienda nueva", "#2f7d62"), ("usada", "Segunda mano", "#a55b32")]
    left, right, top, bottom = 48, 18, 30, 62
    plot_w, plot_h = width - left - right, height - top - bottom
    ymin, ymax = 0, 16
    def y(v: float) -> float:
        return top + plot_h - (v - ymin) / (ymax - ymin) * plot_h
    def x(i: int) -> float:
        return left + (plot_w * i / max(1, len(series) - 1))
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Evolución de la variación anual del IPV por tipo de vivienda">',
        '<title>Variación anual del IPV, 2024–2026</title>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
    ]
    for tick in range(0, 17, 4):
        yy = y(tick)
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="#e7dfd2"/>')
        parts.append(f'<text x="8" y="{yy+4:.1f}" font-size="11" fill="#69777a">{tick} %</text>')
    for i, label in enumerate(labels):
        if i % 2 == 0 or i == len(labels) - 1:
            parts.append(f'<text x="{x(i):.1f}" y="{height-35}" text-anchor="middle" font-size="9" fill="#69777a">{esc(label)}</text>')
    for key, label, color in keys:
        points = [(x(i), y(item[key])) for i, item in enumerate(series) if item.get(key) is not None]
        if not points:
            continue
        path = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="3"/>')
        for px, py in points:
            parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="{color}"/>')
        parts.append(f'<text x="{width-right}" y="{top+10+keys.index((key,label,color))*19}" text-anchor="end" font-size="11" font-weight="700" fill="{color}">{label}</text>')
    parts.append(f'<text x="{left}" y="{top-8}" font-size="10" fill="#69777a">Variación anual (%)</text>')
    parts.append("</svg>")
    return "".join(parts)


def bar_svg(items: list[tuple[str, float]], *, width: int = 760, max_value: float = 18, color: str = "#123c46") -> str:
    height = 42 + len(items) * 34
    left, right = 238, 58
    bar_w = width - left - right
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Crecimiento anual del IPV por comunidad autónoma">',
             '<title>Variación anual del IPV por comunidad autónoma</title>', '<rect width="100%" height="100%" fill="#fffdf8"/>']
    for index, (label, val) in enumerate(items):
        yy = 22 + index * 34
        length = max(2, bar_w * val / max_value)
        parts.append(f'<text x="8" y="{yy+15}" font-size="11" fill="#1e292d">{esc(label)}</text>')
        parts.append(f'<rect x="{left}" y="{yy}" width="{bar_w}" height="22" fill="#efe8da"/>')
        parts.append(f'<rect x="{left}" y="{yy}" width="{length:.1f}" height="22" fill="{color}"/>')
        parts.append(f'<text x="{left+length+7:.1f}" y="{yy+15}" font-size="11" font-weight="700" fill="#123c46">{fmt(val)} %</text>')
    parts.append("</svg>")
    return "".join(parts)


def scatter_renta_ipv(regions: list[dict]) -> str:
    """Dispersión renta 2024 (ECV 2025) frente a IPV 2026; 17 CCAA, sin Ceuta/Melilla."""
    points = [
        item for item in regions
        if item.get("renta_2024") is not None and item.get("ipv_2026") is not None
        and item.get("geo") not in {"Ceuta", "Melilla"}
    ]
    width, height = 760, 470
    left, right, top, bottom = 58, 92, 48, 66
    xmin, xmax, ymin, ymax = 30000, 48000, 8, 17.5
    def x(v: float) -> float:
        return left + (v - xmin) / (xmax - xmin) * (width - left - right)
    def y(v: float) -> float:
        return top + (ymax - v) / (ymax - ymin) * (height - top - bottom)
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="renta-ipv-title renta-ipv-desc">',
        '<title id="renta-ipv-title">Renta de los hogares y subida del IPV por comunidad autónoma</title>',
        '<desc id="renta-ipv-desc">Cada punto es una comunidad autónoma. El eje horizontal es la renta neta media por hogar de 2024 (ECV 2025); el vertical, la variación anual del IPV en el tercer trimestre de 2026. Murcia aparece destacada. Ceuta y Melilla están excluidas.</desc>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g font-family="Inter,system-ui,sans-serif">',
    ]
    for tick in (30000, 35000, 40000, 45000):
        xx = x(tick)
        parts.append(f'<line x1="{xx:.1f}" y1="{top}" x2="{xx:.1f}" y2="{height-bottom}" stroke="#e7dfd1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{height-bottom+18}" text-anchor="middle" font-size="9.5" fill="#69777a">{tick//1000}.000 €</text>')
    for tick in (8, 10, 12, 14, 16):
        yy = y(tick)
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="#e7dfd1"/>')
        parts.append(f'<text x="{left-9}" y="{yy+3:.1f}" text-anchor="end" font-size="9.5" fill="#69777a">{tick} %</text>')
    offsets = {
        "Murcia": (9, 4), "Asturias": (-10, -8), "Castilla y León": (-25, 10),
        "País Vasco": (-56, 12), "Navarra": (-44, -8), "Madrid": (-35, 13),
    }
    for item in points:
        xx, yy = x(item["renta_2024"]), y(item["ipv_2026"])
        is_murcia = item["geo"] == "Murcia"
        color = "#d99532" if is_murcia else "#123c46"
        parts.append(
            f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="{6.5 if is_murcia else 4.2}" fill="{color}" stroke="#fffdf8" stroke-width="1.5">'
            f'<title>{esc(item["geo"])}: renta {fmt(item["renta_2024"], 0)} €; IPV {fmt(item["ipv_2026"])} %</title></circle>'
        )
        if item["geo"] in offsets:
            dx, dy = offsets[item["geo"]]
            parts.append(f'<text x="{xx+dx:.1f}" y="{yy+dy:.1f}" font-size="9" font-weight="{"800" if is_murcia else "600"}" fill="{"#8a5a12" if is_murcia else "#1e292d"}">{esc(item["geo"])}</text>')
    parts.append(f'<text x="{left}" y="20" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">IPV ANUAL 3T 2026</text>')
    parts.append(f'<text x="{width-right}" y="{height-14}" text-anchor="end" font-size="10" font-weight="800" fill="#123c46" letter-spacing=".08em">RENTA NETA MEDIA POR HOGAR 2024 →</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def page(layout, pagehero) -> str:
    m = metrics()
    n = m["national"]
    regions = m["regions"]
    gaps = m["regions_gap"]
    murcia = next((item for item in regions if item["geo"] == "Murcia"), None)
    top_gap = [item for item in gaps if item["gap"] is not None][:6]
    low_gap = [item for item in gaps if item["gap"] is not None][-3:]
    table_rows = "".join(
        f'<tr><td>{esc(item["geo"])}</td><td class="num">{fmt(item["ipv_2026"])} %</td>'
        f'<td class="num">{fmt(item["ipv_2024"])} %</td><td class="num">{fmt(item["renta_2024"], 0)} €</td>'
        f'<td class="num">{fmt(item["renta_growth"])} %</td><td class="num">{fmt(item["gap"])} pp</td></tr>'
        for item in regions
    )
    raw_manifest = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))
    hash_rows = "".join(
        f'<tr><td>{esc(name)}</td><td class="num">{item["bytes"]/1024:.0f} KB</td><td class="hash">{esc(item["sha256"])}</td></tr>'
        for name, item in raw_manifest["files"].items()
    )
    body = pagehero(
        "Análisis · INE · IPV 3T 2026, ECV 2025 (renta 2024) y ETCL",
        "Vivienda en España 2026: precios, renta y presión territorial",
        "El IPV sube un 11,9 % anual y un 2,7 % en el trimestre. La pregunta no es cuánto sube, sino qué distancia se abre entre el precio de la vivienda y la capacidad económica de los hogares. Este expediente separa precios, renta y salarios; no los convierte en una tasa de esfuerzo inventada.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> Vivienda 2026',
    ) + f'''
<div class="study-actions">
  <a class="btn primary" href="/data/v1/vivienda-2026-agregados.csv" download>Descargar datos (CSV)</a>
  <a class="btn ghost" href="/datos.html">Ver datos y método</a>
  <details><summary>Citar</summary><p>Castillo, M. (2026). «Vivienda en España 2026: precios, renta y presión territorial». OEIP. https://oeip.pruebapublica.com/estudios/vivienda-2026.html · Fuentes: INE IPV 3T 2026, ECV 2025 (renta de 2024) y ETCL 4T 2025.</p></details>
  <span class="next">Siguiente: <a href="/estudios/epa-3t-2026.html">EPA 3T 2026</a></span>
</div>
<section class="page-section" aria-label="Resumen">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Índice de Precios de Vivienda · tercer trimestre de 2026</strong><span>Publicado por el INE el 4 de diciembre de 2026. El IPV mide precios de adquisición; no es un índice de alquiler ni un precio medio en euros por metro cuadrado.</span></div></div>
  <div class="kpi-grid">
    <div class="kpi"><span class="kpi-label">IPV general anual</span><strong>{fmt(n["general_2026"])} %</strong><span class="kpi-note">3T 2026 · variación anual</span></div>
    <div class="kpi"><span class="kpi-label">IPV trimestral</span><strong>{fmt(n["general_trim_2026"])} %</strong><span class="kpi-note">3T 2026 · variación trimestral</span></div>
    <div class="kpi"><span class="kpi-label">Vivienda nueva</span><strong>{fmt(n["nueva_2026"])} %</strong><span class="kpi-note">variación anual · 3T 2026</span></div>
    <div class="kpi"><span class="kpi-label">Segunda mano</span><strong>{fmt(n["usada_2026"])} %</strong><span class="kpi-note">variación anual · 3T 2026</span></div>
  </div>
  <p class="lede"><strong>La distancia que importa.</strong> En 2024, el IPV general subió un <strong>{fmt(n["general_2024"])} %</strong> y la renta neta media por hogar un <strong>{fmt(n["renta_growth"])} %</strong> (ECV 2025, datos de renta de 2024). El coste salarial total por trabajador subió un <strong>{fmt(n["salario_growth"])} %</strong> en el cuarto trimestre de 2025 frente al cuarto de 2024. Son tres indicadores distintos, con años y definiciones distintas. La diferencia de <strong>{fmt(n["gap_renta"])} pp</strong> entre el IPV de 2024 y la renta 2023→2024, y de <strong>{fmt(n["gap_salario"])} pp</strong> entre el IPV del 4T 2025 ({fmt(n["ipv_q4_2025"])} %) y el coste salarial del 4T 2025, mide presión de precios, no una tasa de esfuerzo.</p>
</section>

<section class="page-section" id="agenda-vivienda">
  <div class="sectionhead"><div><p class="eyebrow">Vivienda en la agenda pública</p><h2>Vivienda: lo que preocupa, lo que se apoya y lo que se cuesta.</h2></div><p class="lede">Cuatro fuentes, cuatro preguntas y cuatro fechas de campo. No se suman ni se restan porcentajes de encuestas con preguntas, universos o periodos distintos: cada cifra se publica con su fuente y su fecha.</p></div>
  <div class="analysis-grid">
    <div class="panel"><h3>Lo que preocupa · CIS 3594</h3><p class="small"><strong>56,1 %</strong> menciona la vivienda entre los tres principales problemas del país (30,1 % primero, 18,2 % segundo, 7,7 % tercero). Le siguen crisis económica (23,3 %), inmigración (22,0 %) y calidad del empleo (20,6 %).</p><p class="small">CIS 3594, <strong>avance de resultados</strong> · campo 1–9 dic 2026 · 5.030 entrevistas · ±1,4 %. En noviembre, CIS 3587 situaba la vivienda en el 59,5 % del top 3; no se resta como si fueran la misma pregunta.</p><p class="source-line"><a href="https://www.cis.es/documents/d/guest/es3594mar_A-pdf" target="_blank" rel="noopener">CIS 3594 · PDF</a> · <a href="/estudios/cis-3587.html">CIS 3587 (nov 2026)</a></p></div>
    <div class="panel"><h3>Lo que se apoya · CIS 3532</h3><p class="small">En el Barómetro de Vivienda 2026, <strong>70,6 %</strong> está a favor de congelar los precios del alquiler durante dos años y <strong>40,0 %</strong> de expropiar las viviendas vacías.</p><p class="small">CIS 3532 · campo <strong>22–30 jun 2026</strong> · 6.019 entrevistas · ±1,3 % · resultados publicados el 21 dic 2026. Es una encuesta distinta y de otro periodo.</p><p class="source-line"><a href="https://www.cis.es/es/estudios/barometro-de-vivienda-2026" target="_blank" rel="noopener">CIS 3532 · ficha y resultados</a></p></div>
    <div class="panel"><h3>Lo que se ve en la UE · Eurobarómetro 106</h3><p class="small">Cómo problema del país (máximo dos respuestas): <strong>vivienda 55 %</strong> en España frente a <strong>17 %</strong> en la UE-27; <strong>coste de la vida 29 %</strong> frente a 40 %; <strong>inmigración 23 %</strong> frente a 14 %.</p><p class="small">Eurobarómetro Estándar 106 · campo <strong>29 oct–22 nov 2026</strong> · España 1.028 entrevistas; UE-27 26.336. El CIS admite hasta tres problemas y el Eurobarómetro dos: no se restan.</p><p class="source-line"><a href="https://data.europa.eu/88u/dataset/s3683_106_2_std106_eng" target="_blank" rel="noopener">Eurobarómetro 106 · datos</a></p></div>
    <div class="panel dark"><h3>Lo que cuesta · Eurostat</h3><p class="small">El índice armonizado de precios de vivienda (índice total, 2015=100) sube <strong>+12,1 %</strong> interanual en España frente a <strong>+4,7 %</strong> en la UE-27 en el 2T 2026. Es un índice de precios de adquisición, no un precio medio ni una tasa de esfuerzo.</p><p class="small">Eurostat, prc_hpi_q · 2T 2026. El dato del 3T se incorporará cuando esté publicado y verificado.</p><p class="source-line"><a href="https://ec.europa.eu/eurostat/databrowser/view/prc_hpi_q/default/table?lang=en" target="_blank" rel="noopener">Eurostat · prc_hpi_q</a></p></div>
  </div>
  <div class="note-box"><strong>Cómo leer esta ficha.</strong> «Preocupación» es saliencia declarada; «apoyo» es opinión sobre medidas; «precios» es un índice estadístico. Son tres cosas distintas y se muestran separadas. Las fechas de campo no coinciden: CIS 3532 es de junio, CIS 3594 de diciembre y el Eurobarómetro de finales de octubre y noviembre.</div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · La evolución</p><h2>El precio no se mueve en una sola velocidad.</h2></div><p class="lede">La variación anual se moderó desde el 12,9 % de principios de 2026 hasta el 11,9 % del tercer trimestre, pero sigue muy por encima del último crecimiento comparable de la renta de los hogares (2024). La segunda mano crece más que la vivienda nueva.</p></div>
  <div class="viz">{line_svg(m["quarterly"])}<div class="viz-caption">Variación anual del IPV por tipo de vivienda. Cada punto es un trimestre; el último es el 3T 2026.</div></div>
  {source_line("INE IPV, tabla 79563", "Índice base 2025; variación anual", "cifras oficiales")}
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Indicador</th><th class="num">3T 2026</th><th class="num">2025 (media anual)</th><th class="num">Lectura</th></tr></thead><tbody>
    <tr><td>IPV general</td><td class="num">{fmt(n["general_2026"])} %</td><td class="num">{fmt(n["general_2025"])} %</td><td>La subida sigue siendo alta, aunque inferior al pico de 2025.</td></tr>
    <tr><td>Vivienda nueva</td><td class="num">{fmt(n["nueva_2026"])} %</td><td class="num">{fmt(n["nueva_2025"])} %</td><td>Menor crecimiento que la segunda mano en el último año.</td></tr>
    <tr><td>Segunda mano</td><td class="num">{fmt(n["usada_2026"])} %</td><td class="num">{fmt(n["usada_2025"])} %</td><td>El componente que más presiona el índice general.</td></tr>
    <tr><td>IPV trimestral general</td><td class="num">{fmt(n["general_trim_2026"])} %</td><td class="num">—</td><td>La subida no es solo un efecto de doce meses: también avanza en el trimestre.</td></tr>
  </tbody></table></div>
  <div class="note-box"><strong>Contexto Eurostat, serie distinta.</strong> El índice armonizado de precios de vivienda (2015=100, índice total) marca un crecimiento interanual de <strong>+12,1 % en España</strong> y <strong>+4,7 % en la UE-27</strong> en el 2T 2026 (<a href="https://ec.europa.eu/eurostat/databrowser/view/prc_hpi_q/default/table?lang=en" target="_blank" rel="noopener">Eurostat, prc_hpi_q</a>). La serie de vivienda existente no es el índice total y no se usa aquí. No es el IPV del INE (11,9 % en el 3T): distinta fuente, periodo y definición; no se mezclan.</div>
  <div class="note-box"><strong>No es alquiler.</strong> El IPV mide precios de adquisición de vivienda. No es el precio del alquiler, no es el IPC de la vivienda y no es un precio medio en €/m². No se mezcla con el mercado de alquiler en esta página.</div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · El territorio</p><h2>El territorio no es plano.</h2></div><p class="lede">Ceuta (16,7 %), Asturias (15,8 %), Melilla (15,7 %), Castilla y León (14,9 %) y Murcia (14,5 %) encabezan la subida anual. País Vasco (9,2 %), Navarra (9,5 %) y Cataluña (10,0 %) están en el otro extremo. Son tasas oficiales; no un ranking de accesibilidad.</p></div>
  <div class="viz">{bar_svg([(item["geo"], item["ipv_2026"]) for item in regions if item["ipv_2026"] is not None])}<div class="viz-caption">Variación anual del IPV general por comunidad autónoma y ciudad autónoma. 3T 2026.</div></div>
  {source_line("INE IPV, tabla 79563", "Índice base 2025; variación anual", "cifras oficiales")}
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Territorio</th><th class="num">IPV 3T 2026</th><th class="num">IPV 2024</th><th class="num">Renta hogar 2024</th><th class="num">Renta 2023→2024</th><th class="num">Diferencial 2024</th></tr></thead><tbody>{table_rows}</tbody></table></div>
  <div class="viz" style="padding:6px"><img src="/assets/figures/vivienda-ccaa-map.svg" alt="Mapa coroplético de la variación anual del IPV por comunidad autónoma en el 3T 2026" loading="lazy" style="display:block;width:100%;height:auto"><div class="viz-caption">Mapa coroplético del IPV anual del 3T 2026. Color más oscuro = mayor subida. Canarias, Ceuta y Melilla se muestran ampliadas. Geometría simplificada de las CCAA; solo para localizar los datos.</div></div>
  <p class="source-line">Renta: ECV 2025, renta neta media por hogar de 2024 (base 2013). El diferencial es <strong>crecimiento del IPV 2024 menos crecimiento de la renta 2023→2024</strong>, en puntos porcentuales. No es una tasa de esfuerzo ni un ratio precio/renta.</p>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Precios, salarios y renta</p><h2>Tres series, tres definiciones.</h2></div><p class="lede">La comparación válida es la del mismo periodo. En 2024 el IPV general creció más que la renta de los hogares; en el 4T 2025, el IPV creció más que el coste salarial. Eso describe una presión; no demuestra una causa ni una capacidad de compra individual.</p></div>
  <div class="analysis-grid">
    <div class="panel"><h3>IPV general 2024</h3><p class="small"><strong>{fmt(n["general_2024"])} %</strong> de variación anual media. Fuente: INE, tabla 79540.</p></div>
    <div class="panel"><h3>Renta neta media por hogar 2024</h3><p class="small"><strong>{fmt(n["renta_growth"])} %</strong> de crecimiento (2023→2024), hasta <strong>{fmt(n["renta_2024"], 0)} €</strong> por hogar. Fuente: ECV 2025 (renta de 2024).</p></div>
    <div class="panel"><h3>Coste salarial total por trabajador</h3><p class="small"><strong>{fmt(n["salario_growth"])} %</strong> en el cuarto trimestre de 2025 frente al cuarto de 2024. Fuente: ETCL; es coste salarial, no salario neto.</p></div>
    <div class="panel dark"><h3>Diferencial</h3><p class="small">Precio menos renta: <strong>{fmt(n["gap_renta"])} pp</strong> (IPV 2024 vs renta 2023→2024). Precio menos coste salarial: <strong>{fmt(n["gap_salario"])} pp</strong> (IPV 4T 2025 vs coste salarial 4T 2025). No se suman ni se convierten en un índice compuesto.</p></div>
  </div>
  <div class="note-box"><strong>Por qué no hay una tasa de esfuerzo.</strong> Para calcular precio/renta haría falta un nivel de precio de la vivienda (€/m² o precio medio) comparable con la renta; el IPV es un índice de variación. No se inventa ese nivel. La comparación se limita a crecimiento de precios, renta y coste salarial en el mismo periodo.</div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">04 · Presión territorial</p><h2>Dónde la brecha de 2024 es mayor.</h2></div><p class="lede">El diferencial ordena territorios por la distancia entre el crecimiento del IPV y el de la renta de los hogares en 2024. Es una señal de presión, no una medida de dificultad de acceso: no incorpora el nivel de precios ni el esfuerzo real de cada hogar.</p></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Territorio</th><th class="num">IPV 2024</th><th class="num">Renta 2023→2024</th><th class="num">Diferencial 2024</th><th>Lectura</th></tr></thead><tbody>
    {''.join(f'<tr><td>{esc(item["geo"])}</td><td class="num">{fmt(item["ipv_2024"])} %</td><td class="num">{fmt(item["renta_growth"])} %</td><td class="num">{fmt(item["gap"])} pp</td><td>{"Presión alta" if item["gap"] >= 9 else "Presión media" if item["gap"] >= 6 else "Presión comparativamente menor"}</td></tr>' for item in gaps)}
  </tbody></table></div>
  <p class="source-line"><strong>Umbral de lectura:</strong> presión alta ≥ 9 pp; media 6–8,9 pp; comparativamente menor &lt; 6 pp. Son cortes descriptivos fijados para esta tabla, no una clasificación oficial. Top: {', '.join(f'{esc(x["geo"])} ({fmt(x["gap"])} pp)' for x in top_gap)}. Menor diferencial: {', '.join(f'{esc(x["geo"])} ({fmt(x["gap"])} pp)' for x in low_gap)}.</p>
  <div class="note-box"><strong>Ceuta y Melilla.</strong> Tienen IPV general, pero no todas las desagregaciones de nueva/segunda mano. Sus rentas y tasas deben leerse con cautela por el tamaño de muestra. No se usan para concluir una tendencia estable.</div>
</section>

<section class="page-section" id="exploracion-renta">
  <div class="sectionhead"><div><p class="eyebrow">05 · Exploración</p><h2>Renta y precio: asociación territorial, no causalidad.</h2></div><p class="lede">En 2026, las comunidades con menor renta por hogar en 2024 tienden a mostrar una subida anual del IPV más alta. La relación no estaba en 2025 y no demuestra que la renta cause el precio: es una señal descriptiva con 17 unidades.</p></div>
  <div class="viz">{scatter_renta_ipv(regions)}<div class="viz-caption">Cada punto es una comunidad autónoma. Ceuta y Melilla quedan fuera. Renta de 2024 (ECV 2025) frente a variación anual del IPV en el 3T 2026. El eje vertical no empieza en cero.</div></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Comparación</th><th class="num">r</th><th class="num">p</th><th class="num">n</th><th>Lectura</th></tr></thead>
    <tbody>
      <tr><td>Renta 2024 · IPV 2026 (Pearson)</td><td class="num">−0,615</td><td class="num">0,009</td><td class="num">17</td><td>Asociación negativa moderada.</td></tr>
      <tr><td>Renta 2024 · IPV 2026 (Spearman)</td><td class="num">−0,556</td><td class="num">0,020</td><td class="num">17</td><td>Ordena de forma parecida; no es el p=0,009 del Pearson.</td></tr>
      <tr><td>Renta 2024 · IPV 2025</td><td class="num">−0,290</td><td class="num">0,259</td><td class="num">17</td><td>En 2025 no se observa el patrón.</td></tr>
      <tr><td>Diferencia 2025–2026 (Fisher)</td><td class="num">—</td><td class="num">0,268</td><td class="num">17</td><td>El cambio entre ambos años no es significativo.</td></tr>
      <tr><td>Crecimiento de la renta · IPV 2026</td><td class="num">−0,211</td><td class="num">0,415</td><td class="num">17</td><td>La señal es de nivel de renta, no de caída de la renta.</td></tr>
    </tbody>
  </table></div>
  <div class="two-col">
    <div class="panel"><h3>Murcia, caso de seguimiento</h3><p class="small"><strong>14,5 %</strong> de IPV anual, <strong>34.155 €</strong> de renta media por hogar y <strong>{fmt(murcia["gap"])} pp</strong> de diferencial IPV−renta en 2024. El paro del 3T 2026 es <strong>10,80 %</strong>, por encima de la media. Es un caso para seguimiento local, no una prueba de causalidad.</p></div>
    <div class="panel"><h3>Paro y vivienda</h3><p class="small">Paro 3T 2026 frente a IPV 2026: <strong>r = 0,28</strong>, <strong>p = 0,27</strong>, n=17. No hay asociación lineal clara; eso no demuestra que no exista relación. Son datos ecológicos y pueden estar confundidos por renta, demanda y oferta.</p></div>
  </div>
  <div class="note-box"><strong>Límites de esta exploración.</strong> 17 unidades; medias autonómicas, no hogares; renta de 2024 (ECV 2025) frente a IPV de 2026; una sola fotografía. No es una relación causal, no permite ordenar comunidades como “más o menos accesibles” y no se usa para una proyección. El cambio 2025–2026 no alcanza significación estadística.</div>
  <p class="source-line">Datos: <a href="/data/v1/vivienda-2026-agregados.csv" download>CSV agregado</a> · <a href="/estudios/epa-3t-2026.html">EPA 3T 2026</a> para el paro. Cálculos propios sobre INE IPV 3T 2026 y ECV 2025.</p>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">06 · Límites</p><h2>Lo que este análisis no dice.</h2></div><p class="lede">La precisión también consiste en no mezclar indicadores que no comparten periodo, población o definición.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Qué se puede afirmar</h3><ul class="small"><li>El IPV general subió un 11,9 % anual en el 3T 2026 y un 2,7 % trimestral.</li><li>La segunda mano creció más que la vivienda nueva.</li><li>Hay diferencias territoriales amplias: de 9,2 % a 16,7 % anual.</li><li>En 2024, el IPV creció más que la renta media por hogar; en el 4T 2025, más que el coste salarial.</li></ul></div>
    <div class="panel"><h3>Qué no se puede afirmar</h3><ul class="small"><li>Que el IPV sea el precio del alquiler o un €/m².</li><li>Que el diferencial de 2024 sea una tasa de esfuerzo.</li><li>Que los datos de 2026 de precios se puedan comparar con renta de 2024 como si fueran el mismo año.</li><li>Que exista una relación causal entre precios, renta y salarios.</li></ul></div>
  </div>
</section>

<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Ficha técnica · fuentes</p><h2>Qué se usó y qué se conserva.</h2></div><p class="lede">Datos descargados de la API del INE y conservados fuera de la web pública. La página publica agregados, no microdatos.</p></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Fichero</th><th class="num">Tamaño</th><th>SHA-256</th></tr></thead><tbody>{hash_rows}</tbody></table></div>
  <p class="source-line">Fuentes: <a href="https://www.ine.es/dyngs/Prensa/IPV3T26.htm" target="_blank" rel="noopener">IPV 3T 2026</a> · <a href="https://www.ine.es/jaxiT3/Tabla.htm?t=79563&amp;L=0" target="_blank" rel="noopener">tabla 79563</a> · <a href="https://www.ine.es/jaxiT3/Tabla.htm?t=79540&amp;L=0" target="_blank" rel="noopener">tabla 79540</a> · <a href="https://www.ine.es/jaxiT3/Tabla.htm?t=49146&amp;L=0" target="_blank" rel="noopener">ECV 2025</a> · <a href="https://www.ine.es/jaxiT3/Tabla.htm?t=6038&amp;L=0" target="_blank" rel="noopener">ETCL</a>.</p>
  <p class="source-line">El IPV, la ECV y la ETCL son operaciones distintas. Se comparan solo en el mismo periodo: IPV 2024 con renta 2023→2024, e IPV 4T 2025 con coste salarial 4T 2025; no se usan para una estimación individual ni para una proyección.</p>
</section>
</main>'''
    return layout(
        "Vivienda en España 2026: precios, renta y presión territorial",
        "Análisis del IPV del 3T 2026: precios de vivienda nueva y usada, diferencias territoriales y comparación con la renta de los hogares y el coste salarial. Sin confundirlo con el alquiler.",
        body,
        "/estudios.html",
        canonical="/estudios/vivienda-2026.html",
        og_image="/assets/og/vivienda-2026.png",
    )


def write_csv(path: Path) -> None:
    m = metrics()
    n = m["national"]
    rows = []
    def add(pregunta: str, indicador: str, categoria: str, valor: float | None, unidad: str, base: str = "") -> None:
        if valor is None:
            return
        rows.append({
            "estudio": "Vivienda 2026", "pregunta": pregunta, "indicador": indicador,
            "categoria": categoria, "valor": f"{valor:.2f}".replace(".", ","),
            "unidad": unidad, "base": base, "ponderacion": "—", "procedencia": "INE",
        })
    add("IPV 3T 2026", "Variación anual", "General", n["general_2026"], "%", "Índice base 2025")
    add("IPV 3T 2026", "Variación trimestral", "General", n["general_trim_2026"], "%", "Índice base 2025")
    add("IPV 3T 2026", "Variación anual", "Vivienda nueva", n["nueva_2026"], "%", "Índice base 2025")
    add("IPV 3T 2026", "Variación trimestral", "Vivienda nueva", n["nueva_trim_2026"], "%", "Índice base 2025")
    add("IPV 3T 2026", "Variación anual", "Vivienda segunda mano", n["usada_2026"], "%", "Índice base 2025")
    add("IPV 3T 2026", "Variación trimestral", "Vivienda segunda mano", n["usada_trim_2026"], "%", "Índice base 2025")
    add("IPV 2025", "Variación anual media", "General", n["general_2025"], "%", "Media anual")
    add("IPV 2025", "Variación anual media", "Vivienda nueva", n["nueva_2025"], "%", "Media anual")
    add("IPV 2025", "Variación anual media", "Vivienda segunda mano", n["usada_2025"], "%", "Media anual")
    add("IPV 2024", "Variación anual media", "General", n["general_2024"], "%", "Media anual")
    add("IPV 2024", "Variación anual media", "Vivienda nueva", n["nueva_2024"], "%", "Media anual")
    add("IPV 2024", "Variación anual media", "Vivienda segunda mano", n["usada_2024"], "%", "Media anual")
    add("ECV 2025 (renta 2024)", "Renta neta media por hogar", "Nacional", n["renta_2024"], "euros", "Base 2013")
    add("ECV 2025 (renta 2024)", "Crecimiento de la renta", "Nacional", n["renta_growth"], "%", "2023→2024")
    add("Diferencial 2024", "Diferencial IPV menos renta", "Nacional", n["gap_renta"], "pp", "IPV 2024 vs renta 2023→2024")
    add("ETCL 2025 Q4", "Coste salarial total por trabajador", "Nacional", n["salario_2025"], "euros/mes", "Q4 2025")
    add("ETCL 2025 Q4", "Crecimiento del coste salarial", "Nacional", n["salario_growth"], "%", "Q4 2024→Q4 2025")
    add("Diferencial 4T 2025", "Diferencial IPV menos coste salarial", "Nacional", n["gap_salario"], "pp", "IPV 4T 2025 vs salario 4T 2025")
    for item in m["regions"]:
        add("IPV 3T 2026", "Variación anual", item["geo"], item["ipv_2026"], "%", "Índice base 2025")
        add("IPV 2025", "Variación anual media", item["geo"], item["ipv_2025"], "%", "Media anual")
        add("IPV 2024", "Variación anual media", item["geo"], item["ipv_2024"], "%", "Media anual")
        add("ECV 2025 (renta 2024)", "Renta neta media por hogar", item["geo"], item["renta_2024"], "euros", "Base 2013")
        add("ECV 2025 (renta 2024)", "Crecimiento de la renta", item["geo"], item["renta_growth"], "%", "2023→2024")
        add("Diferencial 2024", "IPV menos renta", item["geo"], item["gap"], "pp", "IPV 2024 vs renta 2023→2024")
    path.parent.mkdir(parents=True, exist_ok=True)
    headers = ["estudio", "pregunta", "indicador", "categoria", "valor", "unidad", "base", "ponderacion", "procedencia"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def source_line(question: str, base: str, weight: str) -> str:
    return f'<p class="source-line"><b>Pregunta:</b> {esc(question)} · <b>Base:</b> {esc(base)} · <b>Ponderación:</b> {esc(weight)} · <b>Procedencia:</b> INE.</p>'
