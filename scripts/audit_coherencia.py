#!/usr/bin/env python3
"""Auditoría de coherencia entre catálogo, estudios, datos, fichas y documentación."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"

STUDIES = {
    "Vivienda 2026": "/estudios/vivienda-2026.html",
    "Ciberseguridad 2026": "/estudios/ciberseguridad-2026.html",
    "Confianza, seguridad y desinformación": "/estudios/confianza-seguridad.html",
    "CIS 3587": "/estudios/cis-3587.html",
    "CIS 3586": "/estudios/cis-3586.html",
    "CIS 3574": "/estudios/cis-3574.html",
    "TIC 2026 + CIS 3586": "/estudios/tic-ia-2026.html",
    "EPA 3T 2026": "/estudios/epa-3t-2026.html",
    "Eurobarómetro SP573": "/estudios/eurobarometer-573.html",
}

DATASETS = [
    "/data/v1/vivienda-2026-agregados.csv",
    "/data/v1/cis-3574-agregados.csv",
    "/data/v1/ine-tic-2026-agregados.csv",
    "/data/v1/ine-epa-3t-2026-agregados.csv",
    "/data/v1/eurobarometer-573-2026.csv",
    "/data/v1/sp573-validacion-externa.csv",
    "/data/v1/cis-3563-agregados.csv",
    "/data/v1/eurostat-ict-security-2024.csv",
    "/data/v1/ciberseguridad-2026.csv",
]


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def audit() -> list[str]:
    errors: list[str] = []
    studies = text(WEB / "estudios.html")
    index = text(WEB / "index.html")
    data = text(WEB / "datos.html")
    fichas = text(WEB / "fichas.html")
    repro = text(WEB / "reproducibilidad.html")
    readme = text(ROOT / "README.md")

    for name, href in STUDIES.items():
        if href not in studies:
            errors.append(f"estudios.html no enlaza {name} ({href})")
        if href not in index:
            errors.append(f"index.html no enlaza {name} ({href})")
        if href not in fichas:
            errors.append(f"fichas.html no incluye {name} ({href})")
        if href not in repro:
            errors.append(f"reproducibilidad.html no incluye {name} ({href})")
        page = WEB / href.lstrip("/")
        if not page.exists():
            errors.append(f"no existe la página {href}")

    for rel in ("scripts/build_ciberseguridad.py", "data/processed/ciberseguridad-2026.json", "templates/ciberseguridad-2026.html"):
        if not (ROOT / rel).exists():
            errors.append(f"falta {rel}")
    for href in DATASETS:
        if href not in data:
            errors.append(f"datos.html no enlaza {href}")
        if not (WEB / href.lstrip("/")).exists():
            errors.append(f"no existe el recurso {href}")

    if "CIS 3586 · contexto" not in data or "sin dataset" not in data:
        errors.append("datos.html no declara el CIS 3586 como contexto sin dataset")
    if "nueve documentos (7 análisis + 2 contextos) · ocho datasets" not in data:
        errors.append("datos.html no declara el recuento nueve documentos (7 análisis + 2 contextos) / ocho datasets")
    if "Siete análisis publicados y dos documentos de contexto." not in index:
        errors.append("index.html no declara el recuento siete análisis / dos contextos")
    if "Eurobarómetro SP573" not in readme or "sp573-validacion-externa" not in readme:
        errors.append("README no recoge SP573 y su validación")
    if "trazabilidad-sp573.csv" not in repro:
        errors.append("reproducibilidad.html no enlaza el registro de trazabilidad SP573")
    recent = WEB / "recientes.html"
    recent_json = WEB / "data" / "v1" / "recientes.json"
    if not recent.exists() or "Últimos 10 Eurobarómetros" not in recent.read_text(encoding="utf-8"):
        errors.append("recientes.html no existe o no incluye la lista")
    if "recientes.html" not in data:
        errors.append("datos.html no enlaza recientes.html")
    try:
        recent_data = json.loads(recent_json.read_text(encoding="utf-8"))
        if len(recent_data.get("eurobarometros", [])) != 10 or len(recent_data.get("cis", [])) != 10:
            errors.append("recientes.json no contiene 10 Eurobarómetros y 10 CIS")
    except Exception as exc:
        errors.append(f"no se puede leer recientes.json: {exc}")
    if "Mapa de trazabilidad" not in repro:
        errors.append("reproducibilidad.html no incluye el mapa de trazabilidad")
    epa = text(WEB / "estudios" / "epa-3t-2026.html")
    if "no incorpora el efecto de diseño" not in epa:
        errors.append("EPA no declara que la aproximación no incorpora el efecto de diseño")
    if "cuatro expedientes" in studies or "cuatro estudios" in data or "cinco expedientes" in studies:
        errors.append("quedan recuentos antiguos en catálogo o datos")

    index_path = WEB / "data" / "v1" / "estudios.json"
    try:
        payload = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"no se puede leer {index_path}: {exc}")
        payload = {}
    if len(payload.get("studies", [])) != 9:
        errors.append(f"estudios.json declara {len(payload.get('studies', []))} estudios, no 9")
    from collections import Counter
    kinds = Counter(s.get("kind") for s in payload.get("studies", []))
    if kinds != {"analysis": 7, "context": 2}:
        errors.append(f"estudios.json declara tipos {dict(kinds)}, no 7 análisis + 2 contextos")
    if len(payload.get("datasets", {})) != 8:
        errors.append(f"estudios.json declara {len(payload.get('datasets', {}))} datasets, no 8")
    for rel in ("index.html", "estudios.html", "estudios/ciberseguridad-2026.html"):
        if "73 indicadores" in text(WEB / rel):
            errors.append(f"{rel} conserva el recuento antiguo 73 indicadores")
    for page in (WEB / "estudios").glob("*.html"):
        if "Control de coherencia OEIP." not in page.read_text(encoding="utf-8"):
            errors.append(f"{page.name} no incluye la nota de control de coherencia")

    validation = ROOT / "data" / "processed" / "sp573-validacion-externa.csv"
    try:
        with validation.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        if len(rows) != 30 or {r["estado"] for r in rows} != {"coincide"}:
            errors.append("sp573-validacion-externa.csv no tiene 30 filas 'coincide'")
    except Exception as exc:
        errors.append(f"no se puede leer {validation}: {exc}")

    return errors


def main() -> int:
    errors = audit()
    if errors:
        print("Coherencia: FALLA")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Coherencia: OK · {len(STUDIES)} expedientes · {len(DATASETS)} recursos de datos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
