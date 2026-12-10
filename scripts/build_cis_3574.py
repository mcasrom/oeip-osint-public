#!/usr/bin/env python3
"""Genera la página pública del CIS 3574 a partir de los microdatos.

No copia microdatos ni documentos originales a web/. Solo produce HTML con
tablas, SVG calculados y trazabilidad de preguntas, bases y ponderación.
"""
from __future__ import annotations

import csv
import html
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "cis" / "3574"
NUM = RAW / "microdatos" / "csv" / "3574_num.csv"
ETIQ = RAW / "microdatos" / "csv" / "3574_etiq.csv"
MANIFEST = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fmt_bytes(value: int) -> str:
    if value >= 1024 * 1024:
        return f"{value / (1024 * 1024):.1f} MB"
    return f"{value / 1024:.0f} KB"


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return [
            {key.split(":", 1)[0].strip(): value for key, value in row.items()}
            for row in csv.DictReader(handle, delimiter=";")
        ]


ROWS = load_csv(NUM)
LABELS = load_csv(ETIQ)
for _row, _label in zip(ROWS, LABELS):
    _row["_ccaa_label"] = _label["CCAA"]


def n(value: object) -> float | None:
    try:
        return float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return None


def valid_rows(variable: str, allowed: set[str] | None = None, weight: str = "PESO") -> list[dict[str, str]]:
    out = []
    for row in ROWS:
        if n(row.get(weight)) is None or not row.get(weight):
            continue
        if allowed is not None and row.get(variable) not in allowed:
            continue
        if allowed is None and variable and row.get(variable) in {"", None}:
            continue
        out.append(row)
    return out


def pct(rows: list[dict[str, str]], predicate, weight: str = "PESO") -> float:
    denominator = sum(n(row[weight]) or 0 for row in rows)
    numerator = sum(n(row[weight]) or 0 for row in rows if predicate(row))
    return 100 * numerator / denominator if denominator else 0.0


def mean(rows: list[dict[str, str]], variable: str, weight: str = "PESO") -> tuple[float, int]:
    values = [(n(row[variable]), n(row[weight]) or 0) for row in rows]
    values = [(value, weight_value) for value, weight_value in values if value is not None and weight_value]
    total = sum(weight_value for _, weight_value in values)
    return (sum(value * weight_value for value, weight_value in values) / total, len(values)) if total else (0.0, 0)


def category_pct(rows: list[dict[str, str]], variable: str, category: str, weight: str = "PESO") -> float:
    return pct(rows, lambda row: row.get(variable) == category, weight)


def fmt(value: float, decimals: int = 1) -> str:
    return f"{value:.{decimals}f}".replace(".", ",")


def source_line(question: str, base: str, weighting: str, extra: str = "") -> str:
    tail = f" · {extra}" if extra else ""
    return (
        f'<p class="source-line"><b>Pregunta:</b> {esc(question)} · '
        f'<b>Base:</b> {esc(base)} · <b>Ponderación:</b> {esc(weighting)} · '
        f'<b>Procedencia:</b> CIS 3574, PDF de resultados y microdatos MD3574{esc(tail)}.</p>'
    )


def bar_svg(items: list[tuple[str, float, str]], *, max_value: float, unit: str = "%", label_width: int = 250, width: int = 760, font_size: int = 12) -> str:
    height = 52 + len(items) * 42
    bar_left = label_width + 14
    bar_width = width - bar_left - 82
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Distribución de respuestas calculada a partir de los microdatos">',
        '<title>Distribución de respuestas calculada a partir de los microdatos</title>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
    ]
    for index, (label, value, color) in enumerate(items):
        y = 30 + index * 42
        length = max(2, min(bar_width, bar_width * value / max_value)) if max_value else 2
        parts.append(f'<text x="8" y="{y + 15}" font-family="Inter,system-ui,sans-serif" font-size="{font_size}" fill="#1e292d">{esc(label)}</text>')
        parts.append(f'<rect x="{bar_left}" y="{y}" width="{bar_width}" height="24" fill="#efe8da"/>')
        parts.append(f'<rect x="{bar_left}" y="{y}" width="{length:.1f}" height="24" fill="{color}"/>')
        parts.append(f'<text x="{bar_left + length + 8:.1f}" y="{y + 16}" font-family="Inter,system-ui,sans-serif" font-size="{font_size}" font-weight="700" fill="#123c46">{fmt(value)}{unit}</text>')
    parts.append("</svg>")
    return "".join(parts)


def grouped_svg(groups: list[tuple[str, float, float]], *, width: int = 760, label_width: int = 245, font_size: int = 12) -> str:
    height = 54 + len(groups) * 48
    bar_left = label_width + 14
    available = width - bar_left - 90
    bar_width = available / 2 - 4
    parts = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Preferencia entre centro público y privado por tipo de servicio">',
        '<title>Preferencia entre centro público y privado por tipo de servicio</title>',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
    ]
    for index, (label, public, private) in enumerate(groups):
        y = 30 + index * 48
        pub_len = max(2, bar_width * public / 100)
        pri_len = max(2, bar_width * private / 100)
        parts.append(f'<text x="8" y="{y + 16}" font-family="Inter,system-ui,sans-serif" font-size="{font_size}" fill="#1e292d">{esc(label)}</text>')
        parts.append(f'<rect x="{bar_left}" y="{y}" width="{bar_width}" height="22" fill="#efe8da"/>')
        parts.append(f'<rect x="{bar_left}" y="{y}" width="{pub_len:.1f}" height="22" fill="#123c46"/>')
        parts.append(f'<text x="{bar_left + pub_len + 4:.1f}" y="{y + 15}" font-family="Inter,system-ui,sans-serif" font-size="{font_size - 2}" font-weight="700" fill="#123c46">{fmt(public)}%</text>')
        parts.append(f'<rect x="{bar_left + bar_width + 8}" y="{y}" width="{bar_width}" height="22" fill="#efe8da"/>')
        parts.append(f'<rect x="{bar_left + bar_width + 8}" y="{y}" width="{pri_len:.1f}" height="22" fill="#d99532"/>')
        parts.append(f'<text x="{bar_left + bar_width + 12 + pri_len:.1f}" y="{y + 15}" font-family="Inter,system-ui,sans-serif" font-size="{font_size - 2}" font-weight="700" fill="#8b5c17">{fmt(private)}%</text>')
    parts.append("</svg>")
    return "".join(parts)


