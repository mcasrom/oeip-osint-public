from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
PAGES = [
    "index.html",
    "estudios.html",
    "estudios/cis-3586.html",
    "estudios/cis-3587.html",
    "estudios/cis-3574.html",
    "estudios/tic-ia-2026.html",
    "estudios/epa-3t-2026.html",
    "estudios/vivienda-2026.html",
    "estudios/eurobarometer-573.html",
    "estudios/confianza-seguridad.html",
    "investigaciones.html",
    "fichas.html",
    "reproducibilidad.html",
    "casos/29n.html",
    "evaluaciones.html",
    "evaluaciones/metodologica-cis-3574.html",
    "evaluaciones/electoral-cis-3411-2023.html",
    "metodologia.html",
    "datos.html",
    "tarjetas.html",
    "cambios.html",
    "sobre.html",
    "glosario.html",
    "privacidad.html",
    "suscribirse.html",
]


class WebShellTest(unittest.TestCase):
    def test_pages_exist(self) -> None:
        for page in PAGES:
            self.assertTrue((WEB / page).is_file(), page)

    def test_all_pages_are_public_and_inline(self) -> None:
        for page in PAGES:
            text = (WEB / page).read_text(encoding="utf-8")
            self.assertIn("index,follow,max-image-preview:large", text, page)
            self.assertNotIn("Fase 0", text, page)
            self.assertNotIn("Privado", text, page)
            self.assertIn("<style>", text, page)
            self.assertNotIn('rel="stylesheet"', text, page)
            scripts = re.findall(r"<script\b[^>]*>", text, re.I)
            self.assertTrue(scripts, page)
            for tag in scripts:
                self.assertTrue("application/ld+json" in tag or 'src="/pwa.js"' in tag or 'src="/assets/study-sort.js"' in tag, page)
            self.assertNotIn('<script src="http', text.lower(), page)

    def test_home_keeps_blocked_state(self) -> None:
        text = (WEB / "index.html").read_text(encoding="utf-8")
        self.assertIn("7</b> análisis publicados", text)
        self.assertIn("No hay evaluación electoral del 29N", text)
        self.assertIn("1</b> evaluación 2023", text)
        self.assertIn("1</b> metodológica", text)
        self.assertIn("0</b> del 29N", text)

    def test_dossier_is_context_not_evaluation(self) -> None:
        text = (WEB / "estudios/cis-3586.html").read_text(encoding="utf-8")
        self.assertIn("CIS 3586", text)
        self.assertIn("Contexto", text)
        self.assertIn("not_applicable", text)
        self.assertIn("3d851b859bfa55b42ef652ca893cd7ed744beb3c615abbae285a0661dcdc59a9", text)
        self.assertIn("fd43fdeebc8867fa392ed29288c91c862cfbee0bfff594c4d8feb3d0a8a28fc8", text)

    def test_cis_3574_is_published_analysis_without_raw_data(self) -> None:
        text = (WEB / "estudios/cis-3574.html").read_text(encoding="utf-8")
        self.assertIn("CIS 3574", text)
        self.assertIn("MD3574", text)
        self.assertIn("PESOCCAA", text)
        self.assertIn("<svg", text)
        self.assertIn("No se publican rankings", text)
        self.assertIn("ficha-tecnica.pdf", text)
        self.assertIn("/data/v1/cis-3574-agregados.csv", text)
        self.assertIn("P5C se pregunta", text)
        self.assertIn("base oficial 2.020", text)

    def test_tic_and_cis_are_aggregate_comparison(self) -> None:
        text = (WEB / "estudios/tic-ia-2026.html").read_text(encoding="utf-8")
        for needle in ("54,8", "16,9", "70,9", "58,2", "84,2", "No son la misma", "SHA-256", "Dos encuestas distintas", "Preguntas literales del CIS", "P19", "Lo que no se cruza", "52,4", "55,1", "2024", "2025"):
            self.assertIn(needle, text)
        self.assertIn("No hay enlace individual", text)
        self.assertIn("52,4 %", text)

    def test_cis_3574_has_social_profiles(self) -> None:
        text = (WEB / "estudios/cis-3574.html").read_text(encoding="utf-8")
        for needle in ("Perfiles sociales", "35–49", "36,1", "19,3", "37,2", "gradiente socioeconómico", "P5A", "2.153"):
            self.assertIn(needle, text)

    def test_cis_3574_has_exploratory_model(self) -> None:
        text = (WEB / "estudios/cis-3574.html").read_text(encoding="utf-8")
        for needle in ("Modelo exploratorio", "OR ajustada", "1,20", "0,80–1,72", "1,30", "0,47–1,05", "No es causal", "cis3574_model.py"):
            self.assertIn(needle, text)

    def test_epa_is_survey_not_administrative_record(self) -> None:
        text = (WEB / "estudios/epa-3t-2026.html").read_text(encoding="utf-8")
        for needle in ("22.852.600", "2.591.200", "10,18", "786.100", "No es un registro administrativo", "SHA-256", "desestacionalizados", "empleo privado", "89.900", "Precisión", "±0,36 pp", "1,77 %", "0,24 %"):
            self.assertIn(needle, text)
        self.assertIn("EPA 3T 2026", text)

    def test_epa_csv_includes_page_dimensions(self) -> None:
        import csv
        path = WEB / "data/v1/ine-epa-3t-2026-agregados.csv"
        with path.open(encoding="utf-8", newline="") as handle:
            rows = {(r["indicador"], r["categoria"]): float(r["valor"]) for r in csv.DictReader(handle)}
        expected = {
            ("Activos", "Variación anual"): 443.5,
            ("Tasa de paro", "Variación trimestral"): 0.31,
            ("Asalariados indefinidos", "Variación anual"): 519.2,
            ("Asalariados temporales", "Variación trimestral"): 68.0,
            ("Ocupados a tiempo completo", "Variación trimestral"): 244.4,
            ("Empleo privado", "Variación trimestral"): -16.3,
            ("Empleo público", "Variación trimestral"): 89.9,
            ("Hogares todos activos en paro", "Variación trimestral"): 21.8,
            ("Hogares todos activos en paro", "Variación anual"): -4.8,
            ("Hogares todos activos ocupados", "Variación trimestral"): -47.6,
            ("Hogares todos activos ocupados", "Variación anual"): 188.5,
        }
        for key, value in expected.items():
            self.assertIn(key, rows)
            self.assertEqual(rows[key], value)

    def test_privacy_page_is_present(self) -> None:
        text = (WEB / "privacidad.html").read_text(encoding="utf-8")
        for needle in ("Privacidad y aviso legal", "Sin cookies de seguimiento", "Aviso de nuevos estudios", "AEPD", "Cloudflare", "AGPL-3.0", "CC BY 4.0", "info@pruebapublica.com"):
            self.assertIn(needle, text)

    def test_subscription_page_is_low_frequency_and_double_opt_in(self) -> None:
        text = (WEB / "suscribirse.html").read_text(encoding="utf-8")
        for needle in ("Aviso de nuevos estudios", "/api/subscribe", "doble confirmación", "newsletter de noticias", "baja en un clic", "Privacidad y aviso legal"):
            self.assertIn(needle.lower(), text.lower())
        scripts = re.findall(r"<script\b[^>]*>", text, re.I)
        self.assertTrue(scripts)
        for tag in scripts:
            self.assertTrue("application/ld+json" in tag or 'src="/pwa.js"' in tag)

    def test_pwa_manifest_and_service_worker(self) -> None:
        import json
        manifest = json.loads((WEB / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["start_url"], "/")
        self.assertTrue({"192x192", "512x512"} <= {icon["sizes"] for icon in manifest["icons"]})
        self.assertTrue((WEB / "sw.js").is_file())
        self.assertTrue((WEB / "pwa.js").is_file())
        for page in PAGES:
            text = (WEB / page).read_text(encoding="utf-8")
            self.assertIn('rel="manifest" href="/manifest.webmanifest"', text, page)

    def test_pages_share_current_version(self) -> None:
        for page in PAGES:
            text = (WEB / page).read_text(encoding="utf-8")
            self.assertIn("v0.5.0", text, page)

    def test_header_has_build_timestamp(self) -> None:
        for page in PAGES:
            text = (WEB / page).read_text(encoding="utf-8")
            self.assertIn('class="headerstamp"', text, page)
            self.assertRegex(text, r'datetime="\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z"', page)
            self.assertIn("Actualizado", text, page)
            self.assertIn("UTC", text, page)

    def test_footer_short_author_profile(self) -> None:
        for page in PAGES:
            text = (WEB / page).read_text(encoding="utf-8")
            self.assertIn('class="footer-author"', text, page)
            self.assertIn("M. Castillo", text, page)
            self.assertIn("primero la fuente, después la lectura", text, page)
            self.assertIn("utm_source=oeip&amp;utm_medium=footer", text, page)

    def test_proyectos_cta_on_reading_pages(self) -> None:
        for page in ("index.html", "estudios.html", "estudios/vivienda-2026.html", "estudios/tic-ia-2026.html", "recientes.html"):
            text = (WEB / page).read_text(encoding="utf-8")
            self.assertIn('data-cta="soluciones"', text, page)
            self.assertIn("utm_source=oeip&utm_medium=cta&utm_campaign=soluciones-2026q4", text, page)
            self.assertIn("Ver Soluciones", text, page)
        privacy = (WEB / "privacidad.html").read_text(encoding="utf-8")
        self.assertNotIn('data-cta="soluciones"', privacy)

    def test_about_authorship_and_source_wording(self) -> None:
        text = (WEB / "sobre.html").read_text(encoding="utf-8")
        for needle in (
            "Quién está detrás",
            "M. Castillo (Miguel Castillo)",
            "https://analisis.pruebapublica.com",
            "https://politicus.pruebapublica.com",
            "https://zonagris.pruebapublica.com",
            "no se sustituye por una noticia de terceros",
        ):
            self.assertIn(needle, text)
        self.assertNotIn("La dirección editorial y el análisis son de Miguel Castillo", text)
        self.assertNotIn("no se sustituye por una nota de prensa", text)

    def test_29n_case_is_provisional_and_sourced(self) -> None:
        text = (WEB / "casos/29n.html").read_text(encoding="utf-8")
        for needle in ("Caso provisional", "CIS 3584", "45.074", "33,3", "25,5", "18,4", "CIS 3587", "8.034", "28,4", "59,5", "sin evaluación", "not_applicable", "Ficha documental · CIS 3584", "dc2dafb0", "a13284ce"):
            self.assertIn(needle, text)
        self.assertIn("no una estimación de escaños", text)
        self.assertIn("c29-chart-title", text)

    def test_reproducibility_page_is_explicit(self) -> None:
        text = (WEB / "reproducibilidad.html").read_text(encoding="utf-8")
        for needle in ("Cómo se obtuvo", "Archivo y fuente", "Variable o pregunta", "Ponderación", "N.S./N.C. y perdidos", "Procedimiento", "Redondeo", "scripts/build_vivienda.py", "scripts/build_cis_3574.py"):
            self.assertIn(needle, text)
        self.assertIn("no sustituye una auditoría externa", text)

    def test_technical_sheets_are_homogeneous(self) -> None:
        text = (WEB / "fichas.html").read_text(encoding="utf-8")
        for needle in ("Ficha técnica comparada", "Universo", "Muestra", "Campo", "Modo", "Error", "Ponderación", "No respuesta", "No consta"):
            self.assertIn(needle, text)
        for page in ("vivienda-2026", "cis-3586", "cis-3574", "tic-ia-2026", "epa-3t-2026", "eurobarometer-573"):
            self.assertIn(f"/estudios/{page}.html", text)

    def test_next_studies_are_bounded_and_sourced(self) -> None:
        text = (WEB / "investigaciones.html").read_text(encoding="utf-8")
        for needle in (
            "CIS 3587",
            "8.034",
            "33,3",
            "59,5",
            "23,9",
            "10,18",
            "Análisis publicado",
            "/estudios/cis-3587.html",
            "No es una votación ni una encuesta",
            "https://www.cis.es/documents/d/guest/es3587mar_A-pdf",
        ):
            self.assertIn(needle, text)
        self.assertIn('id="vivienda"', text)
        self.assertIn('id="empleo"', text)
        self.assertNotIn("fecha estimada:", text.lower())
        self.assertNotIn("Pensiones: preocupación", text)

    def test_home_links_to_next_studies_with_measurement_parameters(self) -> None:
        text = (WEB / "index.html").read_text(encoding="utf-8")
        self.assertIn("/investigaciones.html?t=vivienda#vivienda", text)
        self.assertIn("/investigaciones.html?t=empleo#empleo", text)
        self.assertIn('href="/investigaciones.html">Investigaciones</a>', text)

    def test_data_page_does_not_claim_no_api_while_subscription_exists(self) -> None:
        text = (WEB / "datos.html").read_text(encoding="utf-8")
        self.assertNotIn("no hay API de backend", text)
        self.assertIn("no hay API de datos ni de evaluación", text)
        self.assertIn("/api/", (WEB / "suscribirse.html").read_text(encoding="utf-8"))

    def test_changes_show_current_version_date(self) -> None:
        text = (WEB / "cambios.html").read_text(encoding="utf-8")
        self.assertIn("Versión actual: v0.5.0 · publicada 2026-12-19", text)
        self.assertIn("Base P5C = 2.020", text)

    def test_vivienda_analysis_is_separate_from_rent(self) -> None:
        text = (WEB / "estudios/vivienda-2026.html").read_text(encoding="utf-8")
        for needle in ("11,9", "2,7", "10,4", "12,1", "16,7", "14,5", "9,2", "No es alquiler", "No se inventa", "IPV", "ECV", "ETCL"):
            self.assertIn(needle, text)
        self.assertIn("No es una tasa de esfuerzo", text)
        self.assertIn("Variación anual del IPV", text)
        self.assertIn("Mapa coroplético", text)
        self.assertIn("/assets/figures/vivienda-ccaa-map.svg", text)

    def test_vivienda_csv_has_price_income_and_territory(self) -> None:
        import csv
        path = WEB / "data/v1/vivienda-2026-agregados.csv"
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        keys = {(r["indicador"], r["categoria"]) for r in rows}
        for key in [("Variación anual", "General"), ("Variación trimestral", "Vivienda segunda mano"), ("Renta neta media por hogar", "Nacional"), ("Diferencial IPV menos renta", "Nacional"), ("IPV menos renta", "Murcia")]:
            self.assertIn(key, keys)

    def test_dossier_has_publishable_analysis_and_traceability(self) -> None:
        text = (WEB / "estudios/cis-3586.html").read_text(encoding="utf-8")
        for needle in (
            "Trazabilidad de los titulares",
            "C1 · probabilidad media",
            "8,95/10",
            "78,9 %",
            "8.012",
            "transversal",
            "dice confiar menos",
        ):
            self.assertIn(needle, text)
        for forbidden in ("Tecnología deseada", "Más igualdad de género", "tendencia temporal medida", "encuesta de tendencias sociales"):
            self.assertNotIn(forbidden, text)
        self.assertIn("encuesta transversal", text)

    def test_evaluation_page_is_explicitly_blocked(self) -> None:
        text = (WEB / "evaluaciones.html").read_text(encoding="utf-8")
        self.assertIn("1 evaluación electoral", text)
        self.assertIn("1 evaluación metodológica", text)
        self.assertIn("/evaluaciones/electoral-cis-3411-2023.html", text)
        self.assertIn("/evaluaciones/metodologica-cis-3574.html", text)
        self.assertIn("not_applicable", text)
        self.assertNotIn("<svg", text.lower())

    def test_electoral_evaluation_3411(self) -> None:
        text = (WEB / "evaluaciones/electoral-cis-3411-2023.html").read_text(encoding="utf-8")
        for needle in ("Evaluación electoral", "CIS 3411", "PP", "PSOE", "Sumar", "VOX", "+4,1", "−1,8", "137", "121", "33", "31", "No hay indicio de manipulación", "evaluación de todas las casas"):
            self.assertIn(needle, text)
        self.assertIn("<svg", text)
        self.assertIn("eval-chart-title", text)

    def test_methodological_evaluation_is_not_electoral(self) -> None:
        text = (WEB / "evaluaciones/metodologica-cis-3574.html").read_text(encoding="utf-8")
        for needle in ("Evaluación metodológica", "Diferencias documentadas", "9", "No es una evaluación de acierto electoral", "PDF / nota", "Microdato", "PESO", "2.644"):
            self.assertIn(needle, text)

    def test_no_electoral_json_is_served(self) -> None:
        served = [p for p in WEB.rglob("*") if p.is_file() and p.suffix == ".json"]
        allowed = {WEB / "data" / "v1" / name for name in ("estudios.json", "manifest.json", "diccionario.json", "cis-3574.json", "tic-2026.json", "epa-3t-2026.json", "vivienda-2026.json", "eurobarometer-573.json", "cis-3563.json", "eurostat-ict-security-2024.json", "recientes.json", "ciberseguridad-2026.json")}
        for version in ("0.3.0", "0.4.0", "0.5.0"):
            release = WEB / "data" / "releases" / version
            if release.exists():
                allowed |= {p for p in release.glob("*.json")}
        self.assertEqual(set(served), allowed, served)
        csv = [p for p in WEB.rglob("*.csv") if p.is_file()]
        self.assertTrue(all(p.parent.name in {"data", "v1", "0.3.0", "0.4.0", "0.5.0"} for p in csv), csv)

    def test_data_page_has_dataset_schema(self) -> None:
        text = (WEB / "datos.html").read_text(encoding="utf-8")
        self.assertIn('"@type":"Dataset"', text)
        self.assertIn("vivienda-2026-agregados.csv", text)

    def test_data_v1_index_is_present(self) -> None:
        import json
        payload = json.loads((WEB / "data/v1/estudios.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["updated"], "2026-12-22")
        self.assertEqual(len(payload["studies"]), 9)
        self.assertIn("datasets", payload)
        self.assertEqual(payload["version"], "v0.5.0")
        for name in ("cis-3574", "tic-2026", "epa-3t-2026", "vivienda-2026", "eurobarometer-573", "cis-3563", "eurostat-ict-security-2024", "ciberseguridad-2026"):
            item = json.loads((WEB / "data/v1" / f"{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(item["version"], "v0.5.0")
        self.assertTrue((WEB / "data/releases/0.5.0/estudios.json").is_file())


    def test_cis_3587_stacked_problem_chart(self) -> None:
        text = (WEB / "estudios/cis-3587.html").read_text(encoding="utf-8")
        for needle in ("p3587-title", "Barras horizontales apiladas", "Primer problema", "Segundo problema", "Tercer problema", "La vivienda", "59,5 %", "23,9 %", "23,1 %", "13,2 %", "12,7 %", "9,1 %", "Cada porcentaje es la proporción que menciona el problema en 1.º, 2.º o 3.º lugar", "8.034 entrevistas CATI", "Error ±1,1 %"):
            self.assertIn(needle, text)
        self.assertIn("<svg", text)
        self.assertIn("<rect", text)

    def test_home_counter_is_unambiguous(self) -> None:
        text = (WEB / "index.html").read_text(encoding="utf-8")
        self.assertIn("1</b> evaluación 2023", text)
        self.assertIn("0</b> del 29N", text)
        self.assertIn("CIS 3411", text)
        self.assertIn("1 electoral · 1 metodológica", text)

    def test_cis_3574_reconciles_bases_and_labels(self) -> None:
        text = (WEB / "estudios/cis-3574.html").read_text(encoding="utf-8")
        for needle in ("29,3 %", "484 y 512", "482 y 567", "139,58", "conocimiento declarado", "P5A no mide confianza"):
            self.assertIn(needle, text)
        self.assertNotIn("supera los 140", text)
        self.assertNotIn("mayoría relativa", text)

    def test_vivienda_pressure_labels(self) -> None:
        text = (WEB / "estudios/vivienda-2026.html").read_text(encoding="utf-8")
        self.assertIn("presión territorial", text)
        self.assertIn("El territorio no es plano", text)
        self.assertIn("presión alta ≥ 9 pp", text)
        self.assertNotIn("desigualdad territorial", text)
        self.assertNotIn("El mapa no es plano", text)

    def test_vivienda_compares_same_periods(self) -> None:
        text = (WEB / "estudios/vivienda-2026.html").read_text(encoding="utf-8")
        for needle in ("8,4 %", "5,4 %", "3,0 pp", "9,3 pp", "renta de 2024", "IPV 4T 2025", "12,1 %", "4,7 %"):
            self.assertIn(needle, text)
        for forbidden in ("7,3 pp", "9,1 pp", "12,9 % en España", "4,6 % en la UE", "Renta 2024→2025"):
            self.assertNotIn(forbidden, text)
        import csv
        path = WEB / "data/v1/vivienda-2026-agregados.csv"
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertTrue(any(r["pregunta"] == "IPV 2024" and r["valor"] == "8,40" for r in rows))
        self.assertTrue(any(r["base"] == "2023→2024" and r["valor"] == "5,40" for r in rows))
        self.assertTrue(any(r["valor"] == "3,00" and r["unidad"] == "pp" for r in rows))

    def test_rss_is_visible_and_citation_has_version_doi(self) -> None:
        home = (WEB / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/rss.xml"', home)
        data = (WEB / "datos.html").read_text(encoding="utf-8")
        self.assertIn('id="citar"', data)
        self.assertIn("10.5281/zenodo.25003072", data)
        self.assertIn("sha256sum", data)

    def test_eurobarometer_573_is_context_not_evaluation(self) -> None:
        text = (WEB / "estudios/eurobarometer-573.html").read_text(encoding="utf-8")
        for needle in ("Eurobarómetro SP573", "92 %", "71 %", "53 %", "30 %", "1.017", "26.494", "10.2838/8867731", "no evaluación electoral"):
            self.assertIn(needle, text)
        self.assertIn("europa.eu/eurobarometer/surveys/detail/3693", text)
        self.assertIn("/data/v1/eurobarometer-573-2026.csv", text)

    def test_social_preview_and_canonical(self) -> None:
        for page in PAGES:
            text = (WEB / page).read_text(encoding="utf-8")
            self.assertIn('<link rel="canonical" href="https://oeip.pruebapublica.com', text, page)
            self.assertIn('<meta property="og:image" content="https://oeip.pruebapublica.com/assets/og/', text, page)
            self.assertIn('<meta name="twitter:card" content="summary_large_image">', text, page)
            self.assertIn('application/ld+json', text, page)
            self.assertIn('rel="alternate" type="application/rss+xml"', text, page)
        self.assertTrue((WEB / "rss.xml").is_file())
        self.assertIn("<rss version=\"2.0\"", (WEB / "rss.xml").read_text(encoding="utf-8"))
        for image in ("oeip.png", "vivienda-2026.png", "cis-3574.png", "cis-3586.png", "tic-2026.png", "epa-3t-2026.png"):
            path = WEB / "assets" / "og" / image
            self.assertTrue(path.is_file(), image)
            self.assertGreater(path.stat().st_size, 1000, image)

    def test_internal_links_exist(self) -> None:
        broken = []
        for page in PAGES:
            path = WEB / page
            text = path.read_text(encoding="utf-8")
            for match in re.finditer(r'(?:href|src)="([^"]+)"', text):
                link = match.group(1)
                if link.startswith(("#", "mailto:", "tel:", "http://", "https://", "data:")):
                    continue
                clean = link.split("#", 1)[0].split("?", 1)[0]
                target = (WEB / clean.lstrip("/")).resolve() if clean.startswith("/") else (path.parent / clean).resolve()
                if not target.exists():
                    broken.append(f"{page}: {link}")
        self.assertEqual(broken, [])
