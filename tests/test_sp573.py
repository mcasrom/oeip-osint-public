import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(name: str) -> list[dict[str, str]]:
    with (ROOT / "data" / "processed" / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


class TestSP573(unittest.TestCase):
    def test_matrix_has_30_unique_rows_and_consistent_differences(self):
        rows = read_csv("sp573-matriz.csv")
        self.assertEqual(len(rows), 30)
        self.assertEqual(len({r["id"] for r in rows}), 30)
        for row in rows:
            es = int(row["espana_2026"])
            ue = int(row["ue27_2026"])
            self.assertEqual(int(row["diferencia_es_ue"]), es - ue, row["id"])
            self.assertTrue(row["fuente_pagina"].strip(), row["id"])
            self.assertTrue(0 <= es <= 100 and 0 <= ue <= 100, row["id"])

    def test_country_rankings_have_27_countries_and_competition_ranks(self):
        rows = read_csv("sp573-paises-dimensiones.csv")
        countries = [r for r in rows if r["codigo"] != "EU27"]
        self.assertEqual(len(countries), 27)
        for row in countries:
            for key in ("qc12a4", "qc12a1", "qc12a2", "qc4p", "qc1t_unacc", "qc8j"):
                value = int(row[f"{key}_2026"])
                rank = int(row[f"{key}_rank"])
                above = sum(1 for other in countries if int(other[f"{key}_2026"]) > value)
                self.assertEqual(rank, above + 1, (row["codigo"], key))

    def test_external_validation_has_30_rows(self):
        rows = read_csv("sp573-validacion-externa.csv")
        self.assertEqual(len(rows), 30)
        self.assertEqual({row["estado"] for row in rows}, {"coincide"})

    def test_no_microdata_or_raw_pdfs_are_published(self):
        public = ROOT / "web"
        self.assertFalse(list(public.rglob("*.pdf")))
        self.assertFalse(list(public.rglob("*.sav")))