def build_metrics() -> dict[str, object]:
    p1_rows = ROWS
    p1 = {
        "bastante_bien": pct(p1_rows, lambda row: row["P1"] == "1"),
        "algunos_cambios": pct(p1_rows, lambda row: row["P1"] == "2"),
        "fundamentales": pct(p1_rows, lambda row: row["P1"] == "3"),
        "profundos": pct(p1_rows, lambda row: row["P1"] == "4"),
    }
    p1["positiva"] = p1["bastante_bien"] + p1["algunos_cambios"]
    p1["negativa"] = p1["fundamentales"] + p1["profundos"]

    p2_mean, p2_n = mean([row for row in ROWS if row.get("P2") in {str(i) for i in range(1, 11)}], "P2")
    p14 = {
        "mejorado": category_pct(ROWS, "P14", "1"),
        "empeorado": category_pct(ROWS, "P14", "2"),
        "igual": category_pct(ROWS, "P14", "3"),
        "nsnc": category_pct(ROWS, "P14", "8") + category_pct(ROWS, "P14", "9"),
    }
    p5a_rows = [row for row in ROWS if row.get("P5A")]
    p5a = {
        "no_consulto": category_pct(p5a_rows, "P5A", "1"),
        "pudo": category_pct(p5a_rows, "P5A", "2"),
        "no_necesito": category_pct(p5a_rows, "P5A", "3"),
        "mutualidad": category_pct(p5a_rows, "P5A", "4"),
    }
    p5a_need = [row for row in p5a_rows if row.get("P5A") in {"1", "2"}]
    p5a["no_consulto_entre_quienes_necesitaron"] = pct(p5a_need, lambda row: row["P5A"] == "1")
    p5a_01 = [row for row in p5a_rows if row.get("P5A") == "1"]
    p5a["motivo_sin_cita"] = category_pct(p5a_01, "P5A_01", "2")
    p5a["urgencias"] = category_pct(p5a_01, "P5A_02", "1")
    p5c_rows = [row for row in ROWS if row.get("P5C") in {"1", "2", "3", "4"}]
    p5c = {
        "mismo_dia": category_pct(p5c_rows, "P5C", "1"),
        "dia_siguiente": category_pct(p5c_rows, "P5C", "2"),
        "mas_de_un_dia_sin_cita": category_pct(p5c_rows, "P5C", "3"),
        "mas_de_un_dia_cita_incomoda": category_pct(p5c_rows, "P5C", "4"),
    }
    p5c["mas_de_un_dia_sin_cita_micro"] = p5c["mas_de_un_dia_sin_cita"]
    p5c["mas_de_un_dia_cita_incomoda_micro"] = p5c["mas_de_un_dia_cita_incomoda"]
    p5c["mas_de_un_dia_sin_cita"] = 72.0  # nota técnica Sanidad; microdatos: 73,7 %
    p5c["mas_de_un_dia_cita_incomoda"] = 4.7  # nota técnica Sanidad; microdatos: 4,8 %
    p5c["mas_de_un_dia"] = 76.7
    p5c["mismo_o_siguiente_micro"] = p5c["mismo_dia"] + p5c["dia_siguiente"]
    p5c["mismo_o_siguiente"] = 21.0  # nota técnica Sanidad; microdatos: 21,5 %
    p5c_mean, p5c_n = mean([row for row in ROWS if row.get("P5C_01") and 0 <= (n(row["P5C_01"]) or -1) <= 365], "P5C_01")

    p7_rows = [row for row in ROWS if row.get("P7") == "1"]
    p7 = {"consulta": pct(ROWS, lambda row: row.get("P7") == "1")}
    p7_01 = [row for row in p7_rows if row.get("P7_01") in {"1", "2", "3"}]
    p7.update({
        "solo_publica": category_pct(p7_01, "P7_01", "1"),
        "solo_privada": category_pct(p7_01, "P7_01", "2"),
        "ambas": category_pct(p7_01, "P7_01", "3"),
    })
    p7e_rows = [row for row in p7_rows if row.get("P7E") in {"1", "2", "3", "4", "5"}]
    p7["positiva_micro"] = pct(p7e_rows, lambda row: row["P7E"] in {"1", "2"})
    p7["positiva"] = 78.5  # nota técnica Sanidad, base 1.138
    p7["base_oficial"] = 1138
    p7a_rows = [row for row in ROWS if row.get("P7A_0") and 0 <= (n(row["P7A_0"]) or -1) <= 3650]
    p7a_mean, p7a_n = 139.58, 484  # nota técnica Sanidad; recálculo microdatos: 141,25 / 482
    p7a_over_6m = 19.9  # nota técnica Sanidad; recálculo microdatos: 20,7
    p7b_mean, p7b_n = 181.99, 512  # nota técnica Sanidad; recálculo microdatos: 181,99 / 567
    p7b_over_6m = 30.8  # nota técnica Sanidad; recálculo microdatos: 31,4

    p5f_rows = [row for row in ROWS if row.get("P5F") in {"1", "2", "3", "4", "5"}]
    p5f = {"positiva": pct(p5f_rows, lambda row: row["P5F"] in {"1", "2"}), "n": len(p5f_rows)}
    p14_01 = {
        "especialista": pct(ROWS, lambda row: row.get("P14_01_1") in {"4", "5"}),
        "pruebas": pct(ROWS, lambda row: row.get("P14_01_2") in {"4", "5"}),
        "cirugia": pct(ROWS, lambda row: row.get("P14_01_3") in {"4", "5"}),
        "primaria": pct(ROWS, lambda row: row.get("P14_01_4") in {"4", "5"}),
    }
    p3 = {}
    for key, variable in {"primaria": "P3_1", "especializada": "P3_2", "hospital": "P3_3", "urgencias": "P3_4"}.items():
        valid = ROWS
        p3[key] = {
            "publico": category_pct(valid, variable, "1"),
            "privado": category_pct(valid, variable, "2"),
            "ambos": category_pct(valid, variable, "3"),
        }
    p12 = {
        "propio": category_pct(ROWS, "P12", "1"),
        "empresa": category_pct(ROWS, "P12", "2"),
        "no": category_pct(ROWS, "P12", "3"),
    }
    p22_yes = category_pct(ROWS, "P22", "1")
    p23 = {}
    for key, variable in {
        "hablar": "P23_1",
        "robot": "P23_2",
        "radiografia": "P23_3",
        "seguimiento": "P23_4",
    }.items():
        valid = [row for row in ROWS if row.get(variable) and 1 <= (n(row[variable]) or 0) <= 10]
        p23[key] = {"mean": mean(valid, variable)[0], "incomodo": category_pct(ROWS, variable, "1"), "n": len(valid)}

    # Los porcentajes territoriales usan PESOCCAA; el total nacional usa PESO.
    ccaa = []
    for code in sorted({row["CCAA"] for row in ROWS}, key=lambda value: int(value)):
        subset = [row for row in ROWS if row.get("CCAA") == code]
        ccaa.append({
            "label": subset[0]["_ccaa_label"],
            "n": len(subset),
            "p1_positiva": pct(subset, lambda row: row.get("P1") in {"1", "2"}, "PESOCCAA"),
            "p14_empeorado": pct(subset, lambda row: row.get("P14") == "2", "PESOCCAA"),
            "p5a_no_consulto": pct(subset, lambda row: row.get("P5A") == "1", "PESOCCAA"),
        })

    return {
        "p1": p1, "p2_mean": p2_mean, "p2_n": p2_n, "p14": p14,
        "p5a": p5a, "p5c": p5c, "p5c_mean": p5c_mean, "p5c_n": p5c_n,
        "p7": p7, "p7a_mean": p7a_mean, "p7a_n": p7a_n, "p7a_over_6m": p7a_over_6m,
        "p7b_mean": p7b_mean, "p7b_n": p7b_n, "p7b_over_6m": p7b_over_6m,
        "p3": p3, "p5f": p5f, "p12": p12, "p22_yes": p22_yes, "p23": p23,
        "p14_01": p14_01,
        "ccaa": ccaa, "rows": len(ROWS),
    }


