#!/usr/bin/env python3
"""Genera el expediente y el dataset público de Ciberseguridad 2026.

Fuente estructurada: data/processed/ciberseguridad-2026.json
Plantilla HTML: templates/ciberseguridad-2026.html
Salidas: web/estudios/ciberseguridad-2026.html, web/data/v1/ciberseguridad-2026.{csv,json}
y copias en web/data/releases/0.5.0/.
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "processed" / "ciberseguridad-2026.json"
TEMPLATE = ROOT / "templates" / "ciberseguridad-2026.html"
WEB = ROOT / "web"
OUT_HTML = WEB / "estudios" / "ciberseguridad-2026.html"
OUT_JSON = WEB / "data" / "v1" / "ciberseguridad-2026.json"
OUT_CSV = WEB / "data" / "v1" / "ciberseguridad-2026.csv"
RELEASE = WEB / "data" / "releases" / "0.5.0"

CSV_FIELDS = [
    "id", "fuente", "indicador", "descripcion", "valor", "unidad", "territorio",
    "periodo", "universo", "base_calculo", "estado_validacion", "publicable",
    "limitacion", "archivo_origen", "referencia_documental",
]


def publicable(estado: str) -> str:
    return {
        "VERIFIED": "SI",
        "VERIFIED_WITH_LIMITATIONS": "SI_CON_LIMITACIONES",
        "PROVISIONAL": "SI",
    }.get(estado, "NO")


def rows_html(indicators: list[dict]) -> str:
    out = []
    for item in indicators:
        cells = [
            item.get("id", ""), item.get("fuente", ""), item.get("indicador", ""),
            item.get("valor", ""), item.get("territorio", ""), item.get("periodo", ""),
            item.get("estado_validacion", ""),
        ]
        out.append("<tr>" + "".join(f"<td>{html.escape(str(c), quote=True)}</td>" for c in cells) + "</tr>")
    return "".join(out)


def write_csv(indicators: list[dict]) -> None:
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        for item in indicators:
            row = {
                "id": item.get("id", ""),
                "fuente": item.get("fuente", ""),
                "indicador": item.get("indicador", ""),
                "descripcion": item.get("descripcion", ""),
                "valor": item.get("valor", ""),
                "unidad": item.get("unidad", ""),
                "territorio": item.get("territorio", ""),
                "periodo": item.get("periodo", ""),
                "universo": item.get("universo", ""),
                "base_calculo": item.get("base_calculo", ""),
                "estado_validacion": item.get("estado_validacion", ""),
                "publicable": publicable(item.get("estado_validacion", "")),
                "limitacion": item.get("limitaciones", ""),
                "archivo_origen": item.get("archivo_origen", ""),
                "referencia_documental": item.get("referencia_documental", ""),
            }
            writer.writerow(row)


def main() -> int:
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    indicators = data.get("indicadores", [])
    if not indicators:
        raise SystemExit("La fuente no contiene indicadores")
    data["resumen"]["total_indicadores_incluidos"] = len(indicators)
    from collections import Counter
    data["resumen"]["por_estado"] = dict(Counter(x.get("estado_validacion", "") for x in indicators))
    data["version"] = data.get("version", "v0.5.0")
    data["id"] = data.get("id", "ciberseguridad-2026")
    data["title"] = data.get("title", data.get("titulo", "Ciberseguridad en España 2026"))
    data["source"] = data.get("source", "CIS / Comisión Europea / Eurostat / ONTSI")
    data["updated"] = data.get("updated", "2026-12-22")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv(indicators)

    updated_iso = data.get("updated", "2027-01-01T11:52:06Z")
    try:
        dt = datetime.fromisoformat(updated_iso.replace("Z", "+00:00"))
        updated_display = dt.strftime("%Y-%m-%d · %H:%M UTC")
        updated_short = dt.strftime("%d/%m · %H:%M UTC")
    except ValueError:
        updated_display = updated_iso
        updated_short = updated_iso
    template = TEMPLATE.read_text(encoding="utf-8")
    page = template.replace("{{TOTAL}}", str(len(indicators))).replace("<!--CIBER_TABLE_ROWS-->", rows_html(indicators))
    page = page.replace("{{VERSION}}", data["version"]).replace("{{UPDATED_ISO}}", updated_iso).replace("{{UPDATED_DISPLAY}}", updated_display).replace("{{UPDATED_SHORT}}", updated_short)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(page, encoding="utf-8")

    RELEASE.mkdir(parents=True, exist_ok=True)
    for src in (OUT_JSON, OUT_CSV):
        (RELEASE / src.name).write_bytes(src.read_bytes())
    print(f"ciberseguridad: {len(indicators)} indicadores · HTML/JSON/CSV actualizados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
