#!/usr/bin/env python3
"""Actualiza los últimos 10 Eurobarómetros y los últimos 10 estudios del CIS.

Fuentes oficiales:
- Eurobarómetro: API pública del buscador de la Comisión Europea.
- CIS: catálogo público de estudios (HTML estático).

El script no publica microdatos. Si una fuente falla, no sobrescribe el JSON
anterior y devuelve error para que el cron quede registrado.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "data" / "processed" / "recientes.json"
EB_URL = "https://europa.eu/eurobarometer/api/survey/search"
EB_SERIES = "https://europa.eu/eurobarometer/api/metadata/serie/get/all"
EB_THEMES = "https://europa.eu/eurobarometer/api/metadata/theme/get/all"
CIS_URL = "https://www.cis.es/estudios/catalogo?catalogo=estudio&sort=createDateBDE-&t=0"
CIS_READER = "https://r.jina.ai/http://https://www.cis.es/estudios/catalogo?catalogo=estudio&sort=createDateBDE-&t=0"
UA = "OEIP/0.5 (+https://oeip.pruebapublica.com; contacto: info@pruebapublica.com)"

# Avances que el catálogo dinámico del CIS puede no listar todavía; se fusionan y ordenan.
CIS_AVANCES = [
    {
        "id": "3594",
        "estudio": "3594",
        "titulo": "Barómetro de diciembre 2026",
        "fecha": "2026-12-17",
        "tema": "Barómetro",
        "url": "https://www.cis.es/documents/d/guest/es3594mar_A-pdf",
    }
]

EB_PAYLOAD = {
    "searchString": None,
    "surveyNumber": None,
    "serieCode": None,
    "methodCode": None,
    "themeCode": None,
    "publicationDateFrom": None,
    "publicationDateTo": None,
    "fieldworkStartDate": None,
    "fieldworkEndDate": None,
    "institution": None,
    "page": 1,
    "size": 100,
    "orderBy": ["publication"],
    "desc": True,
}


def fetch(url: str, data: dict | None = None) -> bytes:
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "User-Agent": UA,
            "Accept": "application/json, text/html;q=0.9, */*;q=0.8",
            "Content-Type": "application/json",
            "X-Requested-With": "XMLHttpRequest",
            "Origin": "https://europa.eu",
            "Referer": "https://europa.eu/eurobarometer/surveys/browse/all",
        },
        method="POST" if data is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"{url}: HTTP {response.status}")
        return response.read()


def first(value, fallback: str = "") -> str:
    return str(value[0]) if isinstance(value, list) and value else fallback


def iso_date(value: str) -> str:
    return value[:10] if value else ""


def institution_label(code: str) -> str:
    return {"EP": "Parlamento Europeo", "EC": "Comisión Europea"}.get(code, code or "Sin institución")


def fetch_eb_metadata() -> tuple[dict[str, str], dict[str, str]]:
    series = {row["code"]: row["description"] for row in json.loads(fetch(EB_SERIES))}
    themes = {row["code"]: row["description"] for row in json.loads(fetch(EB_THEMES))}
    return series, themes


def parse_eb(payload: dict, series: dict[str, str], themes: dict[str, str]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for result in payload.get("results", []):
        meta = result.get("metadata", {})
        group = str(result.get("groupById") or first(meta.get("surveyReference")))
        if not group or group in seen:
            continue
        seen.add(group)
        series_code = first(meta.get("series"))
        theme = series.get(series_code, "")
        if not theme:
            for code in meta.get("eurovocTags", []):
                if themes.get(code):
                    theme = themes[code]
                    break
        title = first(meta.get("surveyTitle"), result.get("title") or "Sin título")
        out.append({
            "id": group,
            "titulo": html.unescape(title),
            "fecha": iso_date(first(meta.get("publicationDate"))),
            "tema": html.unescape(theme or "Sin clasificar"),
            "institucion": institution_label(first(meta.get("publisherInstitution"))),
            "url": f"https://europa.eu/eurobarometer/surveys/detail/{group}",
        })
        if len(out) == 10:
            break
    return out


def cis_theme(title: str) -> str:
    low = title.lower()
    if "preelectoral" in low:
        return "Preelectoral"
    if "postelectoral" in low:
        return "Postelectoral"
    if "barómetro sanitario" in low or "barometro sanitario" in low:
        return "Barómetro sanitario"
    if "barómetro" in low or "barometro" in low:
        return "Barómetro"
    if "índice de confianza" in low or "indice de confianza" in low:
        return "Confianza del consumidor"
    if "tendencias sociales" in low:
        return "Tendencias sociales"
    return "Otros estudios"


def parse_cis_reader(source: str) -> list[dict[str, str]]:
    """Extrae la lista del lector de la página dinámica del CIS."""
    out: list[dict[str, str]] = []
    pattern = re.compile(
        r"\[([^\]]+)\]\((https://www\.cis\.es/(?:es/estudios|en/studies)/(?!catalogue)[^)\s]+)[^)]*\).{0,500}?Estudio\s+(\d+).{0,100}?(\d{2}/\d{2}/\d{4})",
        re.S,
    )
    for title, url, study, date in pattern.findall(source):
        title = html.unescape(re.sub(r"<[^>]+>", "", title)).strip()
        url = url.replace("/en/surveys/", "/es/estudios/").replace("/en/studies/", "/es/estudios/").split("?")[0]
        day, month, year = date.split("/")
        out.append({
            "id": study,
            "estudio": study,
            "titulo": title,
            "fecha": f"{year}-{month}-{day}",
            "tema": cis_theme(title),
            "url": url,
        })
        if len(out) == 10:
            break
    return out


def parse_cis(source: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    blocks = re.findall(r'<article class="jdt-card[^"]*"[^>]*>(.*?)</article>', source, re.S)
    for block in blocks:
        href = re.search(r'href="(https://www\.cis\.es/en/surveys/[^"]+)"', block)
        title_match = re.search(r'title="([^"]+)"', block) or re.search(r'class="card-content__title[^>]*>(.*?)</a>', block, re.S)
        study = re.search(r'Study\s+(\d+)', block)
        date = re.search(r'(\d{2})/(\d{2})/(\d{4})', block)
        if not href or not title_match or not study or not date:
            continue
        title = html.unescape(re.sub(r"<[^>]+>", "", title_match.group(1))).strip()
        url = href.group(1).replace("/en/surveys/", "/es/estudios/")
        out.append({
            "id": study.group(1),
            "estudio": study.group(1),
            "titulo": title,
            "fecha": f"{date.group(3)}-{date.group(2)}-{date.group(1)}",
            "tema": cis_theme(title),
            "url": url,
        })
        if len(out) == 10:
            break
    return out


def build_payload() -> dict:
    series, themes = fetch_eb_metadata()
    eb = parse_eb(json.loads(fetch(EB_URL, EB_PAYLOAD)), series, themes)
    cis = []
    try:
        cis = parse_cis_reader(fetch(CIS_READER).decode("utf-8", errors="replace"))
    except Exception as exc:
        print(f"CIS reader: {exc}", file=sys.stderr)
    if not cis:
        cis = parse_cis(fetch(CIS_URL).decode("utf-8", errors="replace"))
    if len(eb) != 10:
        raise RuntimeError(f"Eurobarómetro: {len(eb)} resultados, se esperaban 10")
    for avance in CIS_AVANCES:
        if not any(x.get("id") == avance["id"] for x in cis):
            cis.append(avance)
    cis.sort(key=lambda x: x.get("fecha", ""), reverse=True)
    cis = cis[:10]
    if len(cis) != 10:
        raise RuntimeError(f"CIS: {len(cis)} resultados, se esperaban 10")
    return {
        "updated": datetime.now(timezone.utc).isoformat(timespec="minutes"),
        "fuentes": {
            "eurobarometro": "https://europa.eu/eurobarometer/surveys/browse/all",
            "cis": CIS_URL,
        },
        "eurobarometros": eb,
        "cis": cis,
    }


def write_payload(payload: dict, output: Path, publish: Path | None = None) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    output.write_text(text, encoding="utf-8")
    if publish:
        target = publish / "data" / "v1" / "recientes.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--publish", type=Path, help="Raíz pública, p. ej. /var/www/oeip-public")
    parser.add_argument("--check", action="store_true", help="Comprueba sin escribir")
    args = parser.parse_args()
    try:
        payload = build_payload()
    except Exception as exc:
        print(f"recientes: FALLO · {exc}", file=sys.stderr)
        return 1
    if args.check:
        print(f"recientes: OK · {len(payload['eurobarometros'])} Eurobarómetros · {len(payload['cis'])} CIS")
        return 0
    write_payload(payload, args.output, args.publish)
    print(
        f"recientes: OK · {len(payload['eurobarometros'])} Eurobarómetros · "
        f"{len(payload['cis'])} CIS · {payload['updated']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