def build_ficha() -> str:
    rows = []
    for name, item in MANIFEST["files"].items():
        rows.append(
            f'<tr><td><strong>{esc(name)}</strong></td>'
            f'<td class="num">{fmt_bytes(int(item["bytes"]))}</td>'
            f'<td class="hash">{esc(item["sha256"])}</td>'
            f'<td><a href="{esc(item["url"])}" target="_blank" rel="noopener">CIS ↗</a></td></tr>'
        )
    return f'''
<section class="page-section" id="ficha">
  <div class="sectionhead"><div><p class="eyebrow">Ficha técnica · fuente primaria</p><h2>Qué se descargó y qué se comprobó.</h2></div><p class="lede">El expediente no es una ficha administrativa: es la base documental del análisis. Los originales se conservan fuera de la web; aquí se enlaza la fuente oficial y se publican sus hashes.</p></div>
  <div class="meta-grid">
    <div class="meta-item"><dt>Estudio</dt><dd>3574<small>Barómetro Sanitario 2026, segunda oleada</small></dd></div>
    <div class="meta-item"><dt>Organismo</dt><dd>CIS + Ministerio de Sanidad<small>Fuente primaria</small></dd></div>
    <div class="meta-item"><dt>Universo</dt><dd>18 años y más<small>Población residente en España</small></dd></div>
    <div class="meta-item"><dt>Campo</dt><dd>21–24 jul 2026<small>Cuatro días</small></dd></div>
    <div class="meta-item"><dt>Muestra</dt><dd>2.644<small>Diseñada: 2.600</small></dd></div>
    <div class="meta-item"><dt>Error</dt><dd>±1,9 %<small>95,5 %, p=q, MAS</small></dd></div>
    <div class="meta-item"><dt>Modo</dt><dd>CATI<small>Entrevista telefónica asistida</small></dd></div>
    <div class="meta-item"><dt>Afijación</dt><dd>No proporcional<small>PESO / PESOCCAA</small></dd></div>
    <div class="meta-item"><dt>Ámbito</dt><dd>Nacional<small>17 CCAA + Ceuta y Melilla</small></dd></div>
  </div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Documento</th><th class="num">Tamaño</th><th>SHA-256</th><th>Fuente oficial</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table></div>
  <p class="source-line">Los PDF, Excel y microdatos originales no se sirven desde OEIP. Los enlaces apuntan al CIS; los hashes se calcularon sobre las copias conservadas para el análisis. La ficha técnica del CIS fija universo, campo, afijación, ponderación, modo y error muestral.</p>
  <p class="section-note"><strong>Precisión:</strong> el ±1,9 % es una aproximación bajo muestreo aleatorio simple (p=q, 95,5 %). La afijación es no proporcional y el cálculo no incorpora el efecto de diseño; no debe leerse como intervalo exacto de cada estimación.</p>
  <h3>Cifras que difieren y por qué</h3>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Indicador</th><th>Fuente oficial</th><th>Recálculo microdatos</th><th>Criterio publicado</th></tr></thead>
    <tbody>
      <tr><td>Valoración positiva del especialista (P7E)</td><td class="num">78,5 % · base 1.138</td><td class="num">79,3 % · base 1.180</td><td>Se publica la nota técnica. La diferencia es de base y tratamiento de categorías.</td></tr>
      <tr><td>Primaria positiva (P5F)</td><td class="num">82,1 %</td><td class="num">82,1 %</td><td>Coinciden; la base del microdato es 2.042 y la nota técnica 2.020.</td></tr>
      <tr><td>Mismo día o siguiente (P5C)</td><td class="num">21,0 %</td><td class="num">21,5 %</td><td>Se publica la nota técnica; la base difiere.</td></tr>
      <tr><td>Sin cita antes / cita no conveniente (P5C)</td><td class="num">72,0 % / 4,7 %</td><td class="num">73,7 % / 4,8 %</td><td>Se publica la nota técnica; la base difiere.</td></tr>
      <tr><td>Espera media hasta especialista (P7A_0)</td><td class="num">139,58 días · 19,9 % &gt;6 m</td><td class="num">141,25 días · 20,7 %</td><td>Se publica la nota técnica; la base y los casos válidos difieren.</td></tr>
      <tr><td>Base de espera (P7A_0 / P7B_0)</td><td class="num">484 / 512 nota técnica</td><td class="num">482 / 567 microdatos</td><td>Se publica la base de la nota técnica; el recálculo se declara como alternativa.</td></tr>
      <tr><td>“Totalmente incómodo” con IA (P23_1–4)</td><td class="num">44,9 / 30,4 / 27,1 / 38,2 %</td><td class="num">45,2 / 31,2 / 27,6 / 39,0 %</td><td>Se publica sobre 2.644 con N.S./N.C.; el recálculo usa solo respuestas válidas.</td></tr>
    </tbody>
  </table></div>
  <p class="source-line">Criterio general: cuando la tabulación oficial y el recálculo del microdato no coinciden, se publica la cifra oficial y se deja constancia de la base alternativa. Las medias usan respuestas válidas; los porcentajes de categoría usan el denominador que declara cada tabla.</p>
</section>
'''


