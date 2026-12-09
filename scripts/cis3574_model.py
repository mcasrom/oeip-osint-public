#!/usr/bin/env python3
"""Modelo logístico exploratorio del acceso sanitario en CIS 3574.

OUTCOME: P5A = no pudo consultar entre quienes necesitaron hacerlo.
PESO: ponderación del CIS. Intervalos: bootstrap agrupado por provincia.
No es un modelo causal ni reproduce el diseño complejo completo.
"""
import csv, json, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "cis" / "3574" / "microdatos" / "csv" / "3574_etiq.csv"
OUT = ROOT / "data" / "processed" / "cis-3574-model.json"
warnings.filterwarnings("ignore")

def get(r, key):
    for k, v in r.items():
        if k.split(":", 1)[0].strip() == key:
            return v.strip()

def age(v):
    try: a = int(float(v))
    except Exception: return None
    if 18 <= a <= 34: return "18–34"
    if 35 <= a <= 49: return "35–49"
    if 50 <= a <= 64: return "50–64"
    if a >= 65: return "65+"

def barrier(v):
    if v.startswith("Sí, alguna"): return 1
    if v.startswith("No, cuando"): return 0

def main():
    with RAW.open(encoding="utf-8-sig", newline="") as f:
        src = list(csv.DictReader(f, delimiter=";"))
    rows = []
    for r in src:
        y = barrier(get(r, "P5A"))
        try: w = float(get(r, "PESO").replace(",", "."))
        except Exception: w = None
        rec = {
            "y": y, "peso": w, "prov": get(r, "PROV"), "edad": age(get(r, "EDAD")),
            "sexo": get(r, "SEXO"), "estudios": {"Sin estudios": "Sin estudios / primaria", "Primaria": "Sin estudios / primaria", "Secundaria 1ª etapa": "Secundaria 1.ª", "Secundaria 2ª etapa": "Secundaria 2.ª", "F.P.": "FP", "Superiores": "Superiores"}.get(get(r, "ESTUDIOS")),
            "ingresos": get(r, "INGRESHOG"), "situacion": get(r, "SITLAB"),
            "cronica": get(r, "ENFCRONICA"),
        }
        if y is None or not w or rec["prov"] is None or any(rec[k] is None for k in ("edad", "sexo", "estudios", "ingresos", "situacion", "cronica")):
            continue
        if rec["sexo"] not in ("Hombre", "Mujer") or rec["ingresos"] in ("N.C.", "N.S.") or rec["situacion"] == "N.C." or rec["cronica"] not in ("Sí", "No"):
            continue
        rows.append(rec)
    df = pd.DataFrame(rows)
    refs = {"edad": "18–34", "sexo": "Hombre", "estudios": "Superiores", "ingresos": "De 1.100 a 1.800 €", "situacion": "Trabaja", "cronica": "No"}
    cats = list(refs)
    dummies = pd.get_dummies(df[cats], columns=cats, drop_first=False, dtype=float)
    keep = [f"{c}_{v}" for c in cats for v in sorted(df[c].unique()) if v != refs[c]]
    X = dummies[keep]
    y = df.y.to_numpy(); wt = df.peso.to_numpy()
    model = LogisticRegression(C=np.inf, solver="lbfgs", max_iter=10000).fit(X, y, sample_weight=wt)
    coef = np.r_[model.intercept_[0], model.coef_[0]]
    names = ["intercepto"] + keep
    rng = np.random.default_rng(20261209)
    provinces = df.prov.unique()
    boots = []
    for _ in range(400):
        pick = rng.choice(provinces, size=len(provinces), replace=True)
        idx = np.concatenate([df.index[df.prov == p].to_numpy() for p in pick])
        try:
            m = LogisticRegression(C=np.inf, solver="lbfgs", max_iter=5000).fit(X.loc[idx], y[idx], sample_weight=wt[idx])
        except Exception:
            continue
        boots.append(np.r_[m.intercept_[0], m.coef_[0]])
    B = np.array(boots)
    out = {
        "n": int(len(df)), "events": int(y.sum()), "bootstrap": int(len(B)),
        "reference": refs,
        "terms": [
            {"term": n, "or": float(np.exp(c)), "lo": float(np.exp(np.percentile(B[:, i], 2.5))), "hi": float(np.exp(np.percentile(B[:, i], 97.5)))}
            for i, (n, c) in enumerate(zip(names, coef))
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
