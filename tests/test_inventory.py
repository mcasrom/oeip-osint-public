from __future__ import annotations

import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str) -> list[dict[str, str]]:
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class InventoryTest(unittest.TestCase):
    def test_six_elections(self) -> None:
        rows = load("elecciones.csv")
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[-1]["fecha"], "2026-11-29")
        self.assertEqual(rows[-1]["estado"], "provisional")

    def test_3586_is_context_only(self) -> None:
        rows = load("estudios_cis.csv")
        row = next(r for r in rows if r["estudio"] == "3586")
        self.assertEqual(row["tipo"], "contexto")
        self.assertEqual(row["uso"], "contexto")
        self.assertEqual(row["estado_evaluacion"], "not_applicable")
        self.assertEqual(row["usado_en_auditoria"], "false")

    def test_no_global_score(self) -> None:
        text = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        self.assertIn("no es una nota global", text)

    def test_verified_rows_have_source(self) -> None:
        for row in load("estudios_cis.csv"):
            if row["estado_documental"] == "verified":
                self.assertTrue(row["estudio"])
                self.assertTrue(row["titulo"])
                self.assertTrue(row["fuente"])
