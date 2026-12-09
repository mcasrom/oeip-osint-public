#!/usr/bin/env python3
"""Calcula errores CIS vs resultado oficial.

Solo acepta filas `verified`. Si faltan datos, no escribe evaluación.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
EVAL = ROOT / "data" / "evaluations" / "cis_evaluacion.json"


def signed_error(estimate: float, official: float) -> float:
    return round(estimate - official, 4)


def mae(rows: Iterable[dict]) -> float | None:
    vals = [abs(r["error"]) for r in rows]
    return round(sum(vals) / len(vals), 4) if vals else None


def bias(rows: Iterable[dict]) -> float | None:
    vals = [r["error"] for r in rows]
    return round(sum(vals) / len(vals), 4) if vals else None


def weighted_mae(rows: Iterable[dict]) -> float | None:
    rows = list(rows)
    total = sum(r["official"] for r in rows)
    if not total:
        return None
    return round(sum(abs(r["error"]) * r["official"] for r in rows) / total, 4)


def load_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [r for r in data.get("rows", []) if r.get("state") == "verified"]


def calculate(cis: list[dict], official: list[dict], kind: str = "estimate") -> dict:
    off = {(r["election"], r["party"]): r for r in official}
    out = []
    for row in cis:
        if row.get("type") != kind:
            continue
        key = (row.get("election"), row.get("party"))
        ref = off.get(key)
        if not ref:
            continue
        err = signed_error(float(row["value"]), float(ref["pct"]))
        out.append({
            "election": key[0],
            "party": key[1],
            "estimate": float(row["value"]),
            "official": float(ref["pct"]),
            "error": err,
        })
    return {
        "kind": kind,
        "n": len(out),
        "rows": out,
        "mae": mae(out),
        "bias": bias(out),
        "weighted_mae": weighted_mae(out),
        "nota": "Errores sobre datos verified; no es una nota global.",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    cis = load_rows(PROCESSED / "cis_preelectorales.json")
    official = load_rows(PROCESSED / "resultados_oficiales.json")
    if not cis or not official:
        print("insuficiente: faltan datos procesados verified")
        return 0

    result = calculate(cis, official, kind="estimate")
    if not result["rows"]:
        print("insuficiente: no hay parejas estimate/oficial verified")
        return 0
    if args.write:
        EVAL.parent.mkdir(parents=True, exist_ok=True)
        EVAL.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"evaluación escrita: {EVAL} · n={result['n']} · MAE={result['mae']}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