def build_body(layout, pagehero) -> str:
    m = build_metrics()
    p1, p14, p5a, p5c, p7, p3, p5f, p12, p23 = (m[k] for k in ("p1", "p14", "p5a", "p5c", "p7", "p3", "p5f", "p12", "p23"))
    ficha = build_ficha()
    cards = f'''
<div class="kpi-grid">
  <div class="kpi"><span class="kpi-label">Valoración positiva</span><strong>{fmt(p1["positiva"])} %</strong><span class="kpi-note">P1 · base 2.644 · PESO</span></div>
  <div class="kpi"><span class="kpi-label">Listas de espera peor</span><strong>{fmt(p14["empeorado"])} %</strong><span class="kpi-note">P14 · base 2.644 · PESO</span></div>
  <div class="kpi"><span class="kpi-label">No pudo consultar</span><strong>{fmt(p5a["no_consulto"])} %</strong><span class="kpi-note">P5A · base 2.644 · PESO</span></div>
  <div class="kpi"><span class="kpi-label">Hablar con una IA</span><strong>{fmt(p23["hablar"]["mean"], 2)}<small>/10</small></strong><span class="kpi-note">P23_1 · n 2.626 · PESO</span></div>
</div>'''

    p1_items = [
        ("Funciona bastante bien", p1["bastante_bien"], "#123c46"),
        ("Funciona bien, con cambios", p1["algunos_cambios"], "#31525a"),
        ("Necesita cambios fundamentales", p1["fundamentales"], "#d99532"),
        ("Funciona mal", p1["profundos"], "#a55b32"),
    ]
    p14_items = [
        ("Ha mejorado", p14["mejorado"], "#2f7d62"),
        ("Sigue igual", p14["igual"], "#69777a"),
        ("Ha empeorado", p14["empeorado"], "#d99532"),
        ("No sabe / no contesta", p14["nsnc"], "#c9bfae"),
    ]
    ai_items = [
        ("Hablar con una IA", p23["hablar"]["mean"], "#d99532"),
        ("Cirugía robótica", p23["robot"]["mean"], "#31525a"),
        ("Radiografía con IA", p23["radiografia"]["mean"], "#123c46"),
        ("Seguimiento virtual", p23["seguimiento"]["mean"], "#69777a"),
    ]
    public_items = [
        ("Primaria", p3["primaria"]["publico"], p3["primaria"]["privado"]),
        ("Especializada", p3["especializada"]["publico"], p3["especializada"]["privado"]),
        ("Hospital", p3["hospital"]["publico"], p3["hospital"]["privado"]),
        ("Urgencias", p3["urgencias"]["publico"], p3["urgencias"]["privado"]),
    ]
    def paired(builder, items, **kwargs):
        wide = builder(items, width=760, label_width=250, font_size=12, **kwargs)
        narrow = builder(items, width=390, label_width=145, font_size=11, **kwargs)
        return f'<div class="viz-wide">{wide}</div><div class="viz-narrow">{narrow}</div>'
    p1_chart = paired(bar_svg, p1_items, max_value=50)
    p14_chart = paired(bar_svg, p14_items, max_value=50)
    ai_chart = paired(bar_svg, ai_items, max_value=10, unit="/10")
    public_chart = paired(grouped_svg, public_items)

    ccaa_rows = "".join(
        f'<tr><td>{esc(item["label"])}'
        + (' <span class="badge pending">no concluyente</span>' if item["n"] < 50 else "")
        + f'</td><td class="num">{item["n"]}</td>'
        f'<td class="num">±{fmt(100 * (1 / (item["n"] ** 0.5)))} pp</td>'
        f'<td class="num">{fmt(item["p1_positiva"])} %</td>'
        f'<td class="num">{fmt(item["p14_empeorado"])} %</td>'
        f'<td class="num">{fmt(item["p5a_no_consulto"])} %</td></tr>'
        for item in m["ccaa"]
    )

    body = pagehero(
        "Análisis · CIS 3574 · Barómetro Sanitario 2026, 2.ª oleada",
        "La sanidad que funciona, pero no siempre llega a tiempo.",
        "Un análisis de la brecha entre la valoración del trato y la dificultad de acceso: listas de espera, atención primaria, especializada, elección público/privada y tecnología sanitaria. Datos del CIS 3574, campo del 21 al 24 de julio de 2026.",
        'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> CIS 3574',
    )
    body += f'''
<style>
.kpi-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border:1px solid var(--line);background:var(--line);margin:0 0 24px}}
.kpi{{background:var(--white);padding:18px 18px 15px;min-height:132px;position:relative}}
.kpi:before{{content:"";position:absolute;left:0;top:0;height:3px;width:100%;background:var(--petrol)}}
.kpi:nth-child(2):before{{background:var(--amber)}}.kpi:nth-child(3):before{{background:#a55b32}}.kpi:nth-child(4):before{{background:#69777a}}
.kpi-label{{display:block;font-size:9px;letter-spacing:.13em;text-transform:uppercase;color:var(--muted);font-weight:850}}
.kpi strong{{display:block;font-size:38px;line-height:1;letter-spacing:-.05em;color:var(--petrol);margin:10px 0 8px}}
.kpi strong small{{font-size:13px;letter-spacing:0;color:var(--muted);font-weight:600;margin-left:3px}}
.kpi-note{{display:block;font-size:10px;color:var(--muted);line-height:1.4}}
.viz{{border:1px solid var(--line);background:var(--white);padding:12px;margin:16px 0 8px}}
.viz svg{{display:block;width:100%;height:auto}}
.viz-narrow{{display:none}}
.viz-caption{{font-size:10.5px;color:var(--muted);line-height:1.5;padding:6px 4px 0}}
.table-wrap{{overflow-x:auto;border:1px solid var(--line);background:var(--white);margin:16px 0 8px}}
.table-wrap .data-table{{min-width:620px;border:0}}
.table-wrap .data-table th:first-child,.table-wrap .data-table td:first-child{{padding-left:14px}}
.table-wrap .data-table th:last-child,.table-wrap .data-table td:last-child{{padding-right:14px}}
.analysis-grid{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}
.analysis-grid .panel{{min-height:100%}}
.toc{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 8px}}
.toc a{{font-size:10px;letter-spacing:.07em;text-transform:uppercase;border:1px solid var(--line);background:var(--white);padding:7px 9px;text-decoration:none;color:var(--petrol);font-weight:750}}
.toc a:hover{{border-color:var(--amber);color:var(--graphite)}}
.pull{{border-left:4px solid var(--amber);padding:5px 0 5px 18px;margin:22px 0;font-size:17px;line-height:1.55;color:var(--petrol);max-width:78ch}}
.badge.analysis{{border-color:#a9cabb;color:#276c55;background:#eef7f1}}
.section-note{{font-size:11px;color:var(--muted);line-height:1.6;margin-top:8px}}
@media(max-width:900px){{.kpi-grid{{grid-template-columns:1fr 1fr}}.analysis-grid{{grid-template-columns:1fr}}}}
@media(max-width:560px){{.kpi-grid{{grid-template-columns:1fr}}.kpi strong{{font-size:32px}}.table-wrap .data-table{{min-width:700px}}.viz-wide{{display:none}}.viz-narrow{{display:block}}}}
</style>
<div class="study-actions">
  <a class="btn primary" href="/data/v1/cis-3574-agregados.csv" download>Descargar datos (CSV)</a>
  <a class="btn ghost" href="/datos.html">Ver datos y método</a>
  <details><summary>Citar</summary><p>Castillo, M. (2026). «CIS 3574: la sanidad que funciona, pero no siempre llega a tiempo». OEIP. https://oeip.pruebapublica.com/estudios/cis-3574.html · Fuente: CIS 3574, campo 21–24 jul 2026.</p></details>
  <span class="next">Siguiente: <a href="/estudios/cis-3586.html">CIS 3586, contexto</a></span>
</div>
<section class="page-section" aria-label="Resumen del expediente">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Análisis publicado · datos de una encuesta, no de una evaluación electoral</strong><span>Este expediente analiza el Barómetro Sanitario. No es una estimación de voto ni una evaluación del CIS. Las comparaciones territoriales son descriptivas y declaran su base.</span></div></div>
  <div class="dossier-hero">
    <div>
      <p class="lede"><strong>Qué se mide.</strong> El CIS 3574 describe cómo se valora el sistema sanitario y cómo se accede a él. La lectura central no es un “aprobado” o un “suspenso”: es la tensión entre una atención bien valorada y una cadena de acceso que produce espera, renuncia y desplazamiento a urgencias o a la privada.</p>
      {cards.strip()}
    </div>
    <aside class="dossier-stamp">
      <div class="stamp-label">Ficha del expediente</div>
      <div class="stamp-big">CIS 3574</div>
      <p class="stamp-sub">Barómetro Sanitario 2026 · segunda oleada · 2.644 entrevistas.</p>
      <div class="stamp-badges"><span class="badge ok">Documental verified</span><span class="badge analysis">Análisis publicado</span><span class="badge context">Uso: salud pública</span></div>
      <p class="section-note">Campo: 21–24 de julio de 2026. Muestra no proporcional; `PESO` para el conjunto y `PESOCCAA` para comunidades autónomas.</p>
    </aside>
  </div>
  <nav class="toc" aria-label="Secciones del análisis"><a href="#ficha">Ficha</a><a href="#valoracion">Valoración</a><a href="#espera">Listas de espera</a><a href="#primaria">Primaria</a><a href="#especializada">Especializada</a><a href="#publico">Público/privado</a><a href="#ia">IA</a><a href="#territorio">Territorio</a><a href="#perfiles">Perfiles sociales</a><a href="#modelo">Modelo</a><a href="#limites">Límites</a><a href="#fuentes">Fuentes</a></nav>
</section>
{ficha}

<section class="page-section" id="valoracion">
  <div class="sectionhead"><div><p class="eyebrow">01 · Valoración general</p><h2>Aprueba con condiciones, no con satisfacción.</h2></div><p class="lede">La etiqueta “positiva” agrupa a quienes ven el sistema bastante bien y a quienes piden algunos cambios. Solo una minoría lo considera aceptable sin cambios.</p></div>
  <div class="viz">{p1_chart}<div class="viz-caption">Distribución de la valoración general del sistema sanitario público. El bloque positivo es la suma de las dos primeras categorías.</div></div>
  {source_line("P1", "2.644 entrevistas; categorías 1–4; N.S./N.C. incluidos en el denominador", "PESO (conjunto)")}
  <div class="analysis-grid" style="margin-top:22px">
    <div class="panel"><h3>Lo que sí puede afirmarse</h3><p class="small">El <strong>{fmt(p1["positiva"])} %</strong> valora positivamente, pero solo el <strong>{fmt(p1["bastante_bien"])} %</strong> dice que funciona bastante bien. El <strong>{fmt(p1["negativa"])} %</strong> se sitúa en las dos categorías negativas. La valoración media es <strong>{fmt(m["p2_mean"], 2)}/10</strong>.</p>{source_line("P2", f"{m['p2_n']} casos válidos en escala 1–10", "PESO (conjunto)")}</div>
    <div class="panel"><h3>Lo que no puede afirmarse</h3><p class="small">Que “la mayoría está satisfecha”. El <strong>52,7 %</strong> valora positivamente, pero solo el <strong>13,0 %</strong> considera que funciona bastante bien; el apoyo sin reservas es minoritario. Tampoco puede convertirse esta distribución en una serie temporal: es una sola oleada.</p></div>
  </div>
</section>

<section class="page-section" id="espera">
  <div class="sectionhead"><div><p class="eyebrow">02 · Listas de espera</p><h2>El problema que el propio sistema declara.</h2></div><p class="lede">La lista de espera no es una opinión aislada: es el punto donde la valoración del sistema se vuelve más negativa y donde aparece la mayor distancia entre atención recibida y atención disponible.</p></div>
  <div class="viz">{p14_chart}<div class="viz-caption">Valoración retrospectiva del problema de las listas de espera en los últimos doce meses.</div></div>
  {source_line("P14", "2.644 entrevistas; categorías 1–3; N.S./N.C. incluidos", "PESO (conjunto)")}
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Tiempo de espera poco o nada aceptable</th><th class="num">Porcentaje</th></tr></thead><tbody>
    <tr><td>Consultas de especialistas</td><td class="num">{fmt(m["p14_01"]["especialista"])} %</td></tr>
    <tr><td>Pruebas diagnósticas</td><td class="num">{fmt(m["p14_01"]["pruebas"])} %</td></tr>
    <tr><td>Intervención quirúrgica programada</td><td class="num">{fmt(m["p14_01"]["cirugia"])} %</td></tr>
    <tr><td>Consultas de atención primaria</td><td class="num">{fmt(m["p14_01"]["primaria"])} %</td></tr>
  </tbody></table></div>
  {source_line("P14_01_1–P14_01_4", "2.644 entrevistas; N.S./N.C. incluidos en el denominador", "PESO (conjunto); nota técnica Sanidad")}
  <div class="analysis-grid" style="margin-top:20px">
    <div class="panel"><h3>Espera declarada</h3><p class="small">El <strong>{fmt(p5c["mas_de_un_dia_sin_cita"])} %</strong> de quienes pidieron cita no la obtuvo para antes; un <strong>{fmt(p5c["mas_de_un_dia_cita_incomoda"])} %</strong> adicional tuvo una cita que no le venía bien. La espera media fue de <strong>{fmt(m["p5c_mean"], 2)} días</strong>; el <strong>{fmt(p5c["mismo_o_siguiente"])} %</strong> fue atendido el mismo día o el siguiente.</p>{source_line("P5C / P5C_01", "P5C se pregunta a quienes tuvieron una consulta con medicina de familia en la sanidad pública en los últimos 12 meses; base oficial 2.020. Para la media de días: 1.417 casos válidos en la nota técnica y 1.462 en el recálculo; esos 1.417/1.462 no son la base de los porcentajes. Mismo/siguiente: 21,5 % en el recálculo", "PESO (conjunto)")}
      <p class="section-note">Se usa la nota técnica: 21,0 % mismo/siguiente, 72,0 % sin cita antes y 4,7 % con cita no conveniente. El recálculo del microdato da 21,5 %, 73,7 % y 4,8 %; las diferencias son de base y tratamiento de casos.</p></div>
    <div class="panel"><h3>Especialista</h3><p class="small">La espera media desde primaria hasta el especialista fue de <strong>{fmt(m["p7a_mean"], 2)} días</strong>; el <strong>{fmt(m["p7a_over_6m"])} %</strong> esperó más de seis meses. En el seguimiento del mismo especialista, la media fue de <strong>{fmt(m["p7b_mean"], 2)} días</strong> y el <strong>{fmt(m["p7b_over_6m"])} %</strong> superó seis meses.</p>{source_line("P7A_0 / P7B_0", "484 y 512 casos con días válidos en la nota técnica; 482 y 567 en el recálculo con microdatos", "PESO (conjunto)")}</div>
  </div>
  <p class="pull">La lista de espera no aparece solo como un número: aparece como una experiencia que cambia el circuito asistencial.</p>
</section>

<section class="page-section" id="primaria">
  <div class="sectionhead"><div><p class="eyebrow">03 · Atención primaria</p><h2>El trato se valora; la puerta no siempre se abre.</h2></div><p class="lede">La atención de familia obtiene una valoración alta entre quienes la usan. La encuesta mide experiencias y percepciones declaradas, no capacidad asistencial objetiva; el problema se concentra en conseguir la cita y en el tiempo hasta ser atendido.</p></div>
  <div class="analysis-grid">
    <div class="panel"><h3>Uso y valoración</h3><p class="small">El <strong>82,2 %</strong> acudió a un médico de familia en los últimos doce meses. Entre quienes acudieron, el <strong>{fmt(p5f["positiva"])} %</strong> valora la atención como muy buena o buena.</p>{source_line("P5 / P5F", f"P5: 2.644; P5F: {p5f['n']} casos válidos; nota técnica: 2.020 usuarios de la pública", "PESO (conjunto)")}</div>
    <div class="panel"><h3>Barrera de acceso</h3><p class="small">El <strong>{fmt(p5a["no_consulto"])} %</strong> necesitó consultar y no lo consiguió. Entre quienes necesitaron consultar, el <strong>{fmt(p5a["no_consulto_entre_quienes_necesitaron"])} %</strong> no lo logró. El motivo principal fue no obtener cita: <strong>{fmt(p5a["motivo_sin_cita"])} %</strong> de quienes no pudieron. El <strong>{fmt(p5a["urgencias"])} %</strong> de esos casos acudió a urgencias.</p>{source_line("P5A / P5A_01 / P5A_02", "P5A: 2.644; P5A_01 y P5A_02: 617 personas que no pudieron consultar", "PESO (conjunto)")}</div>
  </div>
  <p class="pull">P5A no mide confianza en el médico: mide haber necesitado una consulta y no haber podido conseguirla. El problema es de acceso, no de confianza.</p>
</section>

<section class="page-section" id="especializada">
  <div class="sectionhead"><div><p class="eyebrow">04 · Atención especializada</p><h2>Buena atención, espera estructural.</h2></div><p class="lede">La especializada repite el mismo patrón: valoración positiva del encuentro clínico y una espera que se mide en meses, no en días.</p></div>
  <div class="analysis-grid">
    <div class="panel"><h3>Acceso y valoración</h3><p class="small">El <strong>{fmt(p7["consulta"])} %</strong> acudió al especialista. De ellos, <strong>{fmt(p7["solo_publica"])} %</strong> fue solo a la pública, <strong>{fmt(p7["solo_privada"])} %</strong> solo a la privada y <strong>{fmt(p7["ambas"])} %</strong> a ambas. La atención recibida se valora como buena o muy buena por el <strong>{fmt(p7["positiva"])} %</strong>.</p>{source_line("P7 / P7_01 / P7E", f"P7: 2.644; P7E: {p7['base_oficial']} casos en la nota técnica; recálculo microdatos: {fmt(p7['positiva_micro'])} % sobre {len([r for r in ROWS if r.get('P7E') in {'1','2','3','4','5'}])}", "PESO (conjunto)")}
      <p class="section-note"><strong>Contraste:</strong> Sanidad publica 78,5 % (base 1.138). El recálculo con los P7E válidos del microdato (1.180) da 79,3 %; la diferencia es de base/tratamiento de categorías. En el titular se usa la cifra oficial.</p></div>
    <div class="panel"><h3>La espera no es un detalle</h3><p class="small">El <strong>{fmt(m["p7a_over_6m"])} %</strong> esperó más de seis meses desde primaria; en el seguimiento, el <strong>{fmt(m["p7b_over_6m"])} %</strong> esperó más de seis meses. La media es de <strong>{fmt(m["p7a_mean"], 2)} días</strong> en la primera cita y <strong>{fmt(m["p7b_mean"], 2)} días</strong> en el seguimiento.</p>{source_line("P7A_0 / P7B_0", "484 y 512 casos con días válidos en la nota técnica; 482 y 567 en el recálculo con microdatos", "PESO (conjunto)")}</div>
  </div>
</section>

<section class="page-section" id="publico">
  <div class="sectionhead"><div><p class="eyebrow">05 · Público y privado</p><h2>Preferencia pública y uso privado.</h2></div><p class="lede">La defensa de la sanidad pública no excluye el uso de la privada. Los datos describen esa coexistencia; no identifican por sí solos la motivación del seguro ni permiten atribuirla a la espera.</p></div>
  <div class="viz">{public_chart}<div class="viz-caption">Elección de centro público o privado si pudiera elegir. Barras oscuras: público; barras ámbar: privado.</div></div>
  {source_line("P3_1–P3_4", "2.644 entrevistas; N.S./N.C. incluidos; “ambos” no se usa en las barras", "PESO (conjunto)")}
  <div class="analysis-grid" style="margin-top:20px">
    <div class="panel"><h3>Preferencia</h3><p class="small">Primaria pública: <strong>{fmt(p3["primaria"]["publico"])} %</strong>; especializada pública: <strong>{fmt(p3["especializada"]["publico"])} %</strong>; hospital público: <strong>{fmt(p3["hospital"]["publico"])} %</strong>; urgencias públicas: <strong>{fmt(p3["urgencias"]["publico"])} %</strong>.</p></div>
    <div class="panel"><h3>Práctica</h3><p class="small">El <strong>{fmt(p12["propio"])} %</strong> tiene seguro privado propio y el <strong>{fmt(p12["empresa"])} %</strong> lo tiene por empresa; el <strong>{fmt(p12["no"])} %</strong> no tiene. La coexistencia no es necesariamente una contradicción: puede ser una estrategia de acceso; la encuesta no identifica su motivación.</p>{source_line("P12", "2.644 entrevistas", "PESO (conjunto)")}</div>
  </div>
</section>

<section class="page-section" id="ia">
  <div class="sectionhead"><div><p class="eyebrow">06 · IA sanitaria</p><h2>Apoyo diagnóstico, no sustitución de la relación clínica.</h2></div><p class="lede">El conocimiento declarado de la IA es mayoritario, pero la comodidad es baja; “haber oído hablar” no equivale a familiaridad de uso. La tecnología se tolera mejor cuando interpreta una prueba que cuando ocupa el lugar de la conversación con el médico.</p></div>
  <div class="viz">{ai_chart}<div class="viz-caption">Comodidad media (1 = totalmente incómodo; 10 = totalmente cómodo) con cuatro usos de IA en salud.</div></div>
  {source_line("P23_1–P23_4", "2.644 entrevistas; N válido entre 2.571 y 2.626; escala 1–10", "PESO (conjunto)")}
  <p class="section-note"><strong>Criterio:</strong> los porcentajes de “totalmente incómodo” usan el total de 2.644, con N.S./N.C. en el denominador; las medias usan solo respuestas válidas (2.571–2.626).</p>
  <div class="analysis-grid" style="margin-top:20px">
    <div class="panel"><h3>Conocimiento</h3><p class="small">El <strong>{fmt(m["p22_yes"])} %</strong> ha oído hablar de herramientas de IA aplicadas a la salud o los servicios sanitarios.</p>{source_line("P22", "2.644 entrevistas", "PESO (conjunto)")}</div>
    <div class="panel"><h3>Incomodidad</h3><p class="small">Se siente totalmente incómodo con hablar con una IA el <strong>{fmt(p23["hablar"]["incomodo"])} %</strong>; con una operación robótica, el <strong>{fmt(p23["robot"]["incomodo"])} %</strong>; con la lectura automática de radiografías, el <strong>{fmt(p23["radiografia"]["incomodo"])} %</strong>; con el seguimiento virtual, el <strong>{fmt(p23["seguimiento"]["incomodo"])} %</strong>.</p>{source_line("P23_1–P23_4", "2.644 entrevistas; categoría 1 de la escala 1–10", "PESO (conjunto)")}</div>
  </div>
</section>

<section class="page-section" id="territorio">
  <div class="sectionhead"><div><p class="eyebrow">07 · Lectura territorial</p><h2>Comunidades autónomas: describir, no rankear.</h2></div><p class="lede">El microdatos permite estimaciones por comunidad autónoma con PESOCCAA. La tabla se ordena alfabéticamente y muestra el tamaño muestral: no es un ranking ni una prueba de significación.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Comunidad autónoma</th><th class="num">n</th><th class="num">Aprox. orientativa MAS</th><th class="num">Valoración positiva P1</th><th class="num">Listas de espera peor P14</th><th class="num">No pudo consultar P5A</th></tr></thead>
    <tbody>{ccaa_rows}</tbody>
  </table></div>
  {source_line("P1 / P14 / P5A", "Entre 30 y 314 casos por comunidad; total 2.644", "PESOCCAA en cada comunidad; PESO en el total", "aproximación orientativa ±1/√n bajo muestreo aleatorio simple; no incorpora diseño ni ponderación y no es un intervalo de confianza calculado")}
  <div class="note-box"><strong>Advertencia territorial.</strong> La muestra no se diseñó para ordenar comunidades ni provincias. Ceuta (n=32) y Melilla (n=30) tienen una aproximación orientativa de ±18 puntos bajo MAS: sus porcentajes son <strong>no concluyentes</strong> y no deben usarse para comparar. Murcia (n=117) ronda ±9 puntos. No se publican rankings provinciales ni municipales: 22 de las 52 provincias tienen menos de 30 casos y el diseño no garantiza estimaciones municipales.</div>
</section>

<section class="page-section" id="perfiles">
  <div class="sectionhead"><div><p class="eyebrow">08 · Perfiles sociales</p><h2>La barrera de acceso no sigue un gradiente simple.</h2></div><p class="lede">Porcentaje que no pudo consultar con medicina de familia entre quienes necesitaron hacerlo (P5A). Base: 2.153 personas; se excluyen quienes no necesitaron consultar, mutualidades y N.S./N.C. Porcentajes ponderados con PESO; intervalo aproximado del 95 %.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Grupo</th><th class="num">n</th><th class="num">No pudo consultar</th><th class="num">IC 95 % aprox.</th></tr></thead>
    <tbody>
      <tr><td><strong>Total</strong></td><td class="num">2.153</td><td class="num">29,3 %</td><td class="num">27,4–31,2</td></tr>
      <tr><td>Edad 18–34</td><td class="num">392</td><td class="num">31,0 %</td><td class="num">26,4–35,6</td></tr>
      <tr><td>Edad 35–49</td><td class="num">538</td><td class="num">36,1 %</td><td class="num">32,0–40,2</td></tr>
      <tr><td>Edad 50–64</td><td class="num">722</td><td class="num">31,1 %</td><td class="num">27,7–34,5</td></tr>
      <tr><td>Edad 65+</td><td class="num">501</td><td class="num">19,3 %</td><td class="num">15,8–22,8</td></tr>
      <tr><td>Sin estudios / primaria</td><td class="num">97</td><td class="num">18,7 %</td><td class="num">10,9–26,5</td></tr>
      <tr><td>Secundaria 1.ª</td><td class="num">283</td><td class="num">28,0 %</td><td class="num">22,8–33,2</td></tr>
      <tr><td>Secundaria 2.ª</td><td class="num">301</td><td class="num">29,6 %</td><td class="num">24,4–34,8</td></tr>
      <tr><td>FP</td><td class="num">449</td><td class="num">37,2 %</td><td class="num">32,7–41,7</td></tr>
      <tr><td>Superiores</td><td class="num">1.008</td><td class="num">31,0 %</td><td class="num">28,1–33,9</td></tr>
      <tr><td>Ingresos &lt; 1.100 €</td><td class="num">192</td><td class="num">31,7 %</td><td class="num">25,1–38,3</td></tr>
      <tr><td>Ingresos 1.100–1.800 €</td><td class="num">422</td><td class="num">30,2 %</td><td class="num">25,8–34,6</td></tr>
      <tr><td>Ingresos 1.801–2.700 €</td><td class="num">431</td><td class="num">28,5 %</td><td class="num">24,2–32,8</td></tr>
      <tr><td>Ingresos 2.701–3.900 €</td><td class="num">442</td><td class="num">31,7 %</td><td class="num">27,4–36,0</td></tr>
      <tr><td>Ingresos 3.901–5.000 €</td><td class="num">358</td><td class="num">32,5 %</td><td class="num">27,6–37,4</td></tr>
      <tr><td>Ingresos &gt; 5.000 €</td><td class="num">227</td><td class="num">24,6 %</td><td class="num">19,0–30,2</td></tr>
      <tr><td>Clase baja / trabajadora</td><td class="num">660</td><td class="num">31,1 %</td><td class="num">27,6–34,6</td></tr>
      <tr><td>Clase media-baja</td><td class="num">257</td><td class="num">30,2 %</td><td class="num">24,6–35,8</td></tr>
      <tr><td>Clase media-media</td><td class="num">926</td><td class="num">28,8 %</td><td class="num">25,9–31,7</td></tr>
      <tr><td>Clase alta / media-alta</td><td class="num">105</td><td class="num">28,7 %</td><td class="num">20,0–37,4</td></tr>
    </tbody>
  </table></div>
  <div class="two-col" style="margin-top:20px">
    <div class="panel"><h3>Hallazgo</h3><p class="small">El grupo de <strong>35–49 años</strong> declara la barrera más alta (<strong>36,1 %</strong>); el de <strong>65+</strong>, la más baja (<strong>19,3 %</strong>). La diferencia es de <strong>16,8 pp</strong> y los intervalos no se solapan. FP también queda alto (<strong>37,2 %</strong>), pero con una base menor y sin control de edad.</p></div>
    <div class="panel"><h3>Interpretación</h3><p class="small">No aparece un gradiente socioeconómico simple: los ingresos y la clase subjetiva no ordenan la barrera de forma monotónica. La edad y el tipo de inserción laboral o educativo pueden estar capturando necesidades y experiencias distintas. Es una asociación descriptiva, no una relación causal.</p></div>
    <div class="panel"><h3>Límite</h3><p class="small">P5A mide <strong>haber necesitado y no haber podido consultar</strong>, no la calidad de la atención. La base excluye a quienes no necesitaron consultar. Los intervalos son aproximados, no corrigen el diseño ni comparaciones múltiples. Las submuestras de 97 o 105 personas son frágiles.</p></div>
    <div class="panel"><h3>Pregunta pendiente</h3><p class="small">¿La barrera de 35–49 años se mantiene al controlar situación laboral, hijos a cargo, territorio y uso previo de urgencias? Responderlo exige un modelo y bases por subgrupo, no otra tabla descriptiva sin control.</p></div>
  </div>
  <p class="source-line"><b>Pregunta:</b> P5A · <b>Base:</b> 2.153 personas que necesitaron consultar (excluye “no ha necesitado”, mutualidad, N.S./N.C.) · <b>Ponderación:</b> PESO · <b>Procedencia:</b> CIS 3574, microdatos MD3574.</p>
  <p class="section-note"><strong>Bases:</strong> el total ponderado es 29,3 %; el 28,7 % de clase alta/media-alta es una submuestra de 105 personas, no el total. El 28,7 % anterior del total era el recuento sin ponderar. La tabla usa PESO. Los bloques de estudios, ingresos y clase social no suman 2.153 porque tienen no respuesta; no se imputa.</p>
</section>

<section class="page-section" id="modelo">
  <div class="sectionhead"><div><p class="eyebrow">09 · Modelo exploratorio</p><h2>La diferencia bruta de edad no se sostiene al controlar otras variables.</h2></div><p class="lede">Regresión logística ponderada con PESO: barrera P5A sobre edad, sexo, estudios, ingresos, situación laboral y enfermedad crónica. n=2.045 con predictores completos; 596 casos de barrera. Intervalos por bootstrap agrupado por provincia (400 réplicas).</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Factor</th><th class="num">OR ajustada</th><th class="num">IC 95 %</th><th>Lectura</th></tr></thead>
    <tbody>
      <tr><td><strong>Edad 35–49</strong> (ref. 18–34)</td><td class="num">1,20</td><td class="num">0,80–1,72</td><td>La brecha bruta se atenúa y no es concluyente.</td></tr>
      <tr><td><strong>Edad 65+</strong> (ref. 18–34)</td><td class="num">0,60</td><td class="num">0,24–1,37</td><td>Intervalo amplio; no permite afirmar una diferencia.</td></tr>
      <tr><td><strong>Mujer</strong> (ref. hombre)</td><td class="num">1,30</td><td class="num">1,02–1,69</td><td>Señal débil; no se ajusta por comparaciones múltiples.</td></tr>
      <tr><td><strong>FP</strong> (ref. superiores)</td><td class="num">1,26</td><td class="num">0,95–1,62</td><td>Compatible con el azar; no concluyente.</td></tr>
      <tr><td><strong>Ingresos &gt; 5.000 €</strong> (ref. 1.100–1.800 €)</td><td class="num">0,69</td><td class="num">0,47–1,05</td><td>Frontera; no permite hablar de gradiente.</td></tr>
      <tr><td><strong>Enfermedad crónica</strong> (ref. no)</td><td class="num">1,21</td><td class="num">0,94–1,61</td><td>No concluyente.</td></tr>
    </tbody>
  </table></div>
  <div class="two-col" style="margin-top:20px">
    <div class="panel"><h3>Hallazgo</h3><p class="small">La diferencia descriptiva de <strong>35–49</strong> frente a <strong>65+</strong> (36,1 % vs 19,3 %) no se reproduce como efecto ajustado: OR 1,20 con IC que cruza 1. La edad sigue siendo una pista, pero el modelo no sostiene que sea un factor independiente con esta base.</p></div>
    <div class="panel"><h3>Interpretación</h3><p class="small">Parte de la diferencia bruta podría deberse a composición por estudios, ingresos, situación laboral o salud crónica. La señal de <strong>mujer</strong> es débil y única; no debe convertirse en una conclusión fuerte sin corregir comparaciones múltiples.</p></div>
    <div class="panel"><h3>Límite</h3><p class="small">Modelo logístico ponderado, no diseño complejo completo: no incorpora estratos, PSU ni efectos de diseño; el bootstrap por provincia es una aproximación. La muestra se reduce a 2.045 por predictores incompletos. No es causal.</p></div>
    <div class="panel"><h3>Pregunta pendiente</h3><p class="small">¿Se mantiene la señal de sexo y desaparece la de edad con un modelo que incluya interacciones edad×situación laboral, hijos a cargo, territorio y uso previo de urgencias? Requiere un diseño y una base más fina, no otro modelo decorativo.</p></div>
  </div>
  <p class="source-line"><b>Modelo:</b> logístico ponderado; referencia de edad 18–34; errores bootstrap agrupados por provincia; 400 réplicas; PESO. <b>Código:</b> <a href="https://github.com/mcasrom/oeip-osint-public/blob/main/scripts/cis3574_model.py" target="_blank" rel="noopener">scripts/cis3574_model.py</a>.</p>
</section>

<section class="page-section" id="limites">
  <div class="sectionhead"><div><p class="eyebrow">10 · Conclusiones y límites</p><h2>Lo que el dato sostiene y lo que no.</h2></div><p class="lede">La conclusión útil no es “la sanidad está bien” ni “la sanidad está mal”. Es que la relación clínica se valora mejor que la capacidad de acceder a ella.</p></div>
  <div class="analysis-grid">
    <div class="panel"><h3>Tensiones</h3><ul class="small"><li>Valoración positiva del trato y percepción negativa de la lista de espera.</li><li>Preferencia por lo público y uso de lo privado, sin una motivación medida.</li><li>Digitalización y IA con baja comodidad, especialmente cuando sustituyen la relación clínica.</li><li>Acceso desigual: la barrera de primaria se convierte en urgencias o en renuncia.</li></ul></div>
    <div class="panel"><h3>Límites</h3><ul class="small"><li>Submuestra de 2.644; campo de cuatro días (21–24 julio 2026) y afijación no proporcional.</li><li>No es un panel: no permite seguir a las mismas personas entre oleadas.</li><li>Submuestras autonómicas pequeñas; no hay prueba de significación ni ranking.</li><li>No se estiman provincias, municipios, escaños ni resultados electorales.</li><li>Las preguntas de IA y digitalización no forman un índice general de aceptación tecnológica.</li></ul></div>
  </div>
  <p class="pull">La brecha no está en cómo se trata al paciente cuando entra. Está en lo que ocurre antes de que pueda entrar.</p>
  <p class="note-box"><strong>Conclusión OEIP:</strong> el CIS 3574 es un expediente de salud pública, no una evaluación electoral. Sirve para mostrar una tensión entre calidad percibida y acceso; no para ordenar comunidades ni para pronosticar el 29N.</p>
</section>

<section class="page-section" id="fuentes">
  <div class="sectionhead"><div><p class="eyebrow">11 · Método y trazabilidad</p><h2>Cada cifra tiene pregunta, base y ponderación.</h2></div><p class="lede">Las tablas y los SVG se calculan desde los microdatos MD3574. Los originales se conservan fuera de la web pública; esta página solo publica resultados y visualizaciones.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Resultado</th><th>Pregunta</th><th>Base</th><th>Ponderación</th><th>Procedencia</th></tr></thead>
    <tbody>
      <tr><td>Valoración general</td><td>P1 / P2</td><td>2.644 / 2.633 válidos</td><td>PESO</td><td>CIS 3574; PDF y microdatos</td></tr>
      <tr><td>Listas de espera</td><td>P14</td><td>2.644</td><td>PESO</td><td>CIS 3574; PDF y microdatos</td></tr>
      <tr><td>Acceso a primaria</td><td>P5 / P5A / P5C</td><td>2.644 / 617 / 2.020</td><td>PESO</td><td>CIS 3574; PDF y microdatos</td></tr>
      <tr><td>Especializada</td><td>P7 / P7A_0 / P7B_0</td><td>2.644 / 484 / 512</td><td>PESO</td><td>CIS 3574; nota técnica y microdatos; recálculo 482/567</td></tr>
      <tr><td>Público/privado</td><td>P3 / P12</td><td>2.644</td><td>PESO</td><td>CIS 3574; PDF y microdatos</td></tr>
      <tr><td>IA sanitaria</td><td>P22 / P23</td><td>2.644 / 2.571–2.626</td><td>PESO</td><td>CIS 3574; PDF y microdatos</td></tr>
    </tbody>
  </table></div>
  <p class="source-line">Ficha: 2.644 entrevistas; campo 21–24 julio 2026; muestra no proporcional; 17 comunidades autónomas, Ceuta y Melilla. Documentos y microdatos originales: archivo interno del OEIP, no publicados. Los porcentajes se han recalculado desde los microdatos y se han contrastado con el PDF de resultados.</p>
  <p class="source-line">Uso de los datos: análisis descriptivo. No hay inferencia causal, no hay proyección electoral y no hay una nota global del CIS.</p>
  <p class="source-line">Recalculado desde los microdatos. Cuando el tratamiento de casos o la ponderación difiere del PDF, se declara la base utilizada; por eso algunas medias o porcentajes pueden diferir ligeramente de la tabulación oficial.</p>
  <p class="source-line"><a class="btn ghost" href="/data/v1/cis-3574-agregados.csv" download style="border-color:var(--line);color:var(--petrol)">Descargar CSV agregado</a> · sin microdatos ni filas individuales.</p>
</section>
</main>'''
    return body


