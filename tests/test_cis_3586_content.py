from __future__ import annotations

import csv
import unittest
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "data" / "raw" / "cis" / "3586" / "3586-cruces.xlsx"
FINDINGS = ROOT / "data" / "processed" / "cis-3586-hallazgos.csv"


def block(workbook, sheet: str, question: str):
    ws = workbook[sheet]
    rows = list(ws.iter_rows(values_only=True))
    start = next((i for i, row in enumerate(rows) if str(row[0]).strip() == question), None)
    if start is None:
        return None
    header = None
    for i in range(start + 1, min(start + 12, len(rows))):
        if "TOTAL" in [str(v).strip() for v in rows[i] if v is not None]:
            header = i
            break
    if header is None:
        for i in range(start + 1, min(start + 8, len(rows))):
            if isinstance(rows[i][1], (int, float)):
                header = start
                break
    if header is None:
        return None
    headers = [str(v).strip() for v in rows[header] if v is not None and str(v).strip()]
    data = []
    n = []
    for row in rows[header + 1:]:
        label = str(row[0]).strip() if row[0] is not None else ""
        if not label:
            continue
        if label.startswith("Pregunta") or label.startswith("SOLO A QUIENES"):
            break
        values = row[1:len(headers) + 1]
        if label == "(N)":
            n = values
        elif isinstance(row[1], (int, float)):
            data.append((label, values))
    return headers, data, n


class CIS3586ContentTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not XLSX.exists():
            raise unittest.SkipTest("original CIS 3586 no redistribuido en el repo público")
        cls.wb = load_workbook(XLSX, read_only=True, data_only=True)
        with FINDINGS.open(encoding="utf-8", newline="") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_sample(self) -> None:
        headers, data, n = block(self.wb, "Resultados", "Pregunta 0A2")
        self.assertTrue(headers)
        self.assertEqual(round(float(n[0])), 8044)

    def test_source_values_match_findings(self) -> None:
        checked = 0
        for row in self.rows:
            sheet = row["source_sheet"]
            question = row["source_question"]
            source_row = row["source_row"]
            group = row["source_group"]
            if not sheet or not question or not source_row:
                continue
            result = block(self.wb, sheet, question)
            self.assertIsNotNone(result, f"{sheet} / {question}")
            headers, data, n = result
            values = next((vals for label, vals in data if label == source_row), None)
            self.assertIsNotNone(values, f"{sheet} / {question} / {source_row}")
            if group == "TOTAL" and sheet == "Resultados":
                idx = 0
            else:
                self.assertIn(group, headers, f"{sheet}: falta {group}")
                idx = headers.index(group)
            self.assertAlmostEqual(float(values[idx]), float(row["valor"]), places=1, msg=f"{row['id']} {sheet}")
            checked += 1
        self.assertGreaterEqual(checked, 10)
