#!/usr/bin/env python3
"""Publica un índice estático y versionado de datos agregados."""
from __future__ import annotations
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DATA = WEB / "data"
OUT = DATA / "v1"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").exists() else "0.4.0"


def read_csv(name: str) -> list[dict[str, str]]:
    with (OUT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_json(name: str, payload: object) -> None:
    path = OUT / name
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def manifest_files(folder: str) -> dict:
    p = ROOT / "data" / "raw" / folder / "manifest.json"
    if not p.exists():
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data.get("files"), dict):
        return data["files"]
    return {k: v for k, v in data.items() if isinstance(v, dict) and "sha256" in v}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    datasets = {
        "cis-3574": {"file": "cis-3574-agregados.csv", "title": "CIS 3574 · Barómetro Sanitario 2026", "source": "CIS / Sanidad"},
        "tic-2026": {"file": "ine-tic-2026-agregados.csv", "title": "TIC en los hogares 2026 + CIS 3586", "source": "INE / CIS"},
        "epa-3t-2026": {"file": "ine-epa-3t-2026-agregados.csv", "title": "EPA · tercer trimestre de 2026", "source": "INE"},
        "vivienda-2026": {"file": "vivienda-2026-agregados.csv", "title": "Vivienda 2026 · precios, renta y territorio", "source": "INE"},
        "eurobarometer-573": {"file": "eurobarometer-573-2026.csv", "title": "Eurobarómetro SP573 · percepción, afectación y experiencia 2026", "source": "Comisión Europea"},
        "cis-3563": {"file": "cis-3563-agregados.csv", "title": "CIS 3563 · Desinformación y humor", "source": "CIS"},
        "eurostat-ict-security-2024": {"file": "eurostat-ict-security-2024.csv", "title": "Eurostat · seguridad TIC en empresas (encuesta 2024)", "source": "Eurostat"},
    }
    index = {}
    for name, meta in datasets.items():
        rows = read_csv(meta["file"])
        payload = {"version": f"v{VERSION}", "id": name, "title": meta["title"], "source": meta["source"], "updated": "2026-12-20", "rows": rows}
        write_json(f"{name}.json", payload)
        index[name] = {"title": meta["title"], "source": meta["source"], "csv": f"/data/v1/{meta['file']}", "json": f"/data/v1/{name}.json", "rows": len(rows)}
    studies = [
        {"id": "confianza-seguridad", "title": "Confianza, seguridad y desinformación", "kind": "analysis", "page": "/estudios/confianza-seguridad.html", "source": "CIS / Eurostat", "hashes": manifest_files("cis/3563"), "dataset": index["cis-3563"]},
        {"id": "cis-3587", "title": "CIS 3587 · Vivienda y empleo", "kind": "analysis", "page": "/estudios/cis-3587.html", "source": "CIS", "hashes": manifest_files("cis/3587")},
        {"id": "cis-3586", "title": "CIS 3586 · Tendencias sociales", "kind": "context", "page": "/estudios/cis-3586.html", "source": "CIS", "hashes": manifest_files("cis/3586")},
        {"id": "cis-3574", "title": "CIS 3574 · Barómetro Sanitario 2026", "kind": "analysis", "page": "/estudios/cis-3574.html", "source": "CIS / Sanidad", "hashes": manifest_files("cis/3574"), "dataset": index["cis-3574"]},
        {"id": "tic-2026-cis-3586", "title": "TIC 2026 + CIS 3586 · IA, uso y expectativas", "kind": "analysis", "page": "/estudios/tic-ia-2026.html", "source": "INE / CIS", "hashes": {**manifest_files("ine/tic-h-2026"), **manifest_files("cis/3586")}, "dataset": index["tic-2026"]},
        {"id": "epa-3t-2026", "title": "EPA 3T 2026 · empleo y paro", "kind": "analysis", "page": "/estudios/epa-3t-2026.html", "source": "INE", "hashes": manifest_files("ine/epa-3t-2026"), "dataset": index["epa-3t-2026"]},
        {"id": "vivienda-2026", "title": "Vivienda 2026 · precios, renta y territorio", "kind": "analysis", "page": "/estudios/vivienda-2026.html", "source": "INE", "hashes": manifest_files("ine/vivienda-2026"), "dataset": index["vivienda-2026"]},
        {"id": "eurobarometer-573", "title": "Eurobarómetro SP573 · percepción, afectación y experiencia 2026", "kind": "context", "page": "/estudios/eurobarometer-573.html", "source": "Comisión Europea", "hashes": manifest_files("eurobarometer/573"), "dataset": index["eurobarometer-573"]},
    ]
    payload = {
        "version": f"v{VERSION}",
        "updated": "2026-12-20",
        "license": {"code": "AGPL-3.0", "analysis": "CC BY 4.0"},
        "note": "Datos agregados. No se publican microdatos ni documentos originales.",
        "studies": studies,
        "datasets": index,
    }
    payload["release"] = f"/data/releases/{VERSION}/estudios.json"
    write_json("estudios.json", payload)
    manifest = {}
    for path in sorted(list(OUT.glob("*.json")) + list(OUT.glob("*.csv"))):
        if path.name in {"manifest.json", "recientes.json"}:
            continue
        raw = path.read_bytes()
        manifest[path.name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    dictionary = {
        "version": f"v{VERSION}", "updated": "2026-12-20",
        "columns": {
            "estudio": "Identificador del estudio y año.",
            "pregunta": "Pregunta o tabla de origen cuando existe.",
            "indicador": "Concepto medido.",
            "categoria": "Categoría, grupo o territorio.",
            "valor": "Valor numérico en la unidad indicada.",
            "unidad": "Unidad: %, puntos, días, miles o pp.",
            "base": "Casos o población de referencia.",
            "ponderacion": "Peso aplicado: PESO, PESOCCAA, diseño EPA o nota técnica.",
            "procedencia": "Fuente y elaboración.",
        },
        "note": "Los CSV publicados son agregados; no contienen respuestas individuales.",
    }
    (OUT / "diccionario.json").write_text(json.dumps(dictionary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    raw = (OUT / "diccionario.json").read_bytes(); manifest["diccionario.json"] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    (OUT / "manifest.json").write_text(json.dumps({"version": f"v{VERSION}", "updated": "2026-12-20", "files": manifest}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    import shutil
    release = DATA / "releases" / VERSION
    release.mkdir(parents=True, exist_ok=True)
    for path in OUT.iterdir():
        if path.is_file():
            shutil.copy2(path, release / path.name)
    print(f"data v1: {len(index)} datasets · {OUT} · release {release}")


if __name__ == "__main__":
    main()
