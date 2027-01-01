from __future__ import annotations
import hashlib, json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
class TestConfianza(unittest.TestCase):
    @unittest.skipUnless((Path(__file__).resolve().parents[1] / "data/raw/cis/3563/manifest.json").exists(), "raw no incluido en repo público")
    def test_cis_3563_manifest_hashes_match(self):
        raw = ROOT / "data/raw/cis/3563"
        m = json.loads((raw / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(m["study"], "3563")
        self.assertEqual(m["sample"], 3493)
        self.assertEqual(len(m["documents"]), 2)
        for d in m["documents"]:
            self.assertEqual(hashlib.sha256((raw / d["file"]).read_bytes()).hexdigest(), d["sha256"])
    def test_block_page_separates_sources_and_periods(self):
        text = (WEB / "estudios/confianza-seguridad.html").read_text(encoding="utf-8")
        for needle in ("CIS 3563", "Desinformación y humor", "3.493", "85,1", "CIS 3586", "isoc_cisce_ra", "isoc_cisce_ic", "2024", "Flash EB 584", "No incluye ciberestafas", "encuesta 2024", "año anterior (2023)", "incidentes 2023", "d20a6cbd", "f60c38e0"):
            self.assertIn(needle, text)
        self.assertNotIn("no devuelve 2023", text)
    def test_new_csvs_are_served(self):
        self.assertTrue((WEB / "data/v1/cis-3563-agregados.csv").is_file())
        self.assertTrue((WEB / "data/v1/eurostat-ict-security-2024.csv").is_file())
if __name__ == "__main__": unittest.main()
