import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestRecientes(unittest.TestCase):
    def test_lista_rotatoria_completa(self):
        data = json.loads((ROOT / "data" / "processed" / "recientes.json").read_text(encoding="utf-8"))
        for key in ("eurobarometros", "cis"):
            self.assertEqual(len(data[key]), 10, key)
            for row in data[key]:
                self.assertTrue(row["titulo"] and row["fecha"] and row["url"] and row["tema"], row)
                self.assertIn("https://", row["url"])
