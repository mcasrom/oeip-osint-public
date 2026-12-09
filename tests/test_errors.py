from __future__ import annotations

import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.calculate_errors import bias, calculate, mae, signed_error, weighted_mae


class ErrorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = [
            {"election": "E1", "party": "A", "estimate": 30.0, "official": 28.0, "error": 2.0},
            {"election": "E1", "party": "B", "estimate": 20.0, "official": 24.0, "error": -4.0},
        ]

    def test_signed_error(self) -> None:
        self.assertEqual(signed_error(30.0, 28.0), 2.0)
        self.assertEqual(signed_error(20.0, 24.0), -4.0)

    def test_mae_bias_weighted(self) -> None:
        self.assertEqual(mae(self.rows), 3.0)
        self.assertEqual(bias(self.rows), -1.0)
        self.assertAlmostEqual(weighted_mae(self.rows), 2.9231, places=3)

    def test_only_estimate_and_verified(self) -> None:
        cis = [
            {"election": "E1", "party": "A", "value": 30.0, "type": "estimate", "state": "verified"},
            {"election": "E1", "party": "B", "value": 20.0, "type": "intention", "state": "verified"},
            {"election": "E1", "party": "C", "value": 99.0, "type": "estimate", "state": "provisional"},
        ]
        off = [
            {"election": "E1", "party": "A", "pct": 28.0, "state": "verified"},
            {"election": "E1", "party": "B", "pct": 24.0, "state": "verified"},
        ]
        result = calculate(cis, off)
        self.assertEqual(result["n"], 1)
        self.assertEqual(result["rows"][0]["party"], "A")
