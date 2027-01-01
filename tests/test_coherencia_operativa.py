from __future__ import annotations

import hashlib
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


class CoherenciaOperativaTest(unittest.TestCase):
    def test_manifest_hashes_match(self) -> None:
        for rel in ("data/v1/manifest.json", "data/releases/0.5.0/manifest.json"):
            manifest = WEB / rel
            data = json.loads(manifest.read_text(encoding="utf-8"))
            for name, meta in data.get("files", {}).items():
                target = manifest.parent / name
                self.assertTrue(target.exists(), f"{rel}: falta {name}")
                raw = target.read_bytes()
                self.assertEqual(len(raw), meta["bytes"], f"{rel}: bytes {name}")
                self.assertEqual(hashlib.sha256(raw).hexdigest(), meta["sha256"], f"{rel}: sha256 {name}")

    def test_rss_covers_studies_and_notes(self) -> None:
        root = ET.fromstring((WEB / "rss.xml").read_text(encoding="utf-8"))
        links = [item.findtext("link") or "" for item in root.findall("./channel/item")]
        studies = json.loads((WEB / "data/v1/estudios.json").read_text(encoding="utf-8"))
        for study in studies["studies"]:
            self.assertIn("https://oeip.pruebapublica.com" + study["page"], links)
        for page in ("estudios/inmigracion-coste-vida-2026.html", "estudios/matriz-evidencia-2027.html"):
            self.assertIn("https://oeip.pruebapublica.com/" + page, links)

    def test_service_worker_version_matches_version(self) -> None:
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        sw = (WEB / "sw.js").read_text(encoding="utf-8")
        self.assertIn(f"oeip-v{version}", sw)
        self.assertNotIn("oeip-v0.4.0", sw)

    def test_hicp_uses_ecoicop2_latest_values(self) -> None:
        note = (WEB / "estudios/inmigracion-coste-vida-2026.html").read_text(encoding="utf-8")
        matrix = (WEB / "estudios/matriz-evidencia-2027.html").read_text(encoding="utf-8")
        for page in (note, matrix):
            self.assertIn("4,1 %", page)
            self.assertIn("3,7 %", page)
            self.assertIn("prc_hicp_minr", page)
            self.assertNotIn("2,3 % en España", page)
            self.assertNotIn("3,0 % en la UE-27", page)

    def test_indicators_are_74_without_old_73(self) -> None:
        data = json.loads((WEB / "data/v1/ciberseguridad-2026.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["indicadores"]), 74)
        for rel in ("index.html", "estudios.html", "datos.html", "estudios/ciberseguridad-2026.html", "data/v1/estudios.json"):
            self.assertNotIn("73 indicadores", (WEB / rel).read_text(encoding="utf-8"), rel)

    def test_ghost_button_visible_on_light_panel(self) -> None:
        css = (WEB / "assets/css/oeip.css").read_text(encoding="utf-8")
        self.assertIn(".study-actions .btn.ghost{color:var(--petrol)", css)

    def test_vivienda_errata_fixed(self) -> None:
        text = (WEB / "estudios/vivienda-2026.html").read_text(encoding="utf-8")
        self.assertIn("lo que cuesta", text)
        self.assertNotIn("lo que se cuesta", text)

    def test_recientes_includes_cis_3594(self) -> None:
        data = json.loads((WEB / "data/v1/recientes.json").read_text(encoding="utf-8"))
        self.assertIn("3594", [x.get("id") for x in data.get("cis", [])])
        self.assertIn("3594", (WEB / "recientes.html").read_text(encoding="utf-8"))

    def test_confianza_mobile_override_present(self) -> None:
        text = (WEB / "estudios/confianza-seguridad.html").read_text(encoding="utf-8")
        self.assertIn(".cs .kpis{grid-template-columns:1fr!important}", text)

    def test_eurostat_link_text_matches_dataset_code(self) -> None:
        import re
        failures = []
        for page in (WEB / "estudios").glob("*.html"):
            text = page.read_text(encoding="utf-8")
            for href, label in re.findall(r'<a[^>]+href="([^"]*eurostat[^"]*databrowser/view/[^"]*)"[^>]*>(.*?)</a>', text, re.S):
                code = re.search(r'/view/([^/"?]+)', href)
                if not code:
                    continue
                clean = re.sub(r"<[^>]+>", "", label)
                if code.group(1) not in clean:
                    failures.append(f"{page.name}: {clean!r} -> {href}")
        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main()
