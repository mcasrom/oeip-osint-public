#!/usr/bin/env python3
"""Valida el inventario de la fase 0. Sin red."""
from __future__ import annotations

import csv
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
STATES = {"verified", "provisional", "rejected"}
EVAL_STATES = {"pending", "not_applicable", "ready"}
errors: list[str] = []


def rows(name: str) -> list[dict[str, str]]:
    path = DATA / name
    if not path.exists():
        errors.append(f"falta {path}")
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def check_iso(value: str, label: str) -> None:
    if value:
        try:
            date.fromisoformat(value)
        except ValueError:
            errors.append(f"{label}: fecha no ISO {value}")


elecciones = rows("elecciones.csv")
if elecciones:
    if len(elecciones) != 6:
        errors.append(f"elecciones.csv: se esperaban 6, hay {len(elecciones)}")
    if len({r["fecha"] for r in elecciones}) != len(elecciones):
        errors.append("elecciones.csv: fechas duplicadas")
    for r in elecciones:
        check_iso(r["fecha"], "elecciones")
        if r["estado"] not in STATES:
            errors.append(f"elecciones.csv: estado inválido {r['estado']}")
        if r["fecha"] == "2026-11-29" and r["estado"] == "verified":
            errors.append("2026-11-29 no puede estar verified sin escrutinio oficial")

estudios = rows("estudios_cis.csv")
if estudios:
    keys = [(r["eleccion"], r["estudio"]) for r in estudios if r["estudio"]]
    if len(keys) != len(set(keys)):
        errors.append("estudios_cis.csv: estudio duplicado en la misma elección")
    for r in estudios:
        check_iso(r["campo_inicio"], "campo_inicio")
        check_iso(r["campo_fin"], "campo_fin")
        check_iso(r["publicacion"], "publicacion")
        if r["estado_documental"] not in STATES:
            errors.append(f"estudio {r['estudio']}: estado_documental inválido")
        if r["estado_evaluacion"] not in EVAL_STATES:
            errors.append(f"estudio {r['estudio']}: estado_evaluacion inválido")
        if r["estado_documental"] == "verified":
            for key in ("estudio", "titulo", "tipo", "fuente"):
                if not r[key]:
                    errors.append(f"estudio {r['estudio']}: verified sin {key}")
        if r["estudio"] == "3586":
            if r["tipo"] != "contexto" or r["uso"] != "contexto":
                errors.append("3586 debe ser contexto")
            if r["estado_evaluacion"] != "not_applicable":
                errors.append("3586 no puede tener estado_evaluacion listo")
            if r["usado_en_auditoria"].lower() != "false":
                errors.append("3586 no puede entrar en la auditoría electoral")

# Trazabilidad documental: los hashes del manifest deben coincidir con los ficheros.
import hashlib, json
manifest_path = DATA / "raw" / "cis" / "3586" / "manifest.json"
if manifest_path.exists():
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for kind in ("pdf", "xlsx"):
            item = manifest.get(kind, {})
            path = manifest_path.parent / item.get("file", "")
            if not path.is_file():
                errors.append(f"manifest 3586: falta {item.get('file')}")
                continue
            h = hashlib.sha256(path.read_bytes()).hexdigest()
            if h != item.get("sha256"):
                errors.append(f"manifest 3586: hash {kind} no coincide")
    except Exception as exc:
        errors.append(f"manifest 3586 inválido: {exc}")

fuentes = rows("fuentes.csv")
if fuentes:
    if len({r["id"] for r in fuentes}) != len(fuentes):
        errors.append("fuentes.csv: ids duplicados")
    for r in fuentes:
        if r["estado"] not in STATES:
            errors.append(f"fuente {r['id']}: estado inválido")

# Una evaluación solo puede existir si hay datos procesados verificados.
eval_path = DATA / "evaluations" / "cis_evaluacion.json"
if eval_path.exists():
    processed = list((DATA / "processed").glob("*.json"))
    if not processed:
        errors.append("hay evaluación sin datos procesados")

if errors:
    print("VALIDACIÓN FALLIDA", file=sys.stderr)
    for error in errors:
        print(f" - {error}", file=sys.stderr)
    raise SystemExit(1)
print(f"inventario OK · {len(elecciones)} elecciones · {len(estudios)} filas CIS")
