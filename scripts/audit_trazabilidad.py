#!/usr/bin/env python3
"""Valida el registro de trazabilidad por indicador del SP573."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data" / "processed" / "trazabilidad-sp573.csv"
MATRIX = ROOT / "data" / "processed" / "sp573-matriz.csv"
FIELDS = [
    "id", "estudio", "seccion", "indicador", "fuente", "variable", "universo",
    "base", "ponderacion", "transformacion", "resultado_es", "resultado_ue",
    "unidad", "estado", "validacion",
]


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    errors: list[str] = []
    registry = read(REGISTRY)
    matrix = {row["id"]: row for row in read(MATRIX)}
    if len(registry) != 30:
        errors.append(f"registro con {len(registry)} filas, no 30")
    ids = [row["id"] for row in registry]
    if len(set(ids)) != len(ids):
        errors.append("IDs duplicados")
    if set(ids) != set(matrix):
        errors.append("los IDs no coinciden con la matriz")
    for row in registry:
        missing = [field for field in FIELDS if not row.get(field, "").strip()]
        if missing:
            errors.append(f"{row.get('id', '?')}: faltan {', '.join(missing)}")
        base = matrix.get(row["id"])
        if base:
            if row["resultado_es"] != base["espana_2026"] or row["resultado_ue"] != base["ue27_2026"]:
                errors.append(f"{row['id']}: resultado no coincide con la matriz")
            if row["variable"] != base["pregunta"]:
                errors.append(f"{row['id']}: variable no coincide con la matriz")
        if row.get("estado") not in {"documentado", "contrastado", "replicado", "no replicable"}:
            errors.append(f"{row['id']}: estado no válido")
    if errors:
        print("Trazabilidad: FALLA")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Trazabilidad: OK · {len(registry)} indicadores SP573")
    return 0


if __name__ == "__main__":
    sys.exit(main())