def build_page(layout, pagehero) -> str:
    body = build_body(layout, pagehero)
    return layout(
        "CIS 3574 · Barómetro Sanitario 2026, 2.ª oleada",
        "Análisis del CIS 3574: valoración sanitaria, listas de espera, atención primaria y especializada, elección público/privada e IA, con tablas y gráficos calculados desde los microdatos.",
        body,
        "/estudios.html",
        canonical="/estudios/cis-3574.html",
        og_image="/assets/og/cis-3574.png",
    )


AGG_HEADERS = ["estudio", "pregunta", "indicador", "categoria", "valor", "unidad", "base", "ponderacion", "procedencia"]


def write_aggregate_csv(path: Path) -> None:
    """Publica solo agregados; nunca microdatos ni filas individuales."""
    m = build_metrics()
    rows = []

    def add(question: str, indicator: str, category: str, value: float, unit: str, base: str, weighting: str, source: str = "CIS 3574 / OEIP") -> None:
        rows.append({
            "estudio": "3574", "pregunta": question, "indicador": indicator,
            "categoria": category, "valor": f"{value:.2f}", "unidad": unit,
            "base": base, "ponderacion": weighting, "procedencia": source,
        })

    p1, p14, p5a, p5c, p7, p3, p5f, p12, p23 = (m[k] for k in ("p1", "p14", "p5a", "p5c", "p7", "p3", "p5f", "p12", "p23"))
    for key, label in (("bastante_bien", "Funciona bastante bien"), ("algunos_cambios", "Funciona bien, con cambios"), ("fundamentales", "Necesita cambios fundamentales"), ("profundos", "Funciona mal")):
        add("P1", "Valoración del sistema", label, p1[key], "%", "2.644", "PESO")
    add("P2", "Satisfacción media", "Escala 1–10", m["p2_mean"], "puntos", "2.633 válidos", "PESO")
    for key, label in (("mejorado", "Ha mejorado"), ("empeorado", "Ha empeorado"), ("igual", "Sigue igual"), ("nsnc", "N.S./N.C.")):
        add("P14", "Evolución de listas de espera", label, p14[key], "%", "2.644", "PESO")
    add("P5A", "No pudo consultar", "Sí", p5a["no_consulto"], "%", "2.644", "PESO")
    add("P5A_02", "Acudió a urgencias", "Sí", p5a["urgencias"], "%", "617", "PESO")
    add("P5C", "Esperó más de un día", "No había cita antes", p5c["mas_de_un_dia_sin_cita"], "%", "2.020", "PESO / nota técnica")
    add("P5C", "Atendido mismo día o siguiente", "Sí", p5c["mismo_o_siguiente"], "%", "2.020", "PESO / nota técnica")
    add("P5C_01", "Espera media", "Días", m["p5c_mean"], "días", "1.417", "PESO")
    add("P7", "Acudió al especialista", "Sí", p7["consulta"], "%", "2.644", "PESO")
    add("P7E", "Valoración positiva del especialista", "Muy buena + buena", p7["positiva"], "%", "1.138", "PESO / nota técnica")
    add("P7A_0", "Espera media hasta especialista", "Días", m["p7a_mean"], "días", "484", "PESO")
    add("P7B_0", "Espera media en seguimiento", "Días", m["p7b_mean"], "días", "512", "PESO")
    for key, label in (("especialista", "Especialistas"), ("pruebas", "Pruebas diagnósticas"), ("cirugia", "Cirugía programada"), ("primaria", "Atención primaria")):
        add("P14_01", "Tiempo poco o nada aceptable", label, m["p14_01"][key], "%", "2.644", "PESO / nota técnica")
    for key, label in (("primaria", "Primaria"), ("especializada", "Especializada"), ("hospital", "Hospital"), ("urgencias", "Urgencias")):
        add("P3", "Preferencia por centro público", label, p3[key]["publico"], "%", "2.644", "PESO")
    add("P12", "Seguro privado propio", "Sí", p12["propio"], "%", "2.644", "PESO")
    add("P22", "Ha oído hablar de IA sanitaria", "Sí", m["p22_yes"], "%", "2.644", "PESO")
    for key, label in (("hablar", "Hablar con una IA"), ("robot", "Cirugía robótica"), ("radiografia", "Radiografía con IA"), ("seguimiento", "Seguimiento virtual")):
        add("P23_1–P23_4", "Comodidad media", label, p23[key]["mean"], "puntos 1–10", "2.571–2.626 válidos", "PESO")
        add("P23_1–P23_4", "Totalmente incómodo", label, p23[key]["incomodo"], "%", "2.644", "PESO")
    for item in m["ccaa"]:
        add("P1", "Valoración positiva por CCAA", item["label"], item["p1_positiva"], "%", str(item["n"]), "PESOCCAA")
        add("P14", "Listas de espera peor por CCAA", item["label"], item["p14_empeorado"], "%", str(item["n"]), "PESOCCAA")
        add("P5A", "No pudo consultar por CCAA", item["label"], item["p5a_no_consulto"], "%", str(item["n"]), "PESOCCAA")

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=AGG_HEADERS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_web
    out = ROOT / "web" / "estudios" / "cis-3574.html"
    out.write_text(build_page(build_web.layout, build_web.pagehero), encoding="utf-8")
    print(out)
