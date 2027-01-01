#!/usr/bin/env python3
"""Construye la shell editorial OEIP v0.2.0.

No copia datos a web/: solo HTML, CSS inline y robots. Los datos electorales
no se sirven. Las páginas se generan con estados vacíos y trazabilidad.
"""
from __future__ import annotations

import base64
import csv
import html
import json
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DATA = ROOT / "data"
CSS = (WEB / "assets" / "css" / "oeip.css").read_text(encoding="utf-8")
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").exists() else "0.2.0"
BUILD_DT = datetime.now(timezone.utc)
UPDATED = BUILD_DT.strftime("%Y-%m-%d · %H:%M UTC")
BUILD_ISO = BUILD_DT.strftime("%Y-%m-%dT%H:%M:%SZ")
BUILD_STAMP = BUILD_DT.strftime("%Y-%m-%d · %H:%M UTC")
BUILD_SHORT = BUILD_DT.strftime("%d/%m · %H:%M UTC")
BUILD_RFC = format_datetime(BUILD_DT)


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def fmt_bytes(n: int) -> str:
    n = int(n)
    if n >= 1024 * 1024:
        return f"{n / (1024 * 1024):.1f} MB"
    return f"{n / 1024:.0f} KB"


def load_inventory() -> list[dict]:
    with (DATA / "estudios_cis.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_manifest() -> dict:
    return json.loads((DATA / "raw" / "cis" / "3586" / "manifest.json").read_text(encoding="utf-8"))


def data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def nav(active: str) -> str:
    items = [
        ("/", "Inicio"),
        ("/estudios.html", "Análisis"),
        ("/recientes.html", "Recientes"),
        ("/investigaciones.html", "Investigaciones"),
        ("/metodologia.html", "Método"),
        ("/datos.html", "Datos"),
        ("/rss.xml", "RSS"),
        ("/sobre.html", "Sobre"),
    ]
    desktop = "".join(
        f'<a class="{"active" if active == href else ""}" href="{href}">{label}</a>' for href, label in items
    )
    mobile = "".join(f'<a href="{href}">{label}</a>' for href, label in items)
    return f'''
<header class="site-header">
  <div class="wrap">
    <nav class="nav" aria-label="Principal">
      <a class="brand" href="/">
        <span class="mark" aria-hidden="true"></span>
        <span><span class="brandname">OEIP</span><span class="brandsub">Observatorio de encuestas, indicadores y estadísticas públicas</span></span>
      </a>
      <details class="mobilemenu">
        <summary>Menú</summary>
        <div class="menupanel">{mobile}</div>
      </details>
      <div class="navlinks" aria-label="Principal">
        {desktop}
      </div>
    </nav>
    <div class="header-meta">
      <span class="mockbadge">Investigación abierta · v{VERSION}</span>
      <time class="headerstamp" datetime="{BUILD_ISO}" title="Hora de generación del sitio"><span class="stampfull">Actualizado {BUILD_STAMP}</span><span class="stampshort">{BUILD_SHORT}</span></time>
    </div>
  </div>
</header>'''


def footer() -> str:
    return f'''
<footer>
  <div class="wrap footer-in">
    <div class="footer-main">
      <div class="footer-brand">OEIP<span>Investigación independiente · Datos verificables · Análisis reproducible</span></div>
      <p class="footer-lead">Proyecto independiente de Prueba Pública.</p>
      <p class="footer-author"><strong>M. Castillo</strong> es desarrollador indie. En <a href="https://www.pruebapublica.com" target="_blank" rel="noopener">pruebapublica.com</a> crea proyectos sobre datos, política y geopolítica con una regla común: primero la fuente, después la lectura.</p>
      <p>Analizo encuestas, estadísticas e indicadores públicos. Publico resultados propios, documentación de fuentes, metodología y limitaciones.</p>
      <p>Sin publicidad. Sin afiliación partidista. Sin conclusiones que excedan los datos.</p>
    </div>
    <div class="footer-side">
      <a class="btn primary footer-support" href="https://ko-fi.com/m_castillo" target="_blank" rel="noopener">Apoyar el proyecto ↗</a>
      <p class="footer-note">Ko-fi es opcional. No condiciona la publicación ni el método.</p>
      <nav class="footer-links" aria-label="Enlaces del proyecto">
        <a href="/metodologia.html">Metodología</a>
        <a href="/datos.html">Datos y descargas</a>
        <a href="/fichas.html">Fichas técnicas</a>
        <a href="/reproducibilidad.html">Cómo se obtuvo</a>
        <a href="/evaluaciones.html">Evaluaciones</a>
        <a href="/cambios.html">Cambios</a>
        <a href="/sobre.html">Sobre OEIP</a>
        <a href="https://soluciones.pruebapublica.com/?utm_source=oeip&amp;utm_medium=footer&amp;utm_campaign=soluciones-2026q4" target="_blank" rel="noopener">Soluciones</a>
        <a href="/investigaciones.html">Próximas investigaciones</a>
        <a href="/suscribirse.html">Aviso de nuevos estudios</a>
        <a href="/privacidad.html">Privacidad y aviso legal</a>
        <a href="/glosario.html">Glosario</a>
        <a href="/rss.xml">RSS</a>
        <a href="/datos.html#citar">Cómo citar</a>
        <a href="/tarjetas.html">Tarjetas para compartir</a>
        <!--email_off--><a href="mailto:info@pruebapublica.com?subject=Contacto%20OEIP">Contacto</a><!--/email_off-->
        <a href="/estudios.html">Análisis publicados</a>
      </nav>
    </div>
  </div>
  <div class="wrap footer-license">Código: <a href="https://github.com/mcasrom/oeip-osint-public" target="_blank" rel="noopener">AGPL-3.0</a> · Análisis y visualizaciones propias: <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a> · Datos de terceros: licencia y atribución de su fuente · DOI: <a href="https://doi.org/10.5281/zenodo.25003070" target="_blank" rel="noopener">10.5281/zenodo.25003070</a> · <span class="mono">v{VERSION} · actualizado {UPDATED}</span></div>
</footer>
<div class="note-mock"><div class="wrap"><span>OEIP · Investigación y análisis público</span><span>Datos verificables · Metodología abierta · v{VERSION}</span></div></div>'''


def proyectos_cta(canonical_url: str) -> str:
    path = urlparse(canonical_url).path.strip("/")
    if not path:
        slug = "inicio"
    elif path.endswith(".html"):
        slug = path[:-5].replace("/", "-")
    else:
        slug = path.replace("/", "-")
    slug = "".join(ch if ch.isalnum() or ch == "-" else "-" for ch in slug.lower()).strip("-") or "inicio"
    href = f"https://soluciones.pruebapublica.com/?utm_source=oeip&utm_medium=cta&utm_campaign=soluciones-2026q4&utm_content={slug}"
    return f'''
<section class="proyectos-cta" data-cta="soluciones" aria-label="Proyectos propios">
  <div class="wrap">
    <div class="proyectos-panel">
      <div>
        <p class="eyebrow">Proyectos propios</p>
        <h2>Herramientas que mantengo en marcha</h2>
        <p>Si te sirve este análisis, quizá te sirvan también las herramientas que desarrollo: Tarjeta Viva, VuelveQR para objetos perdidos, Agenda local-first, Negocio Visible y Protección Digital. Sin suscripciones obligatorias.</p>
      </div>
      <div class="proyectos-actions">
        <a class="btn primary" href="{href}" target="_blank" rel="noopener noreferrer">Ver Soluciones <span aria-hidden="true">→</span></a>
        <span>El mismo autor de OEIP. Sin registro para mirar.</span>
      </div>
    </div>
  </div>
</section>'''


def coherence_note(path: str) -> str:
    if not path.startswith("/estudios/"):
        return ""
    return '''<section class="page-section" aria-label="Control de coherencia"><div class="note-box"><strong>Control de coherencia OEIP.</strong> Antes de actualizar este expediente se revisan: recuento de análisis, contextos y notas; fuentes y fechas de campo; enlaces internos; CSV/JSON y hashes; y que no se mezclen preguntas, universos o periodos. Última revisión: 2027-01-01. Si detectas una incoherencia, avisa a info@pruebapublica.com.</div></section>'''


def layout(title: str, description: str, body: str, active: str = "/", *, canonical: str = "", og_image: str = "/assets/og/oeip.png", og_title: str = "", date_published: str = "2026-12-08", date_modified: str = BUILD_ISO) -> str:
    site = "https://oeip.pruebapublica.com"
    canonical_url = canonical or active
    if not canonical_url.startswith("http"):
        canonical_url = site + canonical_url
    image_url = og_image if og_image.startswith("http") else site + og_image
    social_title = og_title or f"{title} · OEIP"
    is_article = "/estudios/" in canonical_url and not canonical_url.endswith("/estudios.html")
    og_type = "article" if is_article else "website"
    schema = {
        "@context": "https://schema.org",
        "@type": ["Article", "Report"] if is_article else ("WebSite" if active == "/" else "WebPage"),
        "name": social_title,
        "headline": social_title,
        "description": description,
        "url": canonical_url,
        "image": image_url,
        "inLanguage": "es-ES",
        "isPartOf": {"@type": "WebSite", "name": "OEIP", "url": site},
        "author": {"@type": "Person", "name": "Miguel Castillo"},
        "publisher": {
            "@type": "Organization",
            "name": "OEIP",
            "url": site,
            "logo": {"@type": "ImageObject", "url": site + "/assets/og/oeip.png"},
        },
    }
    if is_article:
        schema["license"] = "https://creativecommons.org/licenses/by/4.0/"
        schema["datePublished"] = date_published
        schema["dateModified"] = date_modified
    schema_tag = '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False, separators=(",", ":")) + '</script>'
    path = urlparse(canonical_url).path
    show_proyectos = path in ("/", "/estudios.html", "/recientes.html") or path.startswith("/estudios/")
    proyectos = proyectos_cta(canonical_url) if show_proyectos else ""
    return f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical_url)}">
<link rel="alternate" type="application/rss+xml" title="OEIP · análisis" href="https://oeip.pruebapublica.com/rss.xml">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="OEIP">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{esc(social_title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical_url)}">
<meta property="og:image" content="{esc(image_url)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="OEIP · Observatorio de Encuestas e Indicadores Públicos">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(social_title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{esc(image_url)}">
<meta name="theme-color" content="#123c46">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
<link rel="apple-touch-icon" href="/assets/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="OEIP">
{schema_tag}
<title>{esc(title)} · OEIP</title>
<style>{CSS}</style>
</head>
<body>
<div class="topline"></div>
    {nav(active)}
    {body}
    {coherence_note(path)}
{proyectos}
{footer()}
<script src="/pwa.js" defer></script>
</body>
</html>
'''


def pagehero(kicker: str, title: str, lead: str, crumbs: str = "") -> str:
    crumb_html = f'<div class="crumbs">{crumbs}</div>' if crumbs else ""
    return f'''<main class="container">
<div class="pagehero">{crumb_html}<p class="kickerline">{esc(kicker)}</p><h1>{title}</h1><p class="lede">{lead}</p></div>
'''


def subscribe_cta(compact: bool = False) -> str:
    return f'''<section class="page-section" id="aviso">
  <div class="cta">
    <div>
      <p class="eyebrow">Aviso de nuevos estudios</p>
      <h2>Un correo cuando haya un análisis nuevo.</h2>
      <p>Sin newsletter de noticias ni envíos diarios. Te aviso cuando publique un estudio o una corrección relevante. Confirmación por email y baja en un clic.</p>
    </div>
    <form class="subscribe-form" method="post" action="/api/subscribe">
      <input type="hidden" name="source" value="oeip">
      <input type="hidden" name="tags" value="oeip">
      <input type="hidden" name="page" value="{'/suscribirse.html' if compact else '/'}">
      <label for="aviso-email" class="field-label">Tu correo electrónico</label>
      <input id="aviso-email" type="email" name="email" autocomplete="email" placeholder="tu@correo.com" required>
      <button class="btn primary" type="submit">Recibir aviso</button>
    </form>
  </div>
</section>'''


def index_page() -> str:
    body = f'''
<div class="hero-band">
<div class="wrap">
    <div class="hero">
      <div>
        <p class="kicker">Investigación independiente · análisis público</p>
        <h1>Vivienda, encuestas e indicadores públicos, <em>leídos con método.</em></h1>
        <p>Analizo vivienda, encuestas, indicadores y estadísticas públicas sin convertirlos en pronósticos. Separo lo que una fuente declara, lo que un organismo estima y lo que finalmente ocurre. Primero el expediente documental; después, si procede, la evaluación.</p>
        <div class="meta"><span><b>8</b> análisis publicados</span><span><b>2</b> en preparación</span><span><b>1</b> evaluación 2023</span><span><b>1</b> metodológica</span><span><b>0</b> del 29N</span></div>
        <div class="hero-actions"><a class="btn primary" href="/estudios/vivienda-2026.html">Abrir vivienda 2026</a><a class="btn ghost" href="/estudios/cis-3574.html">Ver análisis 3574</a><a class="btn ghost" href="/casos/29n.html">Caso 29N</a><a class="btn ghost" href="/glosario.html">Glosario</a></div>
      </div>
      <aside class="signal" aria-label="Dato de la semana">
        <p class="kicker">Dato de la semana</p>
        <div class="row"><span class="label"><a href="/estudios/cis-3587.html">CIS 3587 · vivienda, primer problema</a></span><span class="value">33,3 %</span></div>
        <p class="note">CIS 3587 · campo 10–17 nov 2026 · 8.034 entrevistas · <a href="/estudios/cis-3587.html">Ver expediente y datos ↗</a></p>
        <p class="note"><strong>Más temas con fuente, periodo y serie:</strong> <a href="/estudios/vivienda-2026.html">Vivienda</a> · <a href="/estudios/epa-3t-2026.html">Empleo</a> · <a href="/estudios/eurobarometer-573.html">Corrupción</a> · <a href="/estudios.html">Todos los análisis</a>.</p>
        <p class="note"><strong>Fuente y corte:</strong> CIS 3587 (vivienda como problema principal, porcentaje ponderado); datos oficiales con fuente, fecha y límites en cada expediente.</p>
      </aside>
    </div>
  </div>

</div>

<main>
  <section class="page-section" id="empieza">
    <div class="wrap">
      <div class="sectionhead"><div><p class="eyebrow">Empieza aquí</p><h2>Empieza por una pregunta.</h2></div><p class="lede">Si es la primera visita, elige una pregunta concreta. Cada tarjeta lleva a un análisis con su fuente, su base y sus límites.</p></div>
      <div class="link-grid">
        <a class="link-card" href="/estudios/vivienda-2026.html"><span class="lc-kicker">Vivienda</span><strong>¿Qué distancia hay entre precios y renta?</strong><span>IPV 3T 2026, renta de 2024 y coste salarial del 4T 2025: tres series, tres definiciones.</span></a>
        <a class="link-card" href="/estudios/inmigracion-coste-vida-2026.html"><span class="lc-kicker">Nota de coyuntura</span><strong>Inmigración y coste de la vida: dos planos</strong><span>CIS 3594 y Eurobarómetro 106: problema del país frente a problema personal, sin restar encuestas.</span></a>
        <a class="link-card" href="/estudios/epa-3t-2026.html"><span class="lc-kicker">Empleo</span><strong>¿Por qué suben ocupación y paro a la vez?</strong><span>EPA 3T 2026: actividad, sectores, contratos y hogares. Encuesta, no registro administrativo.</span></a>
        <a class="link-card" href="/estudios/tic-ia-2026.html"><span class="lc-kicker">Tecnología</span><strong>¿Quién usa IA y quién queda fuera?</strong><span>TIC 2026 + CIS 3586: uso declarado, edad, estudios y expectativas sobre robots.</span></a>
        <a class="link-card" href="/estudios/eurobarometer-573.html"><span class="lc-kicker">Corrupción</span><strong>¿Percepción, afectación o experiencia?</strong><span>SP573: 92 % de percepción, 53 % de afectación personal y 4 % de experiencia reciente. No se suman.</span></a>
        <a class="link-card is-latest" href="/estudios/confianza-seguridad.html"><span class="lc-kicker">Nuevo · Confianza y seguridad</span><strong>Desinformación, confianza institucional y seguridad TIC</strong><span>CIS 3563 (PDF verificado), CIS 3586 y Eurostat 2024: fuentes y periodos separados.</span></a>
      </div>
    </div>
  </section>
  <section class="page-section">
    <div class="wrap">
      <div class="sectionhead"><div><p class="eyebrow">01 · Expedientes</p><h2>Ocho análisis publicados y un documento de contexto.</h2></div><p class="lede">La vivienda analiza precios, renta y territorio; el 3586 es contexto documental; el 3574, salud pública con microdatos; el TIC 2026 se cruza con el 3586; la EPA 3T 2026 analiza empleo; y Confianza, seguridad y desinformación reúne CIS 3563 y Eurostat.</p></div>
      <a class="doc-row is-latest" data-interest="1" data-publicado="2026-12-20" data-datos="2026-05-19" data-tipo="analisis" href="/estudios/confianza-seguridad.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">Confianza, seguridad y desinformación</span><span class="doc-sub">Nuevo · CIS 3563 + CIS 3586 + Eurostat 2024 · fuentes separadas</span></span>
        <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
        <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">No evaluación electoral</span></span>
        <span class="doc-type">Ver expediente →</span>
      </a>
      <a class="doc-row" data-interest="2" data-publicado="2026-12-19" data-datos="2026-11-17" data-tipo="analisis" href="/estudios/cis-3587.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">CIS 3587 · vivienda y empleo en la agenda pública</span><span class="doc-sub">Percepción ciudadana + INE · IPV/ECV/ETCL/EPA · sin microdatos</span></span>
        <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
        <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">No evaluación electoral</span></span>
        <span class="doc-type">Ver CIS 3587 →</span>
      </a>
<a class="doc-row" data-interest="1" data-publicado="2026-12-08" data-datos="2026-09-30" data-tipo="analisis" href="/estudios/vivienda-2026.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">Vivienda 2026 · precios, renta y territorio</span><span class="doc-sub">IPV 3T 2026 · renta de los hogares · coste salarial</span></span>
        <span class="doc-meta"><span class="badge ok">Fuente verificada</span></span>
        <span class="doc-meta">INE · 4-dic-2026</span>
        <span class="doc-type">Ver vivienda →</span>
      </a>
      <a class="doc-row" data-interest="4" data-publicado="2026-12-03" data-datos="2026-11-11" data-tipo="contexto" href="/estudios/cis-3586.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">CIS 3586 · Encuesta sobre tendencias sociales (VI)</span><span class="doc-sub">PDF y Excel originales · SHA-256 verificado</span></span>
        <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
        <span class="doc-meta">Campo 30-oct → 11-nov-2026</span>
        <span class="doc-type">Ver contexto 3586 →</span>
      </a>
      <a class="doc-row" data-interest="3" data-publicado="2026-07-26" data-datos="2026-07-24" data-tipo="analisis" href="/estudios/cis-3574.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">CIS 3574 · Barómetro Sanitario 2026 (2.ª oleada)</span><span class="doc-sub">Análisis con microdatos · tablas y gráficos propios</span></span>
        <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
        <span class="doc-meta">Campo 21 → 24-jul-2026</span>
        <span class="doc-type">Ver análisis 3574 →</span>
      </a>
      <a class="doc-row" data-interest="5" data-publicado="2026-12-08" data-datos="2026-11-11" data-tipo="analisis" href="/estudios/tic-ia-2026.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">TIC 2026 + CIS 3586 · IA, uso y expectativas</span><span class="doc-sub">Uso declarado de IA generativa frente a expectativas sobre robots</span></span>
        <span class="doc-meta"><span class="badge ok">Fuente verificada</span></span>
        <span class="doc-meta">INE · 11-nov-2026</span>
        <span class="doc-type">Ver uso de IA →</span>
      </a>
      <a class="doc-row" data-interest="6" data-publicado="2026-12-08" data-datos="2026-09-30" data-tipo="analisis" href="/estudios/epa-3t-2026.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">EPA 3T 2026 · empleo, paro y hogares</span><span class="doc-sub">Ocupación, actividad, sectores, contratos y territorio</span></span>
        <span class="doc-meta"><span class="badge ok">Fuente verificada</span></span>
        <span class="doc-meta">INE · 27-oct-2026</span>
        <span class="doc-type">Ver paro por CCAA →</span>
      </a>
      <a class="doc-row" data-interest="2" data-publicado="2026-12-10" data-datos="2026-03-01" data-tipo="contexto" href="/estudios/eurobarometer-573.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">Eurobarómetro SP573 · percepción, afectación y experiencia</span><span class="doc-sub">Comisión Europea · 26.494 entrevistas UE-27 · 1.017 en España</span></span>
        <span class="doc-meta"><span class="badge pending">Investigación abierta</span></span>
        <span class="doc-meta">Campo feb–mar 2026</span>
        <span class="doc-type">Ver Eurobarómetro →</span>
      </a>
      <p class="source-line" style="margin-top:14px">No hay evaluación electoral del 29N: faltan escrutinio oficial y candidaturas. La evaluación electoral publicada es la de 2023 (CIS 3411); no es una evaluación del 29N. Los ocho análisis publicados y el documento de contexto (CIS 3586) ya están disponibles; el CIS 3586 es contexto, no estimación.</p>
    </div>
  </section>
  <section class="page-section">
    <div class="wrap">
      <div class="sectionhead"><div><p class="eyebrow">02 · Qué se puede consultar</p><h2>Tres capas separadas.</h2></div><p class="lede">No se mezcla intención declarada, estimación del organismo y resultado oficial.</p></div>
      <div class="link-grid">
        <a class="link-card" href="/estudios.html"><span class="lc-kicker">Estudios</span><strong>Expedientes documentales</strong><span>Fichas de fuente, campo, muestra y trazabilidad. No son evaluaciones.</span></a>
        <a class="link-card" href="/evaluaciones.html"><span class="lc-kicker">Evaluaciones</span><strong>1 de 2023 · 29N pendiente</strong><span>La evaluación electoral de 2023 y la metodológica están publicadas; falta la del 29N.</span></a>
        <a class="link-card" href="/metodologia.html"><span class="lc-kicker">Método</span><strong>Estados y límites</strong><span>verificado, provisional y rechazado; sin nota global del organismo.</span></a>
      </div>
    </div>
  </section>
  <section class="page-section">
    <div class="wrap">
      <div class="two-col">
        <div class="panel dark"><p class="eyebrow" style="color:var(--amber-2)">Regla editorial</p><h3>El 3586 no entra en la evaluación.</h3><p class="small">Es contexto preelectoral. Su estado documental es verificado (<code>verified</code>), pero su estado de evaluación es no aplica (<code>not_applicable</code>). No se compara con el escrutinio.</p></div>
        <div class="panel"><p class="eyebrow">Regla de datos</p><h3>Si falta, se dice.</h3><p class="small">Sin fuente, fecha, hash y resultado oficial no hay fila. Sin estudio electoral verificado no hay evaluación. Sin resultados no hay gráfico.</p></div>
      </div>
    </div>
  </section>
  <section class="page-section">
    <div class="wrap">
      <div class="sectionhead"><div><p class="eyebrow">03 · Próximas investigaciones</p><h2>Lo que estoy preparando.</h2></div><p class="lede">Dos investigaciones con documentación verificada. Sin fechas hasta que el análisis y los límites estén cerrados.</p></div>
      <div class="link-grid">
        <a class="link-card" href="/investigaciones.html?t=vivienda#vivienda"><span class="lc-kicker">En preparación</span><strong>Vivienda: acceso y desigualdad</strong><span>Percepción, esfuerzo y territorio con CIS 3587 e INE.</span></a>
        <a class="link-card" href="/investigaciones.html?t=empleo#empleo"><span class="lc-kicker">En preparación</span><strong>Empleo: cantidad y calidad</strong><span>EPA, condiciones laborales y percepción con CIS 3587.</span></a>
      </div>
      <p class="source-line">La cartera completa, con fuentes y límites, está en <a href="/investigaciones.html">Próximas investigaciones</a>.</p>
    </div>
  </section>
  {subscribe_cta()}
</main>
'''
    return layout("Vivienda, encuestas e indicadores públicos con datos", "OEIP: análisis independientes de vivienda, encuestas, indicadores y estadísticas públicas. IPV 3T 2026, CIS 3574, CIS 3586, TIC 2026 y EPA 3T 2026 con datos, método y límites.", body, "/", og_title="Vivienda, encuestas e indicadores públicos con datos · OEIP")


def estudios_page(rows: list[dict]) -> str:
    row = next((r for r in rows if r["estudio"] == "3586"), None)
    doc = ""
    if row:
        doc = f'''
<a class="doc-row is-latest" data-interest="1" data-publicado="2026-12-20" data-datos="2026-05-19" data-tipo="analisis" href="/estudios/confianza-seguridad.html" style="border:1px solid var(--line)">
        <span><span class="doc-title">Confianza, seguridad y desinformación</span><span class="doc-sub">Nuevo · CIS 3563 + CIS 3586 + Eurostat 2024 · fuentes separadas</span></span>
        <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
        <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">No evaluación electoral</span></span>
        <span class="doc-type">Ver expediente →</span>
      </a>
<a class="doc-row" data-interest="2" data-publicado="2026-12-19" data-datos="2026-11-17" data-tipo="analisis" href="/estudios/cis-3587.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">CIS 3587 · vivienda y empleo en la agenda pública</span><span class="doc-sub">Percepción ciudadana + INE · IPV/ECV/ETCL/EPA · sin microdatos</span></span>
  <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
  <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">No evaluación electoral</span></span>
  <span class="doc-type">Ver CIS 3587 →</span>
</a>
<a class="doc-row" data-interest="1" data-publicado="2026-12-08" data-datos="2026-09-30" data-tipo="analisis" href="/estudios/vivienda-2026.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">Vivienda en España 2026 · precios, renta y territorio</span><span class="doc-sub">INE · IPV 3T 2026 + ECV 2025 + ETCL 2025</span></span>
  <span class="doc-meta"><span class="badge ok">Fuente verificada</span></span>
  <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">No evaluación electoral</span></span>
  <span class="doc-type">Ver vivienda →</span>
</a>
<a class="doc-row" data-interest="4" data-publicado="2026-12-03" data-datos="2026-11-11" data-tipo="contexto" href="/estudios/cis-3586.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">{esc(row["titulo"])}</span><span class="doc-sub">Estudio {esc(row["estudio"])} · {esc(row["tipo"])} · {esc(row["ambito"])}</span></span>
  <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
  <span class="doc-meta"><span class="badge context">Contexto</span> <span class="badge">Evaluación no aplica</span></span>
  <span class="doc-type">Ver contexto 3586 →</span>
</a>
<a class="doc-row" data-interest="3" data-publicado="2026-07-26" data-datos="2026-07-24" data-tipo="analisis" href="/estudios/cis-3574.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">Barómetro Sanitario 2026 · segunda oleada</span><span class="doc-sub">Estudio 3574 · salud pública · análisis con microdatos</span></span>
  <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
  <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">Evaluación no aplica</span></span>
  <span class="doc-type">Ver análisis 3574 →</span>
</a>
<a class="doc-row" data-interest="5" data-publicado="2026-12-08" data-datos="2026-11-11" data-tipo="analisis" href="/estudios/tic-ia-2026.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">TIC 2026 + CIS 3586 · IA, uso y expectativas</span><span class="doc-sub">INE + CIS · comparación agregada de uso y expectativas</span></span>
  <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
  <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">No evaluación electoral</span></span>
  <span class="doc-type">Ver uso de IA →</span>
</a>
<a class="doc-row" data-interest="6" data-publicado="2026-12-08" data-datos="2026-09-30" data-tipo="analisis" href="/estudios/epa-3t-2026.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">EPA 3T 2026 · empleo, paro y hogares</span><span class="doc-sub">INE · encuesta trimestral · no registro administrativo</span></span>
  <span class="doc-meta"><span class="badge ok">Documental verificado</span></span>
  <span class="doc-meta"><span class="badge analysis">Análisis</span> <span class="badge">No evaluación electoral</span></span>
  <span class="doc-type">Ver paro por CCAA →</span>
</a>
<a class="doc-row" data-interest="2" data-publicado="2026-12-10" data-datos="2026-03-01" data-tipo="contexto" href="/estudios/eurobarometer-573.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">Eurobarómetro SP573 · percepción, afectación y experiencia</span><span class="doc-sub">Comisión Europea · 26.494 entrevistas UE-27 · España 1.017</span></span>
  <span class="doc-meta"><span class="badge pending">Investigación abierta</span></span>
  <span class="doc-meta"><span class="badge context">Contexto</span> <span class="badge">No evaluación</span></span>
  <span class="doc-type">Ver Eurobarómetro →</span>
</a>'''
    body = pagehero("01 · Estudios", "Expedientes documentales.", "Cada ficha conserva la fuente original, el campo, la muestra, los documentos y sus hashes. Un expediente verificado como contexto no es un estudio evaluable.", 'Inicio <span>/</span> Estudios') + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Estado de la colección</strong><span>8 expedientes documentales · 1 evaluación electoral · 1 evaluación metodológica.</span></div></div>
  <p class="source-line" style="margin-bottom:12px"><a href="/fichas.html">Ver la ficha técnica comparada</a> · universo, muestra, campo, modo, error, ponderación y no respuesta. <a href="/reproducibilidad.html">Cómo se obtuvo cada cálculo</a>.</p>
  <div class="study-sort" style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:16px 0">
    <label for="study-sort" class="small"><strong>Ordenar por:</strong></label>
    <select id="study-sort" style="padding:8px 10px;border:1px solid var(--line);background:var(--white);font:inherit">
      <option value="interes">Interés editorial</option>
      <option value="publicado">Publicación · más reciente</option>
      <option value="datos">Datos · más reciente</option>
      <option value="tipo">Tipo</option>
    </select>
    <span class="small">Por defecto: interés editorial. «Más leído» no se incluye hasta tener analítica por estudio.</span>
  </div>
  <div class="doc-list" id="study-list">{doc}</div>
<a class="doc-row" data-interest="98" data-publicado="2027-01-01" data-datos="2026-12-09" data-tipo="nota" href="/estudios/inmigracion-coste-vida-2026.html" style="border:1px solid var(--line)">
  <span><span class="doc-title">Inmigración y coste de la vida: dos problemas, dos preguntas</span><span class="doc-sub">Nota de coyuntura · CIS 3594 + Eurobarómetro 106 · país frente a personal</span></span>
  <span class="doc-meta"><span class="badge context">Nota</span></span>
  <span class="doc-meta"><span class="badge">Sin dataset propio</span></span>
  <span class="doc-type">Leer nota →</span>
</a>
  <a class="doc-row" data-interest="99" href="/casos/29n.html" style="border:1px solid var(--line)">
    <span><span class="doc-title">Caso 29N · preelectoral CIS 3584 y último barómetro</span><span class="doc-sub">Estimación, voto directo y agenda · caso provisional, sin evaluación</span></span>
    <span class="doc-meta"><span class="badge context">Provisional</span></span>
    <span class="doc-meta">CIS · 2026</span>
    <span class="doc-type">Ver caso →</span>
  </a>
  <div class="note-box"><strong>Lectura correcta:</strong> «Documental verificado» significa que el documento y sus hashes están comprobados. No significa que el estudio sea una estimación electoral válida ni que pueda evaluarse.</div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Estudios evaluables</p><h2>Ahora mismo: ninguno.</h2></div><p class="lede">Los estudios electorales de 2015–2023 siguen en estado provisional. No se convierten en evaluaciones por el hecho de existir en el inventario.</p></div>
  <div class="empty-large"><div class="ring">◌</div><strong>Sin estudios electorales verificados</strong><span>La colección se completará cuando cada estudio tenga fuente, campo, muestra, tipo y estado de evaluación documentados.</span></div>
</section>
<script src="/assets/study-sort.js" defer></script>
</main>'''
    return layout("Estudios", "Expedientes documentales OEIP: Vivienda 2026, CIS 3586, CIS 3574, TIC 2026 + CIS 3586 y EPA 3T 2026; sin evaluación electoral.", body, "/estudios.html")


def dossier_page(row: dict, manifest: dict) -> str:
    pdf = manifest["pdf"]; xlsx = manifest["xlsx"]
    body = pagehero("Expediente documental · CIS 3586", "Encuesta sobre tendencias sociales (VI).", "Ficha documental del estudio 3586. Se conserva como contexto preelectoral verificado. No es una estimación electoral y no genera evaluación.", 'Inicio <span>/</span> <a href="/estudios.html">Estudios</a> <span>/</span> CIS 3586') + f'''
<div class="study-actions">
  <a class="btn primary" href="/data/v1/estudios.json" download>Descargar índice (JSON)</a>
  <a class="btn ghost" href="/datos.html">Ver datos y método</a>
  <details><summary>Citar</summary><p>Castillo, M. (2026). «CIS 3586: encuesta sobre tendencias sociales (VI)». OEIP. https://oeip.pruebapublica.com/estudios/cis-3586.html · Fuente: CIS 3586, campo 30 oct–11 nov 2026.</p></details>
  <span class="next">Siguiente: <a href="/estudios/tic-ia-2026.html">TIC 2026, uso de IA</a></span>
</div>
<section class="page-section">
  <p class="source-line"><strong>Título oficial:</strong> «Encuesta sobre tendencias sociales (VI)». El diseño es transversal: describe opiniones y expectativas en un momento, no una serie temporal.</p>
  <div class="note-box"><strong>Advertencia expresa:</strong> el 3586 no constituye una estimación electoral. Es una encuesta transversal sobre opiniones y expectativas, con un módulo C2R de intención de voto. No mide una tendencia temporal, no se compara con el escrutinio y no satisface el prerrequisito de evaluación.</div>
  <div class="dossier-hero">
    <div>
      <div class="meta-grid">
        <div class="meta-item"><dt>Estudio</dt><dd>{esc(row["estudio"])}<small>{esc(row["titulo"])}</small></dd></div>
        <div class="meta-item"><dt>Organismo</dt><dd>CIS<small>Centro de Investigaciones Sociológicas</small></dd></div>
        <div class="meta-item"><dt>Ámbito</dt><dd>{esc(row["ambito"])}<small>Población de 18 años y más</small></dd></div>
        <div class="meta-item"><dt>Trabajo de campo</dt><dd>{esc(row["campo_inicio"])} → {esc(row["campo_fin"])}<small>Fechas del avance del CIS</small></dd></div>
        <div class="meta-item"><dt>Publicación</dt><dd>{esc(row["publicacion"])}<small>Avance de resultados</small></dd></div>
        <div class="meta-item"><dt>Muestra</dt><dd>{esc(row["muestra"])}<small>Entrevistas realizadas</small></dd></div>
      </div>
    </div>
    <aside class="dossier-stamp">
      <div class="stamp-label">Estado del expediente</div>
      <div class="stamp-big">Contexto</div>
      <p class="stamp-sub">Documento verificado, evaluación no aplicable.</p>
      <div class="stamp-badges"><span class="badge ok">Documental verificado</span><span class="badge context">Uso: contexto</span><span class="badge blocked">Evaluación: no aplica</span></div>
    </aside>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Trazabilidad documental</p><h2>Los archivos originales, no solo sus nombres.</h2></div><p class="lede">PDF y Excel descargados de la ficha del CIS. Los hashes se recalculan en la validación del proyecto.</p></div>
  <div class="tablewrap"><table class="data-table">
    <thead><tr><th>Documento</th><th>Archivo local</th><th>Tamaño</th><th>SHA-256</th><th>Fuente</th></tr></thead>
    <tbody>
      <tr><td><strong>Avance de resultados</strong><br><span class="badge ok" data-state="verified" title="Estado documental: verificado">verificado</span></td><td class="hash">{esc(pdf["file"])}</td><td>{fmt_bytes(pdf["bytes"])}</td><td class="hash">{esc(pdf["sha256"])}</td><td><a href="{esc(pdf["url"])}" rel="noopener" target="_blank">CIS PDF ↗</a></td></tr>
      <tr><td><strong>Cruces completos</strong><br><span class="badge ok" data-state="verified" title="Estado documental: verificado">verificado</span></td><td class="hash">{esc(xlsx["file"])}</td><td>{fmt_bytes(xlsx["bytes"])}</td><td class="hash">{esc(xlsx["sha256"])}</td><td><a href="{esc(xlsx["url"])}" rel="noopener" target="_blank">CIS Excel ↗</a></td></tr>
    </tbody>
  </table></div>
  <p class="source-line" style="margin-top:12px">Consultado: {esc(manifest.get("consulted_at", "—"))}. Estado del manifest: <code>{esc(manifest.get("state", "—"))}</code>. Uso: <code>{esc(manifest.get("use", "—"))}</code>. Evaluación: <code>{esc(manifest.get("evaluation_state", "—"))}</code>.</p>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Qué contiene</h3><p class="small">Frecuencias y cruces de una encuesta nacional transversal sobre opiniones y expectativas. Incluye un módulo de intención de voto C2R, pero el estudio no es una estimación electoral.</p></div>
    <div class="panel"><h3>Qué no se hace aquí</h3><p class="small">No se calcula MAE, sesgo ni error. No se compara con resultados. No se estiman provincias ni escaños. No se usa para la media del 29N.</p></div>
  </div>
  <div class="note-box"><strong>Motivo:</strong> el campo termina antes del 29N, pero la publicación es posterior. Además, su estado de evaluación es <code>not_applicable</code>: no es un estudio electoral evaluable.</div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Lectura del expediente</p><h2>Qué encuentra el CIS 3586.</h2></div><p class="lede">Síntesis descriptiva de los resultados. Las cifras son del CIS; las sumas y diferencias son cálculos OEIP. No hay inferencia causal ni estimación electoral.</p></div>
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Lectura en cuatro niveles</strong><span>Dato original · cálculo OEIP · interpretación · limitación. Cada tabla remite a su pregunta y hoja.</span></div></div>
  <p class="lede"><strong>Resumen.</strong> El 3586 describe una opinión pública que pide protección pública, desconfía de los partidos y mira con ambivalencia el cambio tecnológico. No es un pronóstico electoral.</p>
  <div class="two-col" style="margin-top:22px">
    <div class="panel"><h3>Estado y confianza</h3><p class="small">El 72,8 % apoya que el Estado intervenga en la economía; solo el 21,1 % prefiere no intervención. Pero la confianza media en los partidos es 3,88/10, frente a 6,53 en la Constitución. El 47,2 % <strong>dice</strong> confiar menos en los partidos que hace cinco años; es una declaración retrospectiva, no una serie objetiva.</p><p class="small"><span class="badge context">P3 · P4 · P5</span></p></div>
    <div class="panel"><h3>Tecnología y trabajo</h3><p class="small">El 58,2 % cree que los robots aumentarán el paro y solo el 9,9 % que crearán empleo. El 84,2 % espera más robots que sustituyan trabajadores. La expansión tecnológica se ve como presión laboral, no como promesa automática.</p><p class="small"><span class="badge context">P12 · P13 · P19</span></p></div>
  </div>
  <div class="two-col" style="margin-top:14px">
    <div class="panel"><h3>Futuro social</h3><p class="small">El 76,9 % espera más soledad, el 69,6 % más desastres naturales, el 62,7 % más diferencias sociales y el 57,5 % más deterioro ambiental. En paralelo, el 70,2 % espera más mujeres en puestos de responsabilidad y el 72,7 % más interés por la salud. No se mide apoyo a la igualdad ni una tendencia temporal.</p><p class="small"><span class="badge context">P16 · P17 · P18 · P19</span></p></div>
    <div class="panel"><h3>Interés y educación</h3><p class="small">El 63,3 % declara mucho o bastante interés político. La brecha por estudios es muy grande: 80,1 % entre titulados superiores frente a 33,3 % entre quienes no tienen estudios. Es una asociación descriptiva, no una relación causal.</p><p class="small"><span class="badge context">P1</span></p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Resultados</p><h2>Las cifras que sostienen la lectura.</h2></div><p class="lede">Tablas seleccionadas por relevancia sustantiva. No se reproducen las 54 preguntas: el inventario completo está en el repositorio.</p></div>
  <h3>Trazabilidad de los titulares</h3>
  <div class="tablewrap"><table class="data-table"><thead><tr><th>Titular</th><th>Pregunta</th><th>Base</th><th>Fuente</th></tr></thead><tbody>
  <tr><td>72,75 % apoya intervención del Estado</td><td>P3</td><td class="num">8.044</td><td>PDF p. 3; Excel `Resultados`</td></tr>
  <tr><td>63,32 % mucho/bastante interés</td><td>P1 (suma)</td><td class="num">8.044</td><td>PDF p. 2; Excel `Nivel de estudios`</td></tr>
  <tr><td>58,20 % robots aumentarán el paro</td><td>P12</td><td class="num">8.044</td><td>PDF p. 7; Excel `Nivel de estudios`</td></tr>
  <tr><td>6,53 confianza media en la Constitución</td><td>P4</td><td class="num">7.809</td><td>PDF p. 4; Excel `Resultados`</td></tr>
  <tr><td>3,88 confianza media en partidos</td><td>P4</td><td class="num">7.932</td><td>PDF p. 4; Excel `Resultados`</td></tr>
  <tr><td>84,2 % más robots que sustituyen</td><td>P19</td><td class="num">8.044</td><td>PDF p. 10</td></tr>
  <tr><td>76,9 % más soledad</td><td>P17</td><td class="num">8.044</td><td>PDF p. 10</td></tr>
  <tr><td>62,7 % más diferencias sociales</td><td>P18</td><td class="num">8.044</td><td>PDF p. 10</td></tr>
  <tr><td>47,2 % dice confiar menos en partidos</td><td>P5</td><td class="num">8.044</td><td>PDF p. 4</td></tr>
  <tr><td>8,95 probabilidad media de voto</td><td>C1</td><td class="num">8.012</td><td>PDF p. 12</td></tr>
  <tr><td>78,9 % marca 10 en probabilidad de voto</td><td>C1</td><td class="num">8.044</td><td>PDF p. 12</td></tr>
  </tbody></table></div>
  <p class="source-line">Sumas y diferencias: cálculo OEIP. Datos: CIS. Las bases de P4 y C1 excluyen NS/NC cuando el CIS calcula la media.</p>
  <h3>Intervención económica por ideología</h3>
  <div class="tablewrap"><table class="data-table"><thead><tr><th>Autoubicación</th><th>Apoya intervención</th><th>Base ponderada</th></tr></thead><tbody>
  <tr><td>1 Izquierda</td><td class="num">90,45 %</td><td class="num">1.452,9</td></tr><tr><td>2</td><td class="num">95,92 %</td><td class="num">511,2</td></tr><tr><td>3</td><td class="num">95,28 %</td><td class="num">1.086,1</td></tr><tr><td>4</td><td class="num">88,04 %</td><td class="num">676,3</td></tr><tr><td>5</td><td class="num">64,75 %</td><td class="num">1.635,6</td></tr><tr><td>6</td><td class="num">60,68 %</td><td class="num">598,5</td></tr><tr><td>7</td><td class="num">51,59 %</td><td class="num">565,0</td></tr><tr><td>8</td><td class="num">45,11 %</td><td class="num">479,4</td></tr><tr><td>9</td><td class="num">43,68 %</td><td class="num">102,4</td></tr><tr><td>10 Derecha</td><td class="num">43,41 %</td><td class="num">631,6</td></tr>
  </tbody></table></div>
  <p class="source-line">CIS 3586, P3. Excel `Escala de ideología`. Porcentajes verticales ponderados. Total: 72,75 %. El apoyo cae 47,0 puntos entre los extremos.</p>
  <figure class="figure"><img src="{{FIG_INTERVENCION}}" alt="Gráfico de barras: apoyo a la intervención económica por autoubicación ideológica, del 90% en la izquierda al 43% en la derecha."><figcaption>Apoyo a la intervención económica por ideología. Fuente: CIS 3586, P3; elaboración OEIP.</figcaption></figure>

  <h3>Interés político por nivel de estudios</h3>
  <div class="tablewrap"><table class="data-table"><thead><tr><th>Estudios</th><th>Mucho + bastante</th><th>Base</th></tr></thead><tbody>
  <tr><td>Sin estudios</td><td class="num">33,30 %</td><td class="num">220,2</td></tr><tr><td>Primaria</td><td class="num">43,38 %</td><td class="num">735,6</td></tr><tr><td>Secundaria 1.ª</td><td class="num">54,02 %</td><td class="num">2.242,0</td></tr><tr><td>Secundaria 2.ª</td><td class="num">69,42 %</td><td class="num">1.191,7</td></tr><tr><td>FP</td><td class="num">61,63 %</td><td class="num">1.369,8</td></tr><tr><td>Superiores</td><td class="num">80,14 %</td><td class="num">2.216,6</td></tr>
  </tbody></table></div>
  <p class="source-line">CIS 3586, P1. Excel `Nivel de estudios`. Suma de “Mucho” y “Bastante”. Total: 63,32 %. Diferencia superiores–sin estudios: 46,8 puntos.</p>
  <figure class="figure"><img src="{{FIG_INTERES}}" alt="Gráfico de barras: interés político alto o bastante por nivel de estudios, del 33% sin estudios al 80% con estudios superiores."><figcaption>Interés político por estudios. Fuente: CIS 3586, P1; elaboración OEIP.</figcaption></figure>

  <h3>Robots, paro y educación</h3>
  <div class="tablewrap"><table class="data-table"><thead><tr><th>Estudios</th><th>Más paro</th><th>Más empleo</th><th>Base</th></tr></thead><tbody>
  <tr><td>Sin estudios</td><td class="num">50,75 %</td><td class="num">11,88 %</td><td class="num">220,2</td></tr><tr><td>Primaria</td><td class="num">66,20 %</td><td class="num">2,75 %</td><td class="num">735,6</td></tr><tr><td>Secundaria 1.ª</td><td class="num">63,15 %</td><td class="num">6,66 %</td><td class="num">2.242,0</td></tr><tr><td>Secundaria 2.ª</td><td class="num">57,39 %</td><td class="num">12,43 %</td><td class="num">1.191,7</td></tr><tr><td>FP</td><td class="num">59,60 %</td><td class="num">10,38 %</td><td class="num">1.369,8</td></tr><tr><td>Superiores</td><td class="num">50,92 %</td><td class="num">13,60 %</td><td class="num">2.216,6</td></tr>
  </tbody></table></div>
  <p class="source-line">CIS 3586, P12. Excel `Nivel de estudios`. Porcentajes verticales ponderados. Total: 58,20 % cree que aumentará el paro; 9,88 % cree que se crearán más puestos.</p>
  <figure class="figure"><img src="{{FIG_ROBOTS}}" alt="Gráfico de barras: porcentaje que cree que los robots aumentarán el paro por nivel de estudios."><figcaption>Expectativa de paro tecnológico por estudios. Fuente: CIS 3586, P12; elaboración OEIP.</figcaption></figure>

  <h3>Confianza institucional</h3>
  <div class="tablewrap"><table class="data-table"><thead><tr><th>Institución</th><th>Media 1–10</th></tr></thead><tbody>
  <tr><td>Constitución de 1978</td><td class="num">6,53</td></tr><tr><td>Tribunal Constitucional</td><td class="num">4,94</td></tr><tr><td>Justicia</td><td class="num">4,92</td></tr><tr><td>Organizaciones empresariales</td><td class="num">4,53</td></tr><tr><td>Medios de comunicación</td><td class="num">4,36</td></tr><tr><td>Parlamento</td><td class="num">4,34</td></tr><tr><td>Gobierno de España</td><td class="num">4,14</td></tr><tr><td>Partidos políticos</td><td class="num">3,88</td></tr><tr><td>Sindicatos</td><td class="num">3,84</td></tr>
  </tbody></table></div>
  <p class="source-line">CIS 3586, P4. PDF p. 4 y Excel `Resultados`. Medias calculadas por el CIS; N válido entre 7.809 y 8.020.</p>
  <figure class="figure"><img src="{{FIG_CONFIANZA}}" alt="Gráfico de barras horizontales: confianza media en instituciones, máxima en la Constitución y mínima en partidos y sindicatos."><figcaption>Confianza media institucional. Fuente: CIS 3586, P4; elaboración OEIP.</figcaption></figure>

  <h3>Expectativas sociales a diez años</h3>
  <div class="tablewrap"><table class="data-table"><thead><tr><th>Expectativa</th><th>“Más que ahora”</th></tr></thead><tbody>
  <tr><td>Robots que sustituyen a trabajadores</td><td class="num">84,2 %</td></tr><tr><td>Soledad o aislamiento</td><td class="num">76,9 %</td></tr><tr><td>Teletrabajo en casa</td><td class="num">76,1 %</td></tr><tr><td>Desastres naturales</td><td class="num">69,6 %</td></tr><tr><td>Diferencias sociales y económicas</td><td class="num">62,7 %</td></tr><tr><td>Deterioro del medio ambiente</td><td class="num">57,5 %</td></tr>
  </tbody></table></div>
  <p class="source-line">CIS 3586, P17–P19. PDF pp. 9–10. Porcentajes ponderados.</p>
  <figure class="figure"><img src="{{FIG_EXPECTATIVAS}}" alt="Gráfico de barras horizontales: expectativas sociales a diez años, con robots sustituyendo trabajadores a la cabeza."><figcaption>Expectativas sociales. Fuente: CIS 3586, P17–P19; elaboración OEIP.</figcaption></figure>

  <h3>Módulo electoral: solo contexto</h3>
  <div class="tablewrap"><table class="data-table"><thead><tr><th>Indicador</th><th>Total</th><th>18–24</th><th>75+</th></tr></thead><tbody>
  <tr><td>PSOE</td><td class="num">26,06 %</td><td class="num">15,62 %</td><td class="num">39,10 %</td></tr><tr><td>PP</td><td class="num">15,61 %</td><td class="num">12,85 %</td><td class="num">19,63 %</td></tr><tr><td>VOX</td><td class="num">11,41 %</td><td class="num">14,73 %</td><td class="num">4,43 %</td></tr><tr><td>No sabe todavía</td><td class="num">15,67 %</td><td class="num">17,26 %</td><td class="num">15,60 %</td></tr>
  <tr><td>C1 · probabilidad media de voto</td><td class="num">8,95/10</td><td class="num">—</td><td class="num">—</td></tr>
  </tbody></table></div>
  <div class="note-box"><strong>No es una estimación electoral.</strong> C2R mide intención declarada en una encuesta transversal sobre opiniones y expectativas. No se compara con el 29N, no se convierte en escaños y no entra en la evaluación. La preferencia por Sánchez como presidente es 30,3 %, Feijóo 16,1 %, Abascal 9,2 % (C4R), también como contexto. En C1, la pregunta es la probabilidad de votar “si mañana se celebrasen elecciones generales”, escala 0–10; la media es 8,95 y el 78,9 % marca 10, con base 8.012 para la media.</p>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Tensiones que merecen atención</h3><ul class="small"><li>Más demanda de Estado y baja confianza en partidos y Gobierno.</li><li>Expansión tecnológica esperada y temor mayoritario al paro.</li><li>Más presencia esperada de mujeres en puestos de responsabilidad y más interés por la salud, junto a más soledad y desigualdad.</li><li>Probabilidad declarada de voto alta (C1: media 8,95/10; 78,9 % marca 10; base 8.012) y alta indeterminación electoral.</li></ul></div>
    <div class="panel"><h3>Qué no puede concluirse</h3><ul class="small"><li>Tendencia temporal con una sola encuesta.</li><li>Causalidad por educación, edad, clase o ideología.</li><li>Significación estadística sin microdatos y diseño.</li><li>Provincias, escaños, gobiernos o resultado electoral.</li></ul></div>
  </div>
  <p class="source-line">Este análisis se publica en esta página; los datos agregados y descargables están en <a href="/datos.html">Datos y descargas</a>. El código y los originales se conservan en el repositorio privado del proyecto.</p>
</section>
<section class="page-section">
  <h2>Documentos</h2>
  <p><a class="btn primary" href="{esc(pdf["url"])}" rel="noopener" target="_blank">PDF original</a> <a class="btn ghost" href="{esc(xlsx["url"])}" rel="noopener" target="_blank" style="border-color:var(--line);color:var(--petrol)">Excel de cruces</a> <a class="btn ghost" href="/evaluaciones.html" style="border-color:var(--line);color:var(--petrol)">Ver estado de evaluación</a></p>
</section>
</main>'''
    body = (body
        .replace("{FIG_INTERVENCION}", data_uri(ROOT / "docs" / "figuras" / "3586-intervencion-ideologia.png"))
        .replace("{FIG_INTERES}", data_uri(ROOT / "docs" / "figuras" / "3586-interes-estudios.png"))
        .replace("{FIG_ROBOTS}", data_uri(ROOT / "docs" / "figuras" / "3586-robots-estudios.png"))
        .replace("{FIG_CONFIANZA}", data_uri(ROOT / "docs" / "figuras" / "3586-confianza.png"))
        .replace("{FIG_EXPECTATIVAS}", data_uri(ROOT / "docs" / "figuras" / "3586-expectativas.png")))
    return layout("CIS 3586 · expediente documental y análisis", "Análisis independiente del CIS 3586: contexto preelectoral, resultados sociales, tablas y límites. No es estimación electoral.", body, "/estudios.html", canonical="/estudios/cis-3586.html", og_image="/assets/og/cis-3586.png")


def evaluacion_electoral_3411_page() -> str:
    rows = [
        ("PP", "31,4", "33,1", "−1,7", "122–140", "137", "Sí"),
        ("PSOE", "31,2", "31,7", "−0,5", "115–135", "121", "Sí"),
        ("Sumar", "16,4", "12,3", "+4,1", "43–50", "31", "No"),
        ("VOX", "10,6", "12,4", "−1,8", "21–29", "33", "No"),
        ("ERC", "1,6", "1,9", "−0,3", "5–7", "7", "Sí"),
        ("Junts", "1,1", "1,6", "−0,5", "3–6", "7", "No"),
        ("EH Bildu", "1,2", "1,4", "−0,2", "4–7", "6", "Sí"),
        ("EAJ-PNV", "1,0", "1,1", "−0,1", "3–5", "5", "Sí"),
        ("BNG", "1,0", "0,6", "+0,4", "2–3", "1", "No"),
        ("CCa", "0,3", "0,5", "−0,2", "0–1", "1", "Sí"),
        ("CUP", "0,6", "0,4", "+0,2", "0–1", "0", "Sí"),
        ("UPN", "—", "0,2", "—", "—", "1", "—"),
    ]
    # Gráfico de puntos: estimación CIS frente a resultado oficial.
    chart_rows = [
        ("PP", 31.4, 33.1, "−1,7"), ("PSOE", 31.2, 31.7, "−0,5"),
        ("Sumar", 16.4, 12.3, "+4,1"), ("VOX", 10.6, 12.4, "−1,8"),
        ("ERC", 1.6, 1.9, "−0,3"), ("Junts", 1.1, 1.6, "−0,5"),
        ("EH Bildu", 1.2, 1.4, "−0,2"), ("EAJ-PNV", 1.0, 1.1, "−0,1"),
        ("BNG", 1.0, 0.6, "+0,4"), ("CCa", 0.3, 0.5, "−0,2"), ("CUP", 0.6, 0.4, "+0,2"),
    ]
    x0, x1, y0, step, maxv = 150, 690, 72, 28, 35
    def xpos(v): return x0 + (v / maxv) * (x1 - x0)
    chart = []
    chart.append(f'<line x1="{x0}" y1="34" x2="{x1}" y2="34" stroke="#d9d1c2" stroke-width="1"/>')
    for tick in (0, 10, 20, 30):
        x = xpos(tick)
        chart.append(f'<line x1="{x:.1f}" y1="34" x2="{x:.1f}" y2="{y0 + step * len(chart_rows) - 8}" stroke="#e9e3d7" stroke-width="1"/>')
        chart.append(f'<text x="{x:.1f}" y="{y0 + step * len(chart_rows) + 12}" text-anchor="middle" font-size="10" fill="#69777a">{tick} %</text>')
    for i, (name, cis, off, diff) in enumerate(chart_rows):
        y = y0 + i * step
        xc, xo = xpos(cis), xpos(off)
        hot = name in ("Sumar", "VOX")
        chart.append(f'<text x="18" y="{y+4}" font-size="11" font-weight="{"700" if hot else "500"}" fill="#1e292d">{esc(name)}</text>')
        chart.append(f'<line x1="{xc:.1f}" y1="{y}" x2="{xo:.1f}" y2="{y}" stroke="#c9bfae" stroke-width="2"/>')
        chart.append(f'<circle cx="{xc:.1f}" cy="{y}" r="4" fill="#d99532"><title>{esc(name)}: CIS {cis:.1f} %</title></circle>')
        chart.append(f'<circle cx="{xo:.1f}" cy="{y}" r="4" fill="#123c46"><title>{esc(name)}: oficial {off:.1f} %</title></circle>')
        chart.append(f'<text x="{x1+30}" y="{y+4}" text-anchor="end" font-size="10" font-weight="{"700" if hot else "500"}" fill="{"#8b3f31" if hot else "#69777a"}">{diff} pp</text>')
    chart_svg = (
        '<div class="viz"><svg viewBox="0 0 760 410" role="img" aria-labelledby="eval-chart-title eval-chart-desc">'
        '<title id="eval-chart-title">Estimación del CIS y resultado oficial por partido, 23J 2023</title>'
        '<desc id="eval-chart-desc">Gráfico de puntos. El punto ámbar es la estimación del CIS; el punto petróleo, el resultado oficial. La línea muestra la diferencia en puntos porcentuales. Sumar y VOX son los casos destacados.</desc>'
        '<text x="18" y="18" font-size="10" fill="#69777a">CIS 3411 · estimación de voto</text>'
        '<text x="742" y="18" text-anchor="end" font-size="10" fill="#69777a">Oficial 23J</text>'
        '<circle cx="420" cy="14" r="4" fill="#d99532"/><text x="430" y="18" font-size="10" fill="#69777a">CIS</text>'
        '<circle cx="472" cy="14" r="4" fill="#123c46"/><text x="482" y="18" font-size="10" fill="#69777a">Oficial</text>'
        + ''.join(chart) + '</svg>'
        '<div class="viz-caption">Cada fila compara la estimación del CIS con el resultado oficial. Sumar (+4,1 pp) y VOX (−1,8 pp) concentran el error principal. La tabla siguiente da las cifras y los escaños.</div></div>'
    )
    body = pagehero(
        "Evaluación electoral · CIS 3411",
        "Acertó el ganador; falló el tamaño de Sumar y VOX.",
        "El CIS estimó una victoria del PP por delante del PSOE. Acertó el orden y los rangos de escaños de los dos grandes, pero sobreestimó a Sumar y subestimó a VOX. Una encuesta preelectoral no es una predicción exacta.",
        'Inicio <span>/</span> <a href="/evaluaciones.html">Evaluaciones</a> <span>/</span> CIS 3411',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>1 evaluación electoral · CIS 3411 · 23J</strong><span>Comparación entre la estimación de voto del CIS y los resultados oficiales del Ministerio del Interior. Datos de campo: 8–27 de junio de 2023.</span></div></div>
  <div class="kpi-grid">
    <div class="kpi"><span class="kpi-label">Error medio · 11 fuerzas</span><strong>0,9 pp</strong><span class="kpi-note">media de diferencias absolutas</span></div>
    <div class="kpi"><span class="kpi-label">Error medio · 4 grandes</span><strong>2,0 pp</strong><span class="kpi-note">PP · PSOE · Sumar · VOX</span></div>
    <div class="kpi"><span class="kpi-label">Rangos de escaños</span><strong>7/11</strong><span class="kpi-note">incluyen el resultado oficial</span></div>
    <div class="kpi"><span class="kpi-label">Ganador</span><strong>PP</strong><span class="kpi-note">acertado · 137 escaños</span></div>
  </div>
  {chart_svg}
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · Resultado</p><h2>El orden acertó; el bloque de Sumar y VOX, no.</h2></div><p class="lede">El CIS estimó PP 31,4 % y PSOE 31,2 %, con rangos de 122–140 y 115–135 escaños. El resultado oficial fue PP 137 y PSOE 121. El error grande está en Sumar (+4,1 pp) y VOX (−1,8 pp).</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Partido</th><th>CIS %</th><th>Oficial %</th><th>Diferencia</th><th>Escaños CIS</th><th>Escaños oficiales</th><th>Rango</th></tr></thead>
    <tbody>{''.join(f'<tr><td>{esc(a)}</td><td class="num">{esc(b)}</td><td class="num">{esc(c)}</td><td class="num">{esc(d)}</td><td>{esc(e)}</td><td class="num">{esc(f)}</td><td>{esc(g)}</td></tr>' for a,b,c,d,e,f,g in rows)}</tbody>
  </table></div>
  <p class="source-line">CIS 3411: estimación de voto, n=29.201, campo 8–27 jun 2023, CATI, ±0,6 %. Oficial: Ministerio del Interior, Congreso 23J, 24.688.087 votos válidos. Porcentajes sobre voto válido. <strong>Total oficial: 350 escaños.</strong> UPN (1) no forma parte de las 11 fuerzas con estimación CIS; se incluye solo para cerrar el total.</p>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel dark"><h3>Qué se puede concluir</h3><p class="small">La estimación del CIS acertó el ganador y el rango de escaños de PP y PSOE. El error relevante está en el reparto entre Sumar y VOX: Sumar quedó 4,1 pp por encima y VOX 1,8 pp por debajo. Junts y BNG quedaron fuera de su rango por un escaño.</p></div>
    <div class="panel"><h3>Qué no se puede concluir</h3><p class="small">No hay indicio de manipulación: es una encuesta preelectoral, con voto oculto, indecisos, transferencias y participación. Un error en un partido no demuestra fraude ni invalida la encuesta entera. Tampoco es una evaluación de todas las casas ni de las encuestas privadas.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="panel"><p class="eyebrow">Método</p><h3>Estimación de voto frente a escrutinio.</h3><p class="small">Se compara la estimación de voto del CIS con el porcentaje oficial sobre votos válidos y su horquilla de escaños con el resultado del Congreso. No se recalcula la estimación ni se mezcla con intención directa. Los escaños del CIS son un rango; el resultado oficial es un número cerrado.</p><p class="source-line">Fuentes: <a href="https://www.cis.es/es/estudios/preelectoral-elecciones-generales-2023" target="_blank" rel="noopener">CIS 3411</a> · <a href="https://www.cis.es/documents/d/guest/3411_estimacion" target="_blank" rel="noopener">estimación de voto</a> · <a href="https://www.infoelectoral.mir.es/" target="_blank" rel="noopener">Ministerio del Interior</a>. El CSV de la comparación está en <a href="/datos.html">Datos</a>.</p></div>
</section>
</main>'''
    return layout("Evaluación electoral CIS 3411", "Evaluación electoral del CIS 3411 para las generales de 2023: estimación de voto frente a resultados oficiales, errores y rangos de escaños.", body, "/evaluaciones/electoral-cis-3411-2023.html")


def evaluacion_metodologica_page() -> str:
    rows = [
        ("Especialista: valoración positiva", "78,5 %", "79,3 %", "1.138 (nota) / 1.180 (microdato)", "Base distinta; no cambia la lectura."),
        ("Primaria: valoración positiva", "82,1 %", "82,0 %", "2.020 usuarias / 2.042 válidos", "Coincide al redondear."),
        ("Atendido el mismo día o el siguiente", "21,0 %", "21,5 %", "2.020 (P5C)", "Diferencia de cálculo; misma base."),
        ("Sin cita antes", "72,0 %", "73,7 %", "2.020 (P5C)", "Diferencia de cálculo; misma base."),
        ("Cita no conveniente", "4,7 %", "4,8 %", "2.020 (P5C)", "Coincide al redondear."),
        ("IA: incomodidad total", "44,9 / 30,4 / 27,1 / 38,2 %", "45,2 / 31,2 / 27,6 / 39,0 %", "2.644", "N.S./N.C. incluidos en el denominador."),
        ("Espera media hasta especialista", "139,58 días", "141,25 días", "1.417 / 1.462 válidos", "Diferencia por casos válidos."),
        ("Espera > 6 meses", "19,9 %", "20,7 %", "1.417 / 1.462 válidos", "Misma dirección; no cambia la conclusión."),
        ("Seguimiento: espera > 6 meses", "30,8 %", "31,4 %", "484 / 512 válidos", "Diferencia pequeña, misma lectura."),
    ]
    body = pagehero(
        "Evaluación metodológica · CIS 3574",
        "Reproducir la tabla, no acertar unas elecciones.",
        "Esta evaluación comprueba si los porcentajes publicados por el CIS se reproducen con sus microdatos, con la misma base y ponderación. No evalúa intención de voto ni acierto electoral.",
        'Inicio <span>/</span> <a href="/evaluaciones.html">Evaluaciones</a> <span>/</span> CIS 3574',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>1 evaluación metodológica · 1 electoral de 2023 · 0 del 29N</strong><span>La metodológica comprueba reproducibilidad; la electoral de 2023 compara el CIS 3411 con el escrutinio. No se mezclan, y el 29N sigue pendiente.</span></div></div>
  <div class="kpi-grid">
    <div class="kpi"><span class="kpi-label">Diferencias documentadas</span><strong>9</strong><span class="kpi-note">PDF/nota frente a microdato</span></div>
    <div class="kpi"><span class="kpi-label">Cambios de sentido</span><strong>0</strong><span class="kpi-note">Ninguna conclusión se invierte</span></div>
    <div class="kpi"><span class="kpi-label">Muestra</span><strong>2.644</strong><span class="kpi-note">CIS 3574 · CATI</span></div>
    <div class="kpi"><span class="kpi-label">Error</span><strong>±1,9 %</strong><span class="kpi-note">95,5 %, p=q, MAS</span></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · Resultado</p><h2>Las diferencias están en la base, no en el sentido.</h2></div><p class="lede">La tabla publicada y el recálculo con microdatos coinciden en la dirección de todas las lecturas. Las diferencias aparecen al cambiar la base, el tratamiento de N.S./N.C. o los casos válidos para una media.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Indicador</th><th>PDF / nota</th><th>Microdato</th><th>Base</th><th>Lectura</th></tr></thead>
    <tbody>{''.join(f'<tr><td>{esc(a)}</td><td class="num">{esc(b)}</td><td class="num">{esc(c)}</td><td>{esc(d)}</td><td>{esc(e)}</td></tr>' for a,b,c,d,e in rows)}</tbody>
  </table></div>
  <p class="source-line">Fuente: CIS 3574, PDF de resultados, nota técnica de Sanidad y microdatos MD3574. Ponderación PESO. Los hashes y la ficha técnica están en <a href="/fichas.html">Fichas técnicas</a>.</p>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel dark"><h3>Qué se puede concluir</h3><p class="small">La tabla es reproducible con salvedades. Las diferencias son pequeñas, están localizadas y no cambian el signo de la lectura. No hay indicio de manipulación en los casos revisados.</p></div>
    <div class="panel"><h3>Qué no se puede concluir</h3><p class="small">No es una evaluación de acierto electoral, no mide intención de voto, no compara con el 29N y no convierte el CIS 3574 en una estimación. Es una evaluación de consistencia interna y reproducibilidad.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="panel"><p class="eyebrow">Método</p><h3>PDF oficial ↔ microdato, con la misma pregunta.</h3><p class="small">Se recalcula cada indicador con el fichero de microdatos, aplicando PESO y respetando la base publicada. Cuando la base oficial y la del microdato difieren, se declara la diferencia y no se fuerza la coincidencia. N.S./N.C. se mantienen en el denominador cuando la nota técnica lo hace.</p><p class="source-line">Límite: una evaluación de consistencia no sustituye una auditoría externa ni una evaluación electoral.</p></div>
</section>
</main>'''
    return layout("Evaluación metodológica CIS 3574", "Evaluación de consistencia del CIS 3574: comparación entre la tabla publicada y el recálculo con microdatos. No es una evaluación electoral.", body, "/evaluaciones/metodologica-cis-3574.html")


def evaluaciones_page() -> str:
    body = pagehero(
        "03 · Evaluaciones",
        "Una evaluación electoral. Una metodológica.",
        "La electoral compara la estimación del CIS 3411 con el escrutinio de 2023. La metodológica comprueba si una tabla del CIS 3574 se reproduce con sus microdatos. No se mezclan.",
        'Inicio <span>/</span> Evaluaciones',
    ) + '''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>1 evaluación electoral · 1 evaluación metodológica</strong><span>La evaluación electoral compara una estimación del CIS con el escrutinio de 2023. La metodológica comprueba reproducibilidad. Son cosas distintas.</span></div></div>
  <a class="doc-row" href="/evaluaciones/electoral-cis-3411-2023.html" style="border:1px solid var(--line)">
    <span><span class="doc-title">CIS 3411 · preelectoral 23J frente al resultado oficial</span><span class="doc-sub">PP y PSOE dentro de rango · Sumar +4,1 pp · VOX −1,8 pp · 7/11 rangos de escaños</span></span>
    <span class="doc-meta"><span class="badge ok">Electoral</span></span>
    <span class="doc-meta">CIS / Interior · 2023</span>
    <span class="doc-type">Ver ficha de la evaluación →</span>
  </a>
  <a class="doc-row" href="/evaluaciones/metodologica-cis-3574.html" style="border:1px solid var(--line)">
    <span><span class="doc-title">CIS 3574 · reproducibilidad PDF ↔ microdatos</span><span class="doc-sub">9 diferencias documentadas · ninguna invierte la lectura · no es evaluación electoral</span></span>
    <span class="doc-meta"><span class="badge ok">Metodológica</span></span>
    <span class="doc-meta">CIS / Sanidad · 2026</span>
    <span class="doc-type">Ver ficha de la evaluación →</span>
  </a>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Evaluación electoral</p><h2>Los cuatro prerrequisitos siguen pendientes.</h2></div><p class="lede">El 3586 no satisface el primero: está verificado como contexto, no como estudio electoral evaluable.</p></div>
  <ul class="prereq">
    <li><span class="num">01</span><span>Estudio electoral verificado para evaluación</span><span class="state">Pendiente</span></li>
    <li><span class="num">02</span><span>Resultado oficial normalizado</span><span class="state">Pendiente</span></li>
    <li><span class="num">03</span><span>Candidaturas normalizadas</span><span class="state">Pendiente</span></li>
    <li><span class="num">04</span><span>Tests de cálculo superados</span><span class="state">Pendiente</span></li>
  </ul>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Por qué no se usa el 3586</h3><p class="small">Su estado documental es <code>verified</code> (verificado), pero su estado de evaluación es <code>not_applicable</code> (no aplica). El módulo C2R es intención declarada, no una estimación electoral.</p></div>
    <div class="panel"><h3>Cuándo se activará</h3><p class="small">Cuando exista un estudio electoral verificado, resultado oficial, candidaturas normalizadas y los tests superen los cálculos. Entonces se publicará el expediente de evaluación.</p></div>
  </div>
</section>
</main>'''
    return layout("Evaluaciones", "Evaluaciones OEIP: 1 evaluación electoral del CIS 3411 en 2023 y 1 evaluación metodológica del CIS 3574.", body, "/evaluaciones.html")


def metodologia_page() -> str:
    body = pagehero("04 · Metodología", "Reproducible antes que convincente.", "Estados independientes, denominadores explícitos y ninguna nota global. Si no se puede verificar, no se publica.", 'Inicio <span>/</span> Metodología') + '''
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Estados</p><h2>Dos verificaciones distintas.</h2></div><p class="lede">Un documento puede estar verificado como contexto y no ser evaluable. Son estados separados.</p></div>
  <div class="tablewrap"><table class="data-table">
    <thead><tr><th>Estado</th><th>Qué significa</th></tr></thead>
    <tbody>
      <tr><td><span class="badge ok" data-state="verified" title="Estado documental: verificado">verificado</span></td><td>Comprobado contra la fuente primaria y sus hashes.</td></tr>
      <tr><td><span class="badge pending">provisional</span></td><td>Localizado, pendiente de comprobación documental.</td></tr>
      <tr><td><span class="badge blocked" data-state="rejected" title="Estado documental: rechazado">rechazado</span></td><td>Descartado por inconsistencia o falta de trazabilidad.</td></tr>
      <tr><td><span class="badge context">contexto</span></td><td>Documento útil para contexto, fuera de la evaluación electoral.</td></tr>
      <tr><td><span class="badge" data-state="not_applicable" title="No procede evaluación">no aplica</span></td><td>No procede evaluación: el estudio no es electoral o no cumple el uso.</td></tr>
    </tbody>
  </table></div>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Qué se calculará</h3><p class="small">Error firmado, error absoluto, MAE, sesgo, error ponderado y cobertura, solo cuando existan datos de evaluación verificados.</p></div>
    <div class="panel"><h3>Qué no se hará</h3><p class="small">No habrá una nota global del CIS. No se comparará intención directa con estimación como si fueran lo mismo. No se simularán escaños.</p></div>
  </div>
  <div class="note-box"><strong>Denominadores:</strong> voto válido, voto a candidaturas y censo no son intercambiables. Cada serie declara su base.</div>
</section>
<section class="page-section"><h2>Regla de publicación</h2><p class="lede">Si faltan datos, la web dirá «insuficiente» o «no disponible». No se rellenan huecos.</p></section>
<section class="page-section" id="correcciones">
  <div class="sectionhead"><div><p class="eyebrow">Correcciones y contacto</p><h2>Corregir también es publicar.</h2></div><p class="lede">Una corrección no se borra: se registra con fecha, página, valor anterior, valor nuevo y motivo. Si una cifra se mantiene, se explica la base y la ponderación.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Política</h3><ul class="small"><li>Se revisa la fuente primaria y se documenta el cambio.</li><li>No se elimina el rastro de la corrección.</li><li>No se cambia una cifra sin declarar la base anterior y la nueva.</li><li>Las correcciones se anotan en <a href="/cambios.html#correcciones">Cambios → Registro de correcciones</a>.</li></ul></div>
    <div class="panel"><h3>Contacto</h3><p class="small">Correo de recepción: <!--email_off--><a href="mailto:info@pruebapublica.com?subject=Corrección%20OEIP">info@pruebapublica.com</a><!--/email_off-->.<br>Asunto recomendado: <strong>«Corrección OEIP»</strong>.<br>Incluye la URL, el dato discutido y la fuente que lo respalda.</p><p class="small">Las correcciones recibidas se revisan y, si procede, se publican con el mismo criterio que el resto del expediente.</p></div>
  </div>
</section>
<section class="page-section" id="comparacion-temporal">
  <div class="sectionhead"><div><p class="eyebrow">Comparación temporal</p><h2>No toda variación es comparable.</h2></div><p class="lede">Antes de leer un cambio como tendencia, se comprueba que la fuente, la pregunta, el universo, la base y el modo sean equivalentes. Si no lo son, se etiqueta como contexto.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Condición</th><th>Qué se exige</th><th>Si no se cumple</th></tr></thead>
    <tbody>
      <tr><td>Fuente y pregunta</td><td>Mismo organismo y redacción equivalente de la pregunta.</td><td>No se presenta como serie; se describe por separado.</td></tr>
      <tr><td>Universo</td><td>Misma población objetivo y edad.</td><td>No se compara el porcentaje; solo el contexto.</td></tr>
      <tr><td>Base y ponderación</td><td>Denominador y pesos declarados y equivalentes.</td><td>Se declara la diferencia y no se calcula el delta.</td></tr>
      <tr><td>Modo y campo</td><td>Modo comparable y ventana temporal explícita.</td><td>Se marca como «no comparable» o «orientativo».</td></tr>
      <tr><td>Unidad temporal</td><td>Misma unidad: mes, trimestre, oleada o año.</td><td>No se mezcla una variación trimestral con una anual.</td></tr>
    </tbody>
  </table></div>
  <p class="source-line">Una diferencia entre dos encuestas distintas no es una serie. Una variación agregada no permite atribuir trayectorias individuales. La comparación de 2025–2026 del SP573 se etiqueta como derivada porque no hay una nueva ola propia.</p>
</section>
<section class="page-section" id="protocolo-29n">
  <h2>Protocolo de evaluación del 29N</h2>
  <p class="lede">Publicado antes de calcular. Si alguna regla cambia, se registra en Cambios y se explica el motivo.</p>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Regla</th><th>Definición</th></tr></thead><tbody>
    <tr><td><strong>Encuestas incluidas</strong></td><td>Estimaciones publicadas antes del <strong>23-nov-2026, 23:59</strong> y con trabajo de campo anterior al 29N. Se excluyen encuestas postelectorales y las que no declaran muestra, campo o método.</td></tr>
    <tr><td><strong>Una por casa / todas</strong></td><td>El titular usa la <strong>última estimación de cada casa</strong> antes del corte, con peso igual por casa. La sensibilidad usa todas las publicaciones y se muestra aparte; no se mezcla con el titular.</td></tr>
    <tr><td><strong>Base</strong></td><td>Voto válido. Blancos y nulos no se asignan a partidos; si se usa otra base, se declara y no se compara con la principal.</td></tr>
    <tr><td><strong>Partidos y “otros”</strong></td><td>Se calculan errores por partido con representación oficial. “Otros” se agrega para cobertura, pero no se puntúa como si fuera un partido comparable.</td></tr>
    <tr><td><strong>Cobertura</strong></td><td>Porcentaje del voto oficial representado por las candidaturas evaluadas: <code>Σ v_p(evaluados) / Σ v_p(oficial total)</code>.</td></tr>
    <tr><td><strong>Resultado oficial</strong></td><td>Escrutinio de la JEC/Interior normalizado por candidatura. Sin ese dato no hay evaluación; no se usan resultados provisionales como definitivos.</td></tr>
  </tbody></table></div>
  <p class="source-line">Este protocolo no convierte una encuesta en un resultado ni autoriza una atribución. El 29N se evalúa cuando estén disponibles el escrutinio oficial y las candidaturas normalizadas.</p>
</section>
<section class="page-section"><h2>Fórmulas de evaluación</h2><p class="lede">Se aplicarán cuando exista un estudio electoral verificado y un resultado oficial normalizado. La fórmula se publica antes de calcular para evitar ajustes posteriores.</p><div class="table-wrap"><table class="data-table"><thead><tr><th>Métrica</th><th>Fórmula</th><th>Uso</th></tr></thead><tbody><tr><td>Error firmado</td><td><code>e_i = estimación_i − oficial_i</code></td><td>Dirección del error por partido.</td></tr><tr><td>Error absoluto</td><td><code>|e_i|</code></td><td>Distancia sin signo.</td></tr><tr><td>MAE</td><td><code>(1/n) · Σ |e_i|</code></td><td>Error medio absoluto entre partidos.</td></tr><tr><td>Sesgo por partido</td><td><code>b_p = (1/S) · Σ_s e_{s,p}</code></td><td>Media del error firmado del partido p a través de S encuestas. No se calcula una media global entre partidos: si suman 100, tiende a cero por construcción.</td></tr><tr><td>Error ponderado</td><td><code>Σ v_p·|e_p| / Σ v_p</code></td><td>Pondera por voto oficial v_p. Se declara la base y si se excluye alguna candidatura.</td></tr><tr><td>Cobertura</td><td><code>Σ v_p(evaluados) / Σ v_p(oficial total)</code></td><td>Parte del voto oficial representada por las candidaturas incluidas.</td></tr></tbody></table></div><p class="source-line">No se publicará una nota global del CIS. Las métricas se presentan por partido, con base, pesos y exclusiones declarados.</p></section>
<section class="page-section"><h2>Autoría</h2><p class="lede">Dirección editorial, análisis y mantenimiento: <strong>Miguel Castillo</strong>. Las correcciones y la autoría se registran en <a href="/sobre.html">Sobre OEIP</a> y <a href="/cambios.html#correcciones">Cambios</a>.</p></section><section class="page-section"><h2>Series históricas</h2><p class="lede">La serie 2024–2026 sobre robots y paro se ha verificado en los resultados generales del CIS 3486 (P15), 3535 (P12) y 3586 (P12): mismo enunciado y misma categoría, aunque cambia el número de pregunta. La variante MT citada para 2024 no se mezcla con los resultados generales; si se incorpora, debe hacerse para los tres años.</p></section>
</main>'''
    return layout("Metodología", "Metodología OEIP: estados documentales independientes, denominadores explícitos y sin nota global.", body, "/metodologia.html")


def recientes_page() -> str:
    import json
    path = DATA / "processed" / "recientes.json"
    payload = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"updated": "", "eurobarometros": [], "cis": []}

    def items(rows: list[dict], kind: str) -> str:
        out = []
        for row in rows[:10]:
            meta = row.get("institucion", "") if kind == "eb" else f"Estudio {row.get('estudio', row.get('id', ''))}"
            out.append(
                f'<li class="recent-item"><time datetime="{esc(row.get("fecha", ""))}">{esc(row.get("fecha", ""))}</time>'
                f'<div><a href="{esc(row.get("url", ""))}" target="_blank" rel="noopener">{esc(row.get("titulo", ""))}</a>'
                f'<span class="recent-meta">{esc(row.get("tema", "Sin clasificar"))} · {esc(meta)}</span></div></li>'
            )
        return "".join(out)

    body = pagehero(
        "Actualidad · fuentes oficiales",
        "Últimos 10 Eurobarómetros y últimos 10 estudios CIS.",
        "Una lista rotatoria: se mantienen los diez más recientes de cada fuente. Cada entrada enlaza a la ficha oficial. Si una fuente no responde, se conserva la última lista buena y se registra el fallo.",
        'Inicio <span>/</span> Recientes',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Actualizado: <span id="recent-updated">{esc(payload.get("updated", "sin fecha"))}</span></strong><span>Rotación automática diaria. Esta página muestra 10 Eurobarómetros y 10 estudios del CIS; un nuevo registro desplaza al más antiguo.</span></div></div>
  <div class="recent-grid">
    <section class="panel"><p class="eyebrow">Eurobarómetro</p><h2>Últimos 10</h2><ol class="recent-list" id="eb-recent">{items(payload.get("eurobarometros", []), "eb")}</ol></section>
    <section class="panel"><p class="eyebrow">CIS</p><h2>Últimos 10</h2><ol class="recent-list" id="cis-recent">{items(payload.get("cis", []), "cis")}</ol></section>
  </div>
  <p class="source-line">Fuentes: <a href="https://europa.eu/eurobarometer/surveys/browse/all" target="_blank" rel="noopener">Eurobarómetro</a> y <a href="https://www.cis.es/estudios/catalogo?catalogo=estudio&amp;sort=createDateBDE-&amp;t=0" target="_blank" rel="noopener">catálogo del CIS</a>. Fecha, título y enlace son los de la fuente; el tema es una etiqueta de orientación, no una clasificación oficial. El catálogo del CIS es dinámico: el comprobador usa un lector de página y conserva la última lista válida si falla. Actualización diaria.</p>
  <p class="source-line"><a href="/data/v1/recientes.json" download>JSON de la lista</a> · <a href="/datos.html">Datos y método</a>.</p>
</section>
<script src="/assets/recientes.js" defer></script>
</main>'''
    return layout("Últimos Eurobarómetros y estudios CIS", "Lista rotatoria de los últimos 10 Eurobarómetros y los últimos 10 estudios del CIS, con fecha, tema y enlace oficial.", body, "/recientes.html", og_title="Últimos Eurobarómetros y estudios CIS · OEIP")


def datos_page() -> str:
    body = pagehero("05 · Datos y descargas", "Lo que se publica y lo que se conserva.", "Publico agregados reproducibles de los análisis y conservo fuera de la web los PDF, Excel y microdatos originales. Un CSV agregado no es un microdato: no contiene filas individuales.", 'Inicio <span>/</span> Datos y descargas') + '''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Descarga pública · ocho expedientes · siete datasets</strong><span>Los CSV y JSON contienen agregados que sostienen las tablas y los gráficos. No contienen respuestas individuales ni identificadores.</span></div></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Recurso</th><th>Contenido</th><th>Formato</th><th>Acceso</th></tr></thead>
    <tbody>
      <tr><td><strong>Índice de datos</strong><br><span class="badge ok">v1</span></td><td>Metadatos de los ocho estudios, enlaces, estados y hashes.</td><td><a href="/data/v1/estudios.json">JSON</a> · <a href="/data/v1/manifest.json">Manifest</a></td><td>Público</td></tr>
      <tr><td><strong>Diccionario de variables</strong><br><span class="badge ok">v1</span></td><td>Columnas de los CSV, unidades y ponderación.</td><td><a href="/data/v1/diccionario.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>Release 0.4.0</strong><br><span class="badge ok">recuperable</span></td><td>Copia congelada de los datos v1 y su manifiesto.</td><td><a href="/data/releases/0.4.0/estudios.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>Vivienda 2026 · agregados</strong><br><span class="badge ok">publicado</span></td><td>IPV, tipos de vivienda, CCAA, renta de los hogares y coste salarial.</td><td><a href="/data/v1/vivienda-2026-agregados.csv" download>CSV</a> · <a href="/data/v1/vivienda-2026.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>CIS 3574 · agregados</strong><br><span class="badge ok">publicado</span></td><td>Valoración, esperas, acceso, especializada, público/privado, IA y CCAA; base y ponderación por fila.</td><td><a href="/data/v1/cis-3574-agregados.csv" download>CSV</a> · <a href="/data/v1/cis-3574.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>TIC 2026 + CIS 3586 · agregados</strong><br><span class="badge ok">publicado</span></td><td>Uso de IA, edad, estudios, habilidades y expectativas sobre robots.</td><td><a href="/data/v1/ine-tic-2026-agregados.csv" download>CSV</a> · <a href="/data/v1/tic-2026.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>EPA 3T 2026 · agregados</strong><br><span class="badge ok">publicado</span></td><td>Ocupación, paro, actividad, sectores, hogares y tasas por CCAA.</td><td><a href="/data/v1/ine-epa-3t-2026-agregados.csv" download>CSV</a> · <a href="/data/v1/epa-3t-2026.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>Eurobarómetro SP573 · agregados</strong><br><span class="badge ok">publicado</span></td><td>Percepción, afectación personal, experiencia reciente e instituciones en España y UE-27; base y pregunta por fila.</td><td><a href="/data/v1/eurobarometer-573-2026.csv" download>CSV</a> · <a href="/data/v1/eurobarometer-573.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>Eurobarómetro SP573 · contraste</strong><br><span class="badge ok">publicado</span></td><td>30/30 filas cotejadas con factsheet y anexo; una incidencia corregida en QC8.</td><td><a href="/data/v1/sp573-validacion-externa.csv" download>CSV</a></td><td>Público</td></tr>
      <tr><td><strong>CIS 3563 · agregados</strong><br><span class="badge ok">publicado</span></td><td>Desinformación y humor: actitudes, efectos, riesgos, reenvío y partidos; base y ponderación por fila.</td><td><a href="/data/v1/cis-3563-agregados.csv" download>CSV</a> · <a href="/data/v1/cis-3563.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>Eurostat · seguridad TIC</strong><br><span class="badge ok">publicado</span></td><td>Empresas de 10+ empleados: medidas (encuesta 2024) e incidentes (encuesta 2024, año 2023), España y UE-27.</td><td><a href="/data/v1/eurostat-ict-security-2024.csv" download>CSV</a> · <a href="/data/v1/eurostat-ict-security-2024.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>Lista de recientes</strong><br><span class="badge ok">actualización diaria</span></td><td>Últimos 10 Eurobarómetros y 10 estudios del CIS, con fecha, tema y enlace.</td><td><a href="/recientes.html">Página</a> · <a href="/data/v1/recientes.json">JSON</a></td><td>Público</td></tr>
      <tr><td><strong>CIS 3586 · contexto</strong><br><span class="badge context">sin dataset</span></td><td>Resultados analizados en el expediente; no se publica como CSV mientras no se cierre su ficha de datos.</td><td>—</td><td>Expediente</td></tr>
      <tr><td><strong>Originales y microdatos</strong><br><span class="badge blocked">no servidos</span></td><td>PDF, Excel, ZIP y microdatos de CIS/Sanidad.</td><td>—</td><td>Fuente oficial / archivo interno</td></tr>
    </tbody>
  </table></div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Cómo leer el CSV</p><h2>Una fila, un resultado y su base.</h2></div><p class="lede">Cada fila declara pregunta, indicador, categoría, valor, unidad, base, ponderación y procedencia. Los agregados de vivienda y las estimaciones autonómicas llevan su fuente y su base.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Qué incluye</h3><p class="small">Agregados de siete datasets: vivienda, CIS 3574, TIC 2026 + CIS 3586, EPA 3T 2026, Eurobarómetro SP573, CIS 3563 y Eurostat de seguridad TIC. El CIS 3586 se documenta como contexto sin CSV propio. Las bases se declaran en cada fila.</p></div>
    <div class="panel"><h3>Qué no incluye</h3><p class="small">Microdatos, respuestas individuales, identificadores, PDF, Excel ni el ZIP original. Tampoco incluye una estimación electoral: el 3574 es una encuesta sanitaria.</p></div>
  </div>
  <p class="source-line">Fuente: CIS 3574, Barómetro Sanitario 2026 (2.ª oleada), y nota técnica del Ministerio de Sanidad. Elaboración: OEIP. Licencia de los análisis y visualizaciones propias: CC BY 4.0; datos de terceros según su fuente.</p>
  <p class="source-line">Los JSON de <code>/data/v1/</code> son estáticos y versionados; no hay API de datos ni de evaluación. El formulario de aviso usa un endpoint propio y no sirve datos electorales.</p>
</section>
<section class="page-section" id="citar">
  <div class="sectionhead"><div><p class="eyebrow">Cómo citar</p><h2>Versión, DOI y alcance.</h2></div><p class="lede">Cita la versión y la página concreta. El DOI de concepto apunta a la última versión; el DOI de versión fija esta release.</p></div>
  <div class="note-box"><strong>OEIP v0.5.0 (2026).</strong> Castillo, M. <em>Observatorio de Encuestas, Indicadores y Estadísticas Públicas</em>. https://oeip.pruebapublica.com · DOI de concepto: <a href="https://doi.org/10.5281/zenodo.25003070" target="_blank" rel="noopener">10.5281/zenodo.25003070</a> · DOI de versión 0.4.0: <a href="https://doi.org/10.5281/zenodo.25003072" target="_blank" rel="noopener">10.5281/zenodo.25003072</a>. Para un análisis concreto, cita su URL y la fuente original.</div>
</section>
<section class="page-section">
  <div class="note-box"><strong>Verificar un hash.</strong> Descarga el documento desde la fuente oficial enlazada en la ficha, ejecuta <code>sha256sum archivo.pdf</code> y compara el resultado con el SHA-256 publicado. Los originales no se alojan en OEIP: si la fuente cambia, el hash no coincidirá. La comprobación es reproducible, pero no sustituye una auditoría externa.</div>
</section>
<section class="page-section">
  <div class="note-box"><strong>Regla:</strong> los documentos originales se conservan fuera del directorio público. La web solo sirve resultados agregados y recursos de visualización; los microdatos no se redistribuyen.</div>
</section>
</main>'''
    dataset = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": "OEIP · datos agregados",
        "description": "Agregados publicados por el Observatorio de Encuestas, Indicadores y Estadísticas Públicas: vivienda, CIS 3574, TIC 2026, EPA 3T 2026, Eurobarómetro SP573, CIS 3563 y Eurostat de seguridad TIC.",
        "url": "https://oeip.pruebapublica.com/datos.html",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "creator": {"@type": "Person", "name": "Miguel Castillo"},
        "isPartOf": {"@type": "WebSite", "name": "OEIP", "url": "https://oeip.pruebapublica.com"},
        "distribution": [
            {"@type": "DataDownload", "name": name, "contentUrl": "https://oeip.pruebapublica.com" + path, "encodingFormat": "text/csv"}
            for name, path in [
                ("Vivienda 2026", "/data/v1/vivienda-2026-agregados.csv"),
                ("CIS 3574", "/data/v1/cis-3574-agregados.csv"),
                ("TIC 2026 + CIS 3586", "/data/v1/ine-tic-2026-agregados.csv"),
                ("EPA 3T 2026", "/data/v1/ine-epa-3t-2026-agregados.csv"),
                ("Eurobarómetro SP573", "/data/v1/eurobarometer-573-2026.csv"),
                ("CIS 3563", "/data/v1/cis-3563-agregados.csv"),
                ("Eurostat seguridad TIC 2024", "/data/v1/eurostat-ict-security-2024.csv"),
            ]
        ],
    }
    schema = '<script type="application/ld+json">' + json.dumps(dataset, ensure_ascii=False, separators=(",", ":")) + '</script>'
    body = body.replace("</main>", schema + "</main>")
    return layout("Datos y descargas", "Datos agregados de OEIP: vivienda, CIS 3574 y bases; sin microdatos ni documentos originales servidos.", body, "/datos.html")


def tarjetas_page() -> str:
    cards = [
        ("oeip.png", "OEIP · análisis", "Portada del observatorio: ocho expedientes, evaluaciones y datos verificables.", "/estudios.html", "Elaboración OEIP · CC BY 4.0"),
        ("vivienda-2026.png", "Vivienda 2026", "IPV 11,9 % anual; segunda mano 12,1 %. Precios, renta y presión territorial.", "/estudios/vivienda-2026.html", "INE IPV 3T 2026 · ECV 2025 · ETCL"),
        ("cis-3574.png", "CIS 3574 · sanidad", "Valoración, listas de espera, acceso y IA con 2.644 entrevistas.", "/estudios/cis-3574.html", "CIS 3574 · campo 21–24 jul 2026"),
        ("cis-3586.png", "CIS 3586 · contexto", "Confianza, empleo y tecnología en una muestra de 8.044 personas.", "/estudios/cis-3586.html", "CIS 3586 · campo 30 oct–11 nov 2026"),
        ("tic-2026.png", "TIC 2026 · IA", "El 54,8 % usa IA generativa; el CIS mide expectativas sobre robots y empleo.", "/estudios/tic-ia-2026.html", "INE TIC-H 2026 · CIS 3586"),
        ("epa-3t-2026.png", "EPA 3T 2026", "Más empleo y más paro: la ocupación crece, pero la entrada al mercado también.", "/estudios/epa-3t-2026.html", "INE EPA 3T 2026 · 27 oct 2026"),
        ("eurobarometer-573.png", "Eurobarómetro SP573", "92 % de percepción, 53 % de afectación personal y 4 % de experiencia reciente. No se suman.", "/estudios/eurobarometer-573.html", "Comisión Europea · SP573 feb–mar 2026"),
    ]
    cards_html = "".join(
        f'<article class="share-card"><a class="share-card-main" href="{page}"><img src="/assets/og/{esc(img)}" alt="{esc(title)} · tarjeta OEIP" width="1200" height="630" loading="lazy"><h3>{esc(title)}</h3><p class="small">{esc(desc)}</p><p class="source-line">{esc(source)}</p></a><p class="share-actions"><a class="btn ghost" href="/assets/og/{esc(img)}" download>Descargar PNG</a> <a class="btn ghost" href="{page}">Ver análisis</a></p></article>'
        for img, title, desc, page, source in cards
    )
    body = pagehero(
        "Tarjetas para compartir",
        "Siete piezas de 1200 × 630, listas para redes y prensa.",
        "Cada tarjeta lleva título, dato principal y fuente. No son un gráfico interactivo ni un informe: son una puerta de entrada al análisis completo, donde están la base, el método y los límites.",
        'Inicio <span>/</span> Tarjetas para compartir',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Uso libre con atribución</strong><span>Análisis y visualizaciones propias: CC BY 4.0. Datos de terceros: se cita la fuente de cada tarjeta. No separar la cifra de su fuente y su periodo.</span></div></div>
  <div class="link-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:20px">{cards_html}</div>
  <div class="note-box" style="margin-top:20px"><strong>Cómo citar una tarjeta.</strong> Castillo, M. (2026). «[título]». OEIP. https://oeip.pruebapublica.com · Licencia CC BY 4.0. Si se recorta o se añade texto, dilo; no se debe presentar una tarjeta como si fuera el análisis completo.</div>
</section>
</main>'''
    return layout("Tarjetas para compartir", "Siete tarjetas PNG 1200×630 de los análisis OEIP, clicables, con fuente y licencia CC BY 4.0.", body, "/tarjetas.html")


def cambios_page() -> str:
    body = pagehero("06 · Registro de cambios", "Lo que cambia y por qué.", "Historial editorial y registro de correcciones. Cada cambio relevante lleva fecha, página, valor anterior, valor nuevo y motivo.", 'Inicio <span>/</span> Cambios') + f'''
<div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Versión actual: v{VERSION} · publicada 2026-12-19</strong><span>Página generada el {BUILD_STAMP}. Los cambios de la versión 0.5.0 están fechados el 19 de diciembre de 2026; las correcciones anteriores conservan su fecha original.</span></div></div>
<section class="page-section" id="correcciones">
  <div class="sectionhead"><div><p class="eyebrow">Registro de correcciones</p><h2>Lo que se corrigió y por qué.</h2></div><p class="lede">Una entrada por corrección. Cuando se mantiene una cifra distinta de la fuente, se declara la base y la ponderación usadas.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Fecha</th><th>Página</th><th>Antes</th><th>Ahora</th><th>Motivo</th></tr></thead>
    <tbody>
      <tr><td>2026-12-09</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>28,7 % sin ponderar; “supera los 140 días”; bases 482/567 en la tabla</td><td>29,3 % ponderado; 139,58 días; 484/512 de la nota técnica y 482/567 del recálculo, declarados</td><td>El 28,7 % era el recuento sin ponderar. Se separan base oficial y microdato para que la cifra sea reproducible.</td></tr>
      <tr><td>2026-12-09</td><td><a href="/estudios/vivienda-2026.html">Vivienda 2026</a></td><td>“desigualdad territorial”; “El mapa no es plano”; “Presión alta/media” sin cortes</td><td>“presión territorial”; “El territorio no es plano”; alta ≥ 9 pp, media 6–8,9 pp, menor &lt; 6 pp</td><td>El análisis mide presión de precios, no acceso, y el gráfico no es un mapa. Se declaran los umbrales descriptivos.</td></tr>
      <tr><td>2026-12-09</td><td><a href="/">Portada</a></td><td>“Evaluación electoral 1” junto a “Bloqueadas”</td><td>“Evaluación 2023 · CIS 3411”; “1 de 2023 · 29N pendiente”</td><td>La evaluación publicada es de 2023; el 29N sigue en 0. Se evita la lectura de que ya hay evaluación del 29N.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>79,3 % de valoración positiva del especialista</td><td>78,5 %</td><td>Se publica la nota técnica de Sanidad (base 1.138). El recálculo del microdato da 79,3 % sobre 1.180; la diferencia es de base y tratamiento de categorías. Queda documentada en la ficha.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>82,0 % de valoración positiva de primaria</td><td>82,1 %</td><td>La nota técnica publica 82,1 %; el microdato coincide al redondear.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>21,5 % atendido el mismo día o el siguiente</td><td>21,0 %</td><td>Se usa la nota técnica. El recálculo del microdato da 21,5 % por diferencia de base; queda anotado.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>73,7 % sin cita antes; 4,8 % cita no conveniente</td><td>72,0 %; 4,7 %</td><td>Se publica la nota técnica. El recálculo del microdato da 73,7 % y 4,8 %; la base difiere.</td></tr>
      <tr><td>2026-12-08</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>Base P5C aparentemente confundida con la de P5F</td><td>Base P5C = 2.020 (oficial); 1.417/1.462 son solo los días válidos para la media</td><td>La tabulación oficial de P5C declara N=2.020; no es la base de usuarios de primaria. Se aclara en la ficha y en el CSV.</td></tr>
      <tr><td>2026-12-08</td><td><a href="/estudios/tic-ia-2026.html">TIC + CIS 3586</a></td><td>Expectativa de paro por robots: 58,2 % como foto aislada</td><td>Serie 2024–2026: 52,4 / 55,1 / 58,2 %</td><td>Verificada en los PDF del CIS 3486 (P15), 3535 (P12) y 3586 (P12); misma redacción, numeración distinta. La variante MT citada da 52,2 % en 2024; no se ha localizado la misma variante para 2025/2026, así que la serie usa los resultados generales del CIS: 52,4 / 55,1 / 58,2 %.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>“Totalmente incómodo” con IA: 45,2 / 31,2 / 27,6 / 39,0 %</td><td>44,9 / 30,4 / 27,1 / 38,2 %</td><td>Se usan 2.644 entrevistas con N.S./N.C. en el denominador, como la nota técnica. Las medias siguen calculadas sobre respuestas válidas (2.571–2.626).</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>“Comodidad con IA” como etiqueta de P23_1</td><td>“Hablar con una IA”</td><td>P23_1 mide una situación concreta, no una comodidad general con la IA.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>Sin titular sobre la espera del especialista</td><td>72,7 % considera poco o nada aceptable la espera del especialista</td><td>Se añade el dato de P14_01 con base 2.644 y nota técnica.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>Ficha sin hashes, enlace, universo, modo ni error</td><td>Ficha con seis SHA-256, enlaces al CIS, universo, CATI, campo y error ±1,9 %</td><td>La ficha técnica y la trazabilidad documental son el prerrequisito de “verified”.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>Media de espera 141,25 días; 20,7 % &gt;6 meses; 31,4 % en seguimiento</td><td>139,58 días; 19,9 %; 30,8 %</td><td>Se publica la nota técnica; el recálculo del microdato figura en la ficha cuando difiere.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/estudios/cis-3574.html">CIS 3574</a></td><td>Ceuta y Melilla sin margen explícito</td><td>No concluyente; ±18 pp aproximados</td><td>n=32 y n=30. Murcia (n=117) lleva aviso de ±9 pp. No se rankean.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/datos.html">Datos y descargas</a></td><td>3574 sin descarga</td><td>CSV agregado de 93 filas</td><td>Se publican agregados, no microdatos ni originales.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/">Portada</a></td><td>Un único estudio visible en una copia antigua</td><td>2 análisis publicados y 2 expedientes enlazados</td><td>La copia revisada estaba desactualizada; se comprueba la portada publicada.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/cambios.html">Cambios</a></td><td>Detalles internos de infraestructura</td><td>Sin detalles internos</td><td>El lector necesita alcance editorial, no la implementación del servidor.</td></tr>
      <tr><td>2026-12-07</td><td><a href="/metodologia.html#correcciones">Metodología</a></td><td>Sin política de correcciones ni contacto</td><td>Sección “Correcciones y contacto”</td><td>Se fija el procedimiento y un buzón de recepción.</td></tr>
    </tbody>
  </table></div>
  <p class="source-line">Este registro es acumulativo. Una corrección no elimina la entrada anterior; si una cifra se mantiene, se documenta su base y su ponderación.</p>
</section>
<section class="page-section">
  <div class="changelog">
    <div class="change"><time>2026-12-19</time><div><b>v0.5.0 · CIS 3587: vivienda y empleo</b><p>Nuevo expediente con la agenda percibida del Barómetro de noviembre de 2026 y su contraste agregado con IPV/ECV/ETCL y EPA 3T 2026. Sin microdatos ni cruces individuales; sin lectura electoral.</p></div></div>
    <div class="change"><time>2026-12-09</time><div><b>Contador de evaluaciones aclarado</b><p>La portada distingue la evaluación electoral de 2023 (CIS 3411), la evaluación metodológica y el 29N. El 29N sigue en 0; no hay una evaluación electoral del 29N.</p></div></div>
    <div class="change"><time>2026-12-09</time><div><b>CIS 3574 · bases y ponderación</b><p>Se publica el total ponderado de la barrera de acceso (29,3 %, no el 28,7 % sin ponderar). Se declaran las bases de espera 484/512 de la nota técnica frente a 482/567 del microdato, y se sustituye “supera los 140 días” por 139,58 días. También se corrigen “mayoría relativa”, “familiaridad” y la lectura de P5A como confianza.</p></div></div>
    <div class="change"><time>2026-12-09</time><div><b>Vivienda · presión, no desigualdad de acceso</b><p>El título y la sección territorial pasan a “presión territorial” y “El territorio no es plano”. Se fijan los cortes de lectura: alta ≥ 9 pp; media 6–8,9 pp; comparativamente menor &lt; 6 pp.</p></div></div>
    <div class="change"><time>2026-12-09</time><div><b>RSS, cita y verificación de hashes</b><p>RSS visible en el pie; bloque “Cómo citar” con DOI de concepto y de versión; instrucciones para comprobar un SHA-256 con el documento oficial. La evaluación del 29N publica su criterio de salida, sin fecha comprometida.</p></div></div>
    <div class="change"><time>2026-12-09</time><div><b>Primera evaluación electoral · CIS 3411 / 23J</b><p>Comparación entre la estimación de voto del CIS y el resultado oficial de 2023. PP y PSOE dentro de rango; Sumar +4,1 pp; VOX −1,8 pp. Es una evaluación electoral real, no una estimación propia.</p></div></div>
    <div class="change"><time>2026-12-09</time><div><b>Evaluación metodológica CIS 3574</b><p>Nueva evaluación de consistencia entre la tabla publicada y el recálculo con microdatos. Nueve diferencias documentadas, ninguna invierte la lectura. Es una evaluación metodológica, no electoral: el contador del 29N sigue en 0, mientras que la evaluación electoral de 2023 ya está publicada.</p></div></div>
    <div class="change"><time>2026-12-08</time><div><b>v0.4.0 · Vivienda 2026</b><p>Nuevo análisis con el IPV del 3T 2026, vivienda nueva y usada, diferencias territoriales y comparación con la renta de los hogares y el coste salarial. No se mezcla con el alquiler ni se inventa una tasa de esfuerzo. Se añade aviso legal y política de privacidad.</p></div></div>
    <div class="change"><time>2026-12-08</time><div><b>Ajustes de interpretación</b><p>Se sustituyen lecturas que excedían los datos: seguro privado como posible estrategia sin motivación medida; experiencia declarada frente a capacidad objetiva; identidad aritmética de EPA sin trayectorias individuales; y uso de IA frente a brechas de habilidades, no confianza.</p></div></div>
    <div class="change"><time>2026-12-08</time><div><b>Datos v1 · JSON estático</b><p>Índice de estudios y datasets agregados en <code>/data/v1/</code>, con manifiesto de hashes. Sin API ni microdatos.</p></div></div>
    <div class="change"><time>2026-12-08</time><div><b>TIC 2026 + CIS 3586 · IA, uso y expectativas</b><p>Nuevo expediente que contrasta el uso declarado de IA generativa del INE con las expectativas sobre robots y empleo del CIS 3586. Comparación agregada, sin cruce individual.</p></div></div>
    <div class="change"><time>2026-12-08</time><div><b>EPA 3T 2026 · empleo y paro</b><p>Nuevo expediente con ocupación, paro, actividad, sectores, contratos, hogares y tasas por comunidad. Es una encuesta, no un registro administrativo.</p></div></div>
    <div class="change"><time>2026-12-07</time><div><b>Glosario y canal de correcciones</b><p>Se añade el Glosario, la política de correcciones y el contacto info@pruebapublica.com; se enlazan desde la navegación, el pie, Sobre y Metodología.</p></div></div>
    <div class="change"><time>2026-12-07</time><div><b>CIS 3574 · corrección de detalle y ficha técnica</b><p>Se añaden ficha técnica, hashes, enlace a la fuente, bases y avisos de submuestras pequeñas. Se ajustan las cifras de especialista e IA al criterio de la nota técnica y se identifica P23_1 como “hablar con una IA”. El CSV agregado queda disponible.</p></div></div>
    <div class="change"><time>2026-12-07</time><div><b>CIS 3574 · valores corregidos</b><p>P7E 79,3 → 78,5 %; P5F 82,0 → 82,1 %; mismo/siguiente 21,5 → 21,0 %; sin cita 73,7 → 72,0 % y cita no conveniente 4,8 → 4,7 %; IA 45,2/31,2/27,6/39,0 → 44,9/30,4/27,1/38,2 %; P23_1 “comodidad con IA” → “hablar con una IA”. Detalle en la tabla de correcciones.</p></div></div>
    <div class="change"><time>2026-12-07</time><div><b>CIS 3574 · análisis de salud pública</b><p>Expediente con tablas y gráficos calculados desde los microdatos MD3574; valoración, listas de espera, acceso, especializada, público/privado e IA.</p></div></div>
    <div class="change"><time>2026-12-08</time><div><b>v0.3.0 · datos v1, TIC y EPA</b><p>Datos v1 con CSV, JSON y diccionario; expedientes TIC 2026 + CIS 3586 y EPA 3T 2026. Metodología: el sesgo pasa de media entre candidaturas a media por partido entre encuestas; el error ponderado usa voto oficial y se define la cobertura.</p></div></div>
    <div class="change"><time>2026-12-07</time><div><b>v0.2.1 · estructura editorial y expediente 3586</b><p>Estructura editorial, ficha documental del CIS 3586, estados documental/evaluación separados, trazabilidad de PDF/Excel y bloqueo explícito de evaluaciones.</p></div></div>
    <div class="change"><time>2026-12-07</time><div><b>v0.1.1 · base técnica del proyecto</b><p>Primera estructura editorial, validaciones y shell estática. Sin datos electorales.</p></div></div>
    <div class="change"><time>2026-12-07</time><div><b>v0.1.0 · checkpoint inicial</b><p>Inventario, metodología, tests y shell local. Sin evaluación.</p></div></div>
  </div>
</section>
<section class="page-section"><p class="source-line">Este registro no es un blog ni una promesa de calendario. Cada cambio relevante se documenta con su fecha y alcance.</p></section>
</main>'''
    return layout("Registro de cambios", "Cambios editoriales y registro de correcciones de OEIP: valores anteriores, nuevos y motivo.", body, "/cambios.html")




def sobre_page() -> str:
    body = pagehero("Sobre OEIP", "Un observatorio pequeño, con método explícito.", "OEIP analiza encuestas, estadísticas e indicadores públicos. Publica resultados propios, documentación de fuentes, metodología y limitaciones; no convierte una encuesta en un pronóstico.", 'Inicio <span>/</span> Sobre OEIP') + """
<section class="page-section">
  <div class="two-col">
    <div class="panel dark"><p class="eyebrow" style="color:var(--amber-2)">Qué es</p><h3>Un observatorio, no una terminal de titulares.</h3><p class="small">OEIP es un proyecto independiente de Prueba Pública. Su unidad de trabajo es el expediente: una fuente primaria, una base declarada, un cálculo reproducible y una lectura que no excede los datos.</p></div>
    <div class="panel"><p class="eyebrow">Qué publica</p><h3>Análisis y agregados verificables.</h3><p class="small">Estudios documentados, tablas y visualizaciones propias, metodología, bases y ponderaciones. Los microdatos y documentos originales se conservan fuera de la web pública.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Reglas de trabajo</p><h2>Primero el dato. Después la lectura.</h2></div><p class="lede">La independencia no consiste en no tener opinión: consiste en separar lo que se mide de lo que se interpreta.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Principio</th><th>Qué significa en la práctica</th></tr></thead>
    <tbody>
      <tr><td><strong>Fuente primaria</strong></td><td>Se enlaza el CIS, Sanidad, INE u organismo correspondiente; no se sustituye por una noticia de terceros.</td></tr>
      <tr><td><strong>Trazabilidad</strong></td><td>Los originales se conservan con URL, fecha, tamaño y SHA-256; la ficha técnica declara universo, campo, muestra, modo y error.</td></tr>
      <tr><td><strong>Base explícita</strong></td><td>Cada resultado indica pregunta, base, ponderación y procedencia. No se comparan denominadores distintos como si fueran iguales.</td></tr>
      <tr><td><strong>Límites</strong></td><td>Una encuesta transversal no se convierte en serie; una submuestra pequeña no se convierte en ranking; una asociación no se convierte en causalidad.</td></tr>
    </tbody>
  </table></div>
</section>
<section class="page-section" id="quien">
  <div class="sectionhead"><div><p class="eyebrow">Autoría y correcciones</p><h2>Quién está detrás.</h2></div><p class="lede">Una persona, varios proyectos y una misma regla: enseñar la fuente antes que la conclusión.</p></div>
  <div class="panel"><p class="small">Detrás de OEIP está <strong>M. Castillo (Miguel Castillo)</strong>, desarrollador indie que construye en <a href="https://www.pruebapublica.com" target="_blank" rel="noopener">pruebapublica.com</a> herramientas y publicaciones para mirar lo público con los datos delante. En ese mismo espacio conviven <a href="https://analisis.pruebapublica.com" target="_blank" rel="noopener">Análisis</a>, sobre geopolítica, poder y seguridad; <a href="https://politicus.pruebapublica.com" target="_blank" rel="noopener">Politicus</a>, un índice de proyectos de observación política; y <a href="https://zonagris.pruebapublica.com" target="_blank" rel="noopener">Atlas Zona Gris</a>, que documenta incidentes en infraestructuras críticas sin atribuir autorías. Son proyectos distintos con una misma idea: enseñar las fuentes, declarar los límites y dejar que cada lector pueda comprobar. En OEIP asume la dirección editorial, el análisis y el mantenimiento, y responde también de los errores.</p></div>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Independencia y financiación</h3><p class="small">Sin publicidad, sin afiliación partidista y sin encargos que condicionen el resultado. El apoyo en Ko-fi es opcional y no da acceso a decisiones editoriales ni a resultados antes de su publicación.</p></div>
    <div class="panel"><h3>Correcciones y contacto</h3><p class="small">Las correcciones se registran en <a href="/cambios.html#correcciones">Cambios</a>, siguen la <a href="/metodologia.html#correcciones">política de correcciones</a> y pueden enviarse a <!--email_off--><a href="mailto:info@pruebapublica.com?subject=Corrección%20OEIP">info@pruebapublica.com</a><!--/email_off-->.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Licencia</h3><p class="small">Código: <a href="https://www.gnu.org/licenses/agpl-3.0.html" target="_blank" rel="noopener">AGPL-3.0</a>. Análisis y visualizaciones propias: <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>, con atribución. Datos de terceros: licencia y condiciones de su fuente.</p></div>
    <div class="panel"><h3>Qué no es OEIP</h3><p class="small">No es una nota global del CIS, no atribuye fraude ni intención, no convierte encuestas en escaños y no publica una evaluación electoral sin estudio, resultado y candidaturas verificados.</p></div>
  </div>
  <p class="source-line">OEIP · Observatorio de Encuestas e Indicadores Públicos · Proyecto independiente de Prueba Pública.</p>
</section>
</main>"""
    return layout("Sobre OEIP", "Qué es OEIP, cómo trabaja, quién lo firma, cómo se financia y bajo qué licencia publica análisis y datos agregados.", body, "/sobre.html")


def fichas_page() -> str:
    rows = [
        ("Vivienda 2026", "/estudios/vivienda-2026.html", "Estadística / índice", "Vivienda en España (no encuesta de personas)", "No aplica", "3T 2026 · ECV 2025 · ETCL 2025", "No aplica", "No aplica", "No aplica", "No aplica", "INE"),
        ("Confianza, seguridad y desinformación", "/estudios/confianza-seguridad.html", "Encuesta + estadística de empresas", "Población 18+ / empresas 10+", "3.493 realizadas (CIS) / —", "4–19 may 2026 / encuesta 2024", "CATI / encuesta", "±1,7 % (CIS) / no consta", "PESO / diseño Eurostat", "No consta", "CIS / Eurostat"),
        ("CIS 3587", "/estudios/cis-3587.html", "Barómetro / encuesta transversal", "18 años y más", "8.034 realizadas", "10–17 nov 2026", "CATI", "±1,1 % (95,5 %, p=q, MAS)", "PESO", "No consta en la ficha", "CIS"),
        ("CIS 3586", "/estudios/cis-3586.html", "Encuesta transversal", "18 años y más", "8.044 realizadas · 8.000 diseñadas", "30 oct–11 nov 2026", "CATI", "±1,1 % (95,5 %, p=q, MAS)", "PESO / PESOCCAA", "No consta en la ficha", "CIS"),
        ("CIS 3574", "/estudios/cis-3574.html", "Encuesta transversal", "18 años y más residentes", "2.644 · 2.600 diseñadas", "21–24 jul 2026", "CATI", "±1,9 %", "PESO / PESOCCAA", "No consta en la ficha", "CIS / Sanidad"),
        ("TIC 2026 + CIS 3586", "/estudios/tic-ia-2026.html", "Encuesta", "16–74 años", "26.858 viviendas teóricas", "2026", "Telefónica e Internet", "No consta", "Ponderación INE", "No consta", "INE / CIS"),
        ("EPA 3T 2026", "/estudios/epa-3t-2026.html", "Encuesta de hogares", "16 años y más en viviendas familiares", "≈49.000 viviendas · ≈117.500 personas", "3T 2026", "No consta en la nota", "No oficial para la tasa; CV parados 1,77 % · activos 0,24 %", "Diseño EPA", "No consta", "INE"),
        ("Eurobarómetro SP573", "/estudios/eurobarometer-573.html", "Encuesta de opinión", "15 años y más; UE-27", "26.494 UE-27 · 1.017 España", "5 feb–1 mar 2026", "Presencial; CAVI en algunos países", "No consta en esta ficha", "Peso UE-27", "No consta en la ficha", "Comisión Europea"),
    ]
    body = pagehero(
        "Ficha técnica comparada",
        "Qué se mide, con qué muestra y qué no consta.",
        "Una misma tabla para los ocho análisis. «No consta» significa que el dato no aparece en la documentación consultada: no se inventa ni se deduce.",
        'Inicio <span>/</span> Fichas técnicas',
    ) + f'''
<section class="page-section">
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Estudio</th><th>Tipo</th><th>Universo</th><th>Muestra</th><th>Campo</th><th>Modo</th><th>Error</th><th>Ponderación</th><th>No respuesta</th><th>Fuente</th></tr></thead>
    <tbody>
      {''.join(f'<tr><td><a href="{href}">{esc(name)}</a></td><td>{esc(kind)}</td><td>{esc(universe)}</td><td>{esc(sample)}</td><td>{esc(field)}</td><td>{esc(mode)}</td><td>{esc(error)}</td><td>{esc(weight)}</td><td>{esc(nr)}</td><td>{esc(source)}</td></tr>' for name, href, kind, universe, sample, field, mode, error, weight, nr, source in rows)}
    </tbody>
  </table></div>
  <p class="source-line">Los datos de esta tabla se han tomado de las fichas técnicas y notas de cada organismo. Los originales no se redistribuyen en la web; cada ficha enlaza la fuente oficial y conserva su hash en los metadatos internos. No se comparan tamaños muestrales de encuestas de personas, encuestas de hogares e índices como si midieran lo mismo.</p>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Para qué sirve</h3><p class="small">Comparar universos, muestras, campo, modo y error antes de leer una cifra. Un porcentaje sin base no es un hallazgo.</p></div>
    <div class="panel"><h3>Qué no es</h3><p class="small">No es una evaluación electoral. Un estudio puede estar documentado y no ser evaluable; la evaluación exige resultado oficial y candidaturas normalizadas.</p></div>
  </div>
</section>
</main>'''
    return layout("Fichas técnicas", "Ficha técnica comparada de los ocho análisis OEIP: universo, muestra, campo, modo, error, ponderación y límites.", body, "/fichas.html")


def caso_29n_page() -> str:
    rows = [
        ("PSOE", "28,7", "33,3", "134–143"), ("PP", "17,2", "25,5", "98–106"),
        ("VOX", "15,0", "18,4", "57–65"), ("Frente Amplio", "3,3", "4,7", "7–11"),
        ("ERC-Podemos", "2,4", "3,1", "10–14"), ("EH Bildu", "1,3", "1,8", "7–10"),
        ("Compromís", "1,2", "1,6", "4–6"), ("Adelante Andalucía", "1,1", "1,5", "3–4"),
        ("Junts", "0,7", "1,2", "2–4"), ("Podemos", "0,8", "1,1", "0–1"),
        ("BNG", "0,7", "1,0", "2–3"), ("EAJ-PNV", "0,4", "0,7", "2–4"),
    ]
    body = pagehero(
        "Caso 29N · provisional",
        "El preelectoral del CIS y el último barómetro.",
        "Trabajo con los datos publicados antes del 29N. Todavía no hay evaluación: faltan el escrutinio oficial normalizado y las candidaturas. El preelectoral es el CIS 3584; el 3587 es un barómetro, no una estimación de escaños.",
        'Inicio <span>/</span> <a href="/estudios.html">Análisis</a> <span>/</span> Caso 29N',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Caso provisional · sin evaluación</strong><span>No se calcula error electoral ni acierto. La estimación del CIS 3584 y el voto directo del CIS 3587 son operaciones distintas y no se comparan como si fueran la misma.</span></div></div>
  <div class="kpi-grid">
    <div class="kpi"><span class="kpi-label">CIS 3584 · muestra</span><strong>45.074</strong><span class="kpi-note">campo 7–30 oct 2026 · CATI · ±0,5 %</span></div>
    <div class="kpi"><span class="kpi-label">CIS 3587 · muestra</span><strong>8.034</strong><span class="kpi-note">campo 10–17 nov 2026</span></div>
    <div class="kpi"><span class="kpi-label">Evaluación 29N</span><strong>0</strong><span class="kpi-note">pendiente de escrutinio oficial</span></div>
    <div class="kpi"><span class="kpi-label">Último dato</span><strong>Barómetro</strong><span class="kpi-note">no es estimación de escaños</span></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · Preelectoral CIS 3584</p><h2>La estimación publicada antes de la campaña final.</h2></div><p class="lede">CIS 3584 estima PSOE 33,3 %, PP 25,5 %, VOX 18,4 % y Frente Amplio 4,7 %. La horquilla de escaños es la que publica el CIS; no se recalcula ni se convierte en pronóstico.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Partido</th><th class="num">Voto directo</th><th class="num">Estimación CIS</th><th>Escaños CIS</th></tr></thead>
    <tbody>{''.join(f'<tr><td>{esc(a)}</td><td class="num">{b} %</td><td class="num">{c} %</td><td>{d}</td></tr>' for a,b,c,d in rows)}</tbody>
  </table></div>
  <div class="viz"><svg viewBox="0 0 760 250" role="img" aria-labelledby="c29-chart-title c29-chart-desc">
    <title id="c29-chart-title">Estimación de voto y escaños del CIS 3584 para el 29N</title>
    <desc id="c29-chart-desc">Barras con la estimación de voto de PSOE, PP, VOX y Frente Amplio. A la derecha, la horquilla de escaños publicada por el CIS.</desc>
    <rect width="100%" height="100%" fill="#fffdf8"/>
    <text x="18" y="20" font-size="10" fill="#556568">Estimación CIS 3584 · barra: voto · derecha: escaños</text>
    <line x1="150" y1="38" x2="630" y2="38" stroke="#d9d1c2"/>
    <g font-size="9" fill="#556568">{''.join(f'<line x1="{150 + i * 160}" y1="38" x2="{150 + i * 160}" y2="208" stroke="#e9e3d7"/><text x="{150 + i * 160}" y="222" text-anchor="middle">{i * 10} %</text>' for i in range(4))}</g>
    <g font-size="11">
      <text x="18" y="63" font-weight="700" fill="#1e292d">PSOE</text><rect x="150" y="50" width="456" height="20" fill="#123c46"/><text x="614" y="64" font-weight="700" fill="#123c46">33,3 %</text><text x="735" y="64" text-anchor="end" fill="#1e292d">134–143 esc.</text>
      <text x="18" y="105" font-weight="700" fill="#1e292d">PP</text><rect x="150" y="92" width="350" height="20" fill="#2f7d62"/><text x="508" y="106" font-weight="700" fill="#2f7d62">25,5 %</text><text x="735" y="106" text-anchor="end" fill="#1e292d">98–106 esc.</text>
      <text x="18" y="147" font-weight="700" fill="#1e292d">VOX</text><rect x="150" y="134" width="252" height="20" fill="#a55b32"/><text x="410" y="148" font-weight="700" fill="#a55b32">18,4 %</text><text x="735" y="148" text-anchor="end" fill="#1e292d">57–65 esc.</text>
      <text x="18" y="189" font-weight="700" fill="#1e292d">Frente Amplio</text><rect x="150" y="176" width="64" height="20" fill="#d99532"/><text x="222" y="190" font-weight="700" fill="#8a5a1c">4,7 %</text><text x="735" y="190" text-anchor="end" fill="#1e292d">7–11 esc.</text>
    </g>
  </svg><div class="viz-caption">La barra es la estimación de voto publicada por el CIS; la cifra derecha es su horquilla de escaños. No es una proyección propia ni un pronóstico.</div></div>
  <p class="source-line">CIS 3584 · Preelectoral elecciones generales 2026 · 45.074 entrevistas · campo 7–30 oct 2026 · CATI · error ±0,5 %. Fuente: <a href="https://www.cis.es/documents/d/guest/3584_estimacion-pdf" target="_blank" rel="noopener">estimación de voto</a>.</p>
  <div class="note-box"><strong>Ficha documental · CIS 3584.</strong> Estado documental: <b>verificado</b> (<code>verified</code>). Estado de evaluación electoral: <code>not_applicable</code> (no aplica) mientras no existan escrutinio oficial normalizado y candidaturas; no se usa como pronóstico ni se recalcula su horquilla de escaños. Documentos verificados: <span class="hash">estimacion-voto.pdf · dc2dafb0…ff62d2</span> y <span class="hash">avance-resultados.pdf · a13284ce…909984</span>; manifiesto y SHA-256 completos en <code>data/raw/cis/3584/manifest.json</code>.</div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · Último barómetro CIS 3587</p><h2>Qué decía el voto directo dos semanas después.</h2></div><p class="lede">El CIS 3587 es un barómetro de noviembre, no una estimación de escaños. Su P10R mide voto directo; se compara solo con el voto directo de 3584. Las diferencias son descriptivas: cambian campo, muestra y contexto.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Partido</th><th class="num">3584 · voto directo</th><th class="num">3587 · voto directo</th><th class="num">Diferencia</th></tr></thead>
    <tbody>
      <tr><td>PSOE</td><td class="num">28,7 %</td><td class="num">28,4 %</td><td class="num">−0,3 pp</td></tr>
      <tr><td>PP</td><td class="num">17,2 %</td><td class="num">18,0 %</td><td class="num">+0,8 pp</td></tr>
      <tr><td>VOX</td><td class="num">15,0 %</td><td class="num">11,6 %</td><td class="num">−3,4 pp</td></tr>
      <tr><td>Frente Amplio</td><td class="num">3,3 %</td><td class="num">4,1 %</td><td class="num">+0,8 pp</td></tr>
    </tbody>
  </table></div>
  <p class="source-line">CIS 3587 · Barómetro de noviembre 2026 · 8.034 entrevistas · campo 10–17 nov 2026 · P10R. Fuente: <a href="https://www.cis.es/documents/d/guest/es3587mar_A-pdf" target="_blank" rel="noopener">resultados</a>.</p>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Qué pesa en el debate</p><h2>La agenda del último barómetro.</h2></div><p class="lede">Problemas mencionados en primer, segundo o tercer lugar en el CIS 3587. Es saliencia declarada, no una estimación de voto ni una explicación causal.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Problema</th><th class="num">Top 3</th></tr></thead>
    <tbody><tr><td>La vivienda</td><td class="num">59,5 %</td></tr><tr><td>La crisis económica</td><td class="num">24,7 %</td></tr><tr><td>Calidad del empleo</td><td class="num">23,9 %</td></tr><tr><td>La inmigración</td><td class="num">23,1 %</td></tr></tbody>
  </table></div>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel dark"><h3>Qué se puede concluir</h3><p class="small">El CIS 3584 publicó una estimación con PSOE primero, PP segundo y VOX tercero; el barómetro 3587 mantiene el orden del voto directo, con PP algo arriba y VOX abajo. La vivienda es el problema más mencionado.</p></div>
    <div class="panel"><h3>Qué no se puede concluir</h3><p class="small">No se puede llamar «error» a la diferencia 3584/3587 ni comparar la estimación de 3584 con el voto directo de 3587. Tampoco hay evaluación del 29N: falta el escrutinio oficial normalizado y las candidaturas.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="note-box"><strong>Criterio de salida.</strong> La evaluación se publicará cuando se cumplan cuatro condiciones: (1) escrutinio oficial definitivo; (2) candidaturas normalizadas; (3) encuestas pre-29N inventariadas y verificadas; (4) cálculo reproducible y tests superados. No hay fecha estimada. Cuando estén los datos, se cruzan con la estimación de 3584 y se calcula el error por partido. Hasta entonces, este caso es documentación provisional, no una evaluación.</div>
  <p class="source-line">Datos procesados: <a href="/data/v1/cis-3584-preelectoral-2026.csv" download>CSV 3584</a> · <a href="/data/v1/cis-3587-voto-directo-2026.csv" download>CSV 3587</a>. Originales no redistribuidos.</p>
</section>
</main>'''
    return layout("Caso 29N · preelectoral CIS", "Caso provisional del 29N con CIS 3584 y el barómetro CIS 3587: estimación, voto directo, agenda y límites. Sin evaluación hasta el escrutinio oficial.", body, "/casos/29n.html")


def reproducibilidad_page() -> str:
    items = [
        ("Vivienda 2026", "vivienda", "INE · IPV 79563 / 79540, ECV 49146 y ETCL 6038", "Variación anual del índice; renta neta media por hogar; coste salarial total.", "Total nacional y CCAA cuando la tabla lo permite.", "No aplica: no es una encuesta de personas.", "Cifras oficiales del INE; no se recalcula el índice.", "No aplica.", "Variación anual: (índice actual / índice anterior − 1) × 100. Rentas y costes: variación anual publicada.", "1 decimal en porcentajes; 0 decimales en euros.", "scripts/build_vivienda.py", "/estudios/vivienda-2026.html"),
        ("Confianza, seguridad y desinformación", "confianza-seguridad", "CIS 3563 · PDF marginales y sociodemográficas con SHA-256; Eurostat isoc_cisce_ra / isoc_cisce_ic · API oficial 2024", "CIS 3563: P1–P12; Eurostat: medidas (encuesta 2024) e incidentes (encuesta 2024, año 2023).", "CIS: 18+; Eurostat: empresas de 10+ empleados.", "CIS: 3.493 entrevistas; Eurostat: porcentaje de empresas.", "CIS: PESO; Eurostat: diseño de la encuesta.", "No se cruzan individuos; CIS y Eurostat son fuentes distintas.", "CIS: suma de categorías publicadas; Eurostat: porcentaje de empresas ES/UE-27 y diferencia en pp.", "1–2 decimales; diferencia en pp.", "scripts/build_confianza.py", "/estudios/confianza-seguridad.html"),
        ("CIS 3587", "cis-3587", "CIS 3587 · resultados y tabulaciones (PDF/XLSX) con SHA-256", "Problemas principales y problema personal (multirrespuesta recodificada); vivienda, calidad del empleo y paro.", "Población de 18 años y más.", "8.034 entrevistas; campo 10–17 nov 2026.", "PESO del CIS.", "N.S./N.C. según la tabulación; no se imputan.", "Porcentajes ponderados de la tabulación oficial; contraste solo agregado con INE (IPV/ECV/ETCL y EPA).", "1 decimal; top 3 = primero + segundo + tercero.", "scripts/build_cis_3587.py", "/estudios/cis-3587.html"),
        ("CIS 3586", "cis-3586", "CIS 3586 · PDF de avance y Excel de cruces", "P1 interés político; P12 robots y paro; P19 sustitución.", "Población de 18 años y más.", "8.044 entrevistas realizadas.", "PESO del CIS.", "N.S./N.C. incluidos cuando la tabla los ofrece en el denominador.", "Suma de categorías y porcentajes ponderados; no se usan microdatos individuales.", "1 decimal.", "scripts/build_web.py", "/estudios/cis-3586.html"),
        ("CIS 3574", "cis-3574", "CIS 3574 · PDF de resultados, nota técnica y microdatos MD3574", "P1/P2 valoración; P5C acceso; P7A/P7B esperas; P7E especialista; P23 IA.", "18 años y más residentes en España.", "2.644 entrevistas; bases parciales declaradas en cada tabla.", "PESO del CIS; PESOCCAA para comunidades.", "N.S./N.C. incluidos en el denominador cuando la nota técnica lo indica.", "Porcentajes ponderados; medias sobre casos válidos; recálculo con microdatos.", "1 decimal; las diferencias con la nota se documentan.", "scripts/build_cis_3574.py", "/estudios/cis-3574.html"),
        ("TIC 2026 + CIS 3586", "tic", "INE · TIC-H 2026 (TICH2026.xlsx) y CIS 3586", "Uso de IA generativa; habilidades digitales; expectativas sobre robots y empleo.", "TIC: 16–74 años; CIS: 18 años y más.", "TIC: 26.858 viviendas teóricas; CIS: 8.044 entrevistas.", "Ponderación INE y PESO del CIS, por separado.", "No se cruzan individuos: son encuestas distintas con universos distintos.", "Descripción agregada de cada fuente; no se estima una asociación individual.", "1 decimal.", "scripts/build_ine_studies.py", "/estudios/tic-ia-2026.html"),
        ("EPA 3T 2026", "epa", "INE · EPA 3T 2026, nota de prensa y tablas provinciales", "Ocupados, parados, activos, tasa de paro, contratos, jornada y hogares.", "Población de 16 años y más en viviendas familiares.", "≈49.000 viviendas; ≈117.500 personas de muestra efectiva.", "Diseño EPA; cifras oficiales.", "No se dispone de microdato en esta ficha; se usan tablas oficiales.", "Tasas y variaciones oficiales; no se recalcula la EPA.", "2 decimales en tasas; 1 decimal en variaciones.", "scripts/build_ine_studies.py", "/estudios/epa-3t-2026.html"),
        ("Eurobarómetro SP573", "eb573", "Comisión Europea · Special Eurobarometer SP573 (factsheet, data annex e informe; DOI 10.2838/8867731)", "QC2 percepción; QC9a experiencia/testimonio; QC12a.4 afectación; QC12a instituciones y política/economía; QC4 partidos; QC1T tolerancia; QC11 barreras; QC8 confianza.", "15 años y más; UE-27.", "26.494 UE-27; 1.017 España; base total salvo indicación.", "Peso UE-27; no se recalcula desde microdatos.", "Se usa el total publicado; NS/NC no se reasignan. El 'no sabe' se conserva en la tabla original y no se imputa.", "Porcentajes ponderados y categorías sumadas tal como los publica la Comisión; 2025 = 2026 − variación publicada. No se recalcula desde microdatos.", "Enteros publicados; 2025 derivado de la variación al entero.", "scripts/build_eurobarometer.py", "/estudios/eurobarometer-573.html"),
    ]
    rows = []
    for name, anchor, source, variables, universe, sample, weight, missing, formula, rounding, code, page in items:
        extra = ""
        if anchor == "eb573":
            extra = """<div class="table-wrap" style="margin:12px 0"><table class="data-table">
<thead><tr><th>Pregunta</th><th>Categorías sumadas</th><th>Base</th><th>Fuente</th></tr></thead>
<tbody>
<tr><td>QC2</td><td>Muy + bastante extendida</td><td>Todas las entrevistas</td><td>Factsheet España p. 1; anexo QC2</td></tr>
<tr><td>QC9a</td><td>Sí, ha experimentado + sí, ha presenciado</td><td>Todas las entrevistas</td><td>Factsheet España p. 2; anexo QC9a</td></tr>
<tr><td>QC12a.4</td><td>Totalmente + tiende a estar de acuerdo</td><td>Todas las entrevistas</td><td>Factsheet España p. 1; anexo QC12a.4</td></tr>
<tr><td>QC12a.1 / .2</td><td>Totalmente + tiende a estar de acuerdo con que hay corrupción local/nacional</td><td>Todas las entrevistas</td><td>Anexo QC12a.1 y QC12a.2</td></tr>
<tr><td>QC12a.12–.15</td><td>Totalmente + tiende a estar de acuerdo; cuatro afirmaciones de política y economía</td><td>Todas las entrevistas</td><td>Factsheet España p. 3; anexo QC12a.12–.15</td></tr>
<tr><td>QC4</td><td>Partidos políticos: bastante + muy extendido</td><td>Todas las entrevistas</td><td>Factsheet España p. 1; anexo QC4</td></tr>
<tr><td>QC1T</td><td>Índice de tolerancia: inaceptable</td><td>Todas las entrevistas</td><td>Anexo QC1T</td></tr>
<tr><td>QC11</td><td>Motivos señalados como más importantes (multirrespuesta)</td><td>Todas las entrevistas</td><td>Factsheet España p. 4; anexo QC11</td></tr>
<tr><td>QC8</td><td>Confiaría en la justicia para tramitar la denuncia</td><td>Todas las entrevistas</td><td>Anexo QC8</td></tr>
</tbody></table></div>
<p class="small"><strong>2025.</strong> No se ha reejecutado la encuesta: los valores de 2025 se derivan de la variación que publica la Comisión. Por eso se etiquetan como derivados y no como observados en una nueva ola.</p>
<p class="small"><strong>Contraste externo.</strong> 30/30 filas cotejadas contra la factsheet y el anexo. Se corrigió una incidencia: la agencia anticorrupción y el Defensor del Pueblo tenían los valores intercambiados. El registro está en <a href="/data/v1/sp573-validacion-externa.csv" download>CSV de validación</a>. No es una auditoría independiente.</p>"""
        rows.append(
            f'<article class="panel" id="{anchor}" style="margin-bottom:18px">'
            f'<p class="eyebrow">{esc(name)}</p><h2>{esc(name)}</h2>'
            f'<p class="small"><strong>Archivo y fuente.</strong> {esc(source)}</p>'
            f'<p class="small"><strong>Variable o pregunta.</strong> {esc(variables)}</p>'
            f'<p class="small"><strong>Universo y base.</strong> {esc(universe)} · {esc(sample)}</p>'
            f'<p class="small"><strong>Ponderación.</strong> {esc(weight)}</p>'
            f'<p class="small"><strong>N.S./N.C. y perdidos.</strong> {esc(missing)}</p>'
            f'<p class="small"><strong>Procedimiento.</strong> {esc(formula)}</p>'
            f'<p class="small"><strong>Redondeo.</strong> {esc(rounding)}</p>'
            f'{extra}'
            f'<p class="source-line">Código: <a href="https://github.com/mcasrom/oeip-osint-public/blob/main/{esc(code)}" target="_blank" rel="noopener">{esc(code)}</a> · <a href="{page}">Ver análisis</a></p></article>'
        )
    body = pagehero(
        "Cómo se obtuvo",
        "Trazabilidad para intentar repetir el cálculo.",
        "No es una promesa de replicación perfecta: es la cadena mínima entre fuente, variable, base, ponderación, fórmula y redondeo. Los microdatos y originales de terceros no se redistribuyen.",
        'Inicio <span>/</span> Cómo se obtuvo',
    ) + '<section class="page-section" id="mapa-trazabilidad"><div class="sectionhead"><div><p class="eyebrow">Mapa de trazabilidad</p><h2>Qué se puede reconstruir en cada expediente.</h2></div><p class="lede">La tabla no iguala fuentes distintas: indica qué cadena documental existe y cuál es el límite de cada una.</p></div><div class="table-wrap"><table class="data-table"><thead><tr><th>Expediente</th><th>Fuente</th><th>Universo / base</th><th>Ponderación</th><th>Datos</th><th>Validación</th></tr></thead><tbody><tr><td>Vivienda 2026</td><td>INE · IPV, ECV y ETCL</td><td>Nacional y CCAA; no encuesta de personas</td><td>No aplica</td><td>CSV/JSON agregados</td><td>Hashes y tests de web</td></tr><tr><td>Confianza, seguridad y desinformación</td><td>CIS 3563 · PDF; Eurostat · API</td><td>18+ · 3.493 / empresas 10+</td><td>PESO / diseño Eurostat</td><td>CSV de CIS 3563 y Eurostat</td><td>Hashes y ficha</td></tr><tr><td>CIS 3587</td><td>CIS · PDF y XLSX</td><td>18+ · 8.034 · campo 10–17 nov 2026</td><td>PESO</td><td>Agenda percibida y contraste INE</td><td>Hashes y ficha</td></tr><tr><td>CIS 3586</td><td>CIS · PDF y Excel</td><td>18+ · 8.044</td><td>PESO</td><td>Sin CSV; contexto</td><td>Ficha documental</td></tr><tr><td>CIS 3574</td><td>CIS / Sanidad · PDF y microdatos</td><td>18+ · 2.644</td><td>PESO / PESOCCAA</td><td>Microdatos + agregados</td><td>Evaluación metodológica</td></tr><tr><td>TIC 2026 + CIS 3586</td><td>INE / CIS</td><td>16–74 · 26.858 viviendas; 18+ · 8.044</td><td>Ponderación separada</td><td>Agregados</td><td>Sin cruce individual</td></tr><tr><td>EPA 3T 2026</td><td>INE · nota y tablas</td><td>16+ · ≈49.000 viviendas</td><td>Diseño EPA</td><td>Agregados</td><td>Sin microdato en la web</td></tr><tr><td>SP573</td><td>Comisión Europea · factsheet, anexo e informe</td><td>15+ · 26.494 UE-27 / 1.017 España</td><td>Peso UE-27</td><td>Agregados + validación</td><td>30/30 contraste documental</td></tr></tbody></table></div><p class="source-line">No es una promesa de replicación perfecta: es el mapa de qué documento, variable, base y transformación existen. La validación externa del SP573 es documental; no hay microdatos públicos. Registro por indicador: <a href="/data/v1/trazabilidad-sp573.csv" download>SP573 · 30 filas</a>.</p></section><section class="page-section"><div class="note-box"><strong>Límite.</strong> Esta página documenta el procedimiento, pero no sustituye una auditoría externa ni una réplica independiente. Cuando el análisis usa tablas oficiales y no microdatos, se dice expresamente.</div><div class="note-box" style="margin-top:14px"><strong>Cómo verificar un hash.</strong> Descarga el documento de la fuente oficial enlazada en la ficha y ejecuta <code>sha256sum archivo.pdf</code>. Compara el resultado con el SHA-256 publicado. Los originales no se alojan en OEIP; si la fuente cambia, el hash no coincidirá.</div>' + ''.join(rows) + '</section></main>'
    return layout("Cómo se obtuvo", "Trazabilidad metodológica de los ocho análisis OEIP: fuente, variable, base, ponderación, procedimiento y redondeo.", body, "/reproducibilidad.html")


def investigaciones_page() -> str:
    body = pagehero(
        "05 · Investigaciones",
        "Primer corte publicado; líneas abiertas.",
        "El CIS 3587 ya tiene lectura publicada: vivienda y calidad del empleo en la agenda percibida, contrastadas con IPV, ECV, ETCL y EPA. Las líneas de acceso y precariedad siguen abiertas a nuevos datos.",
        'Inicio <span>/</span> Investigaciones',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>CIS 3587 · publicado</strong><span>Barómetro de noviembre de 2026, 8.034 entrevistas, campo 10–17 nov, ±1,1 %. El análisis está en <a href="/estudios/cis-3587.html">/estudios/cis-3587.html</a>; las líneas de acceso y precariedad quedan abiertas.</span></div></div>
  <div class="two-col">
    <article class="panel" id="vivienda">
      <p class="eyebrow">Publicado · CIS 3587</p>
      <h2>Vivienda: acceso y desigualdad</h2>
      <p class="small"><strong>Pregunta.</strong> ¿Cómo se relacionan precios, renta, esfuerzo y percepción ciudadana en el acceso a la vivienda?</p>
      <p class="small"><strong>Por qué ahora.</strong> El CIS 3587 sitúa la vivienda como primer problema para el 33,3 % y en el top 3 para el 59,5 %. No es una encuesta de acceso: sirve para contrastar la percepción con el IPV, la ECV y el coste salarial, no para sustituirlos.</p>
      <p class="small"><strong>Fuentes previstas.</strong> CIS 3587; INE, IPV/ECV/ETCL. Base publicada: <a href="/estudios/vivienda-2026.html">Vivienda 2026</a>.</p>
      <p class="small"><strong>Estado.</strong> Análisis publicado: <a href="/estudios/cis-3587.html">CIS 3587 · vivienda y empleo</a>. Línea abierta a nuevos datos de acceso y esfuerzo.</p>
      <p class="source-line">Límite: compra, alquiler, renta y territorio no se mezclan en una sola cifra.</p>
    </article>
    <article class="panel" id="empleo">
      <p class="eyebrow">Publicado · CIS 3587</p>
      <h2>Empleo: cantidad y calidad</h2>
      <p class="small"><strong>Pregunta.</strong> ¿Qué distancia hay entre la evolución del empleo que mide la EPA y la percepción de precariedad?</p>
      <p class="small"><strong>Por qué ahora.</strong> El CIS 3587 coloca la calidad del empleo en el top 3 de problemas para el 23,9 % y el paro para el 9,1 %. La EPA 3T 2026 registra 22.852.600 ocupados y 2.591.200 parados, con una tasa de paro del 10,18 %; mide cantidad y condiciones agregadas, no percepción.</p>
      <p class="small"><strong>Fuentes previstas.</strong> CIS 3587; INE, EPA 3T 2026. Base publicada: <a href="/estudios/epa-3t-2026.html">Empleo y paro</a>.</p>
      <p class="small"><strong>Estado.</strong> Análisis publicado: <a href="/estudios/cis-3587.html">CIS 3587 · vivienda y empleo</a>. Línea abierta a nuevos datos de calidad del empleo.</p>
      <p class="source-line">Límite: la EPA no es un registro administrativo y la percepción no es una tasa.</p>
    </article>
  </div>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel dark"><p class="eyebrow" style="color:var(--amber-2)">Qué significa «en preparación»</p><h3>Hay fuente; todavía no hay análisis publicado.</h3><p class="small">No hay fecha estimada. Si la documentación no permite sostener una lectura, la investigación se detiene o se reformula. No se publica una ficha para cumplir una promesa.</p></div>
    <div class="panel"><p class="eyebrow">Cómo se mide el interés</p><h3>Visitas agregadas, no una encuesta.</h3><p class="small">Los enlaces desde la portada llevan un parámetro anónimo para saber qué ficha se abre. Se leen en los registros del servidor, sin cookies ni perfiles. Las visitas indican interés de los visitantes de OEIP, no opinión de la población española.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="panel"><p class="eyebrow">¿Qué falta?</p><h3>¿Qué aspecto de estas investigaciones merece más atención?</h3><p class="small">Puedes escribir a <!--email_off--><a href="mailto:info@pruebapublica.com?subject=Cartera%20de%20investigaci%C3%B3n%20OEIP">info@pruebapublica.com</a><!--/email_off-->. No es una votación ni una encuesta: es una pista para ordenar el trabajo.</p></div>
  <p class="source-line">Sanidad ya está cubierta por <a href="/estudios/cis-3574.html">CIS 3574</a>. Pensiones e inmigración se incorporarán cuando exista un estudio específico verificable. Fuente directa del CIS 3587: <a href="https://www.cis.es/documents/d/guest/es3587mar_A-pdf" target="_blank" rel="noopener">PDF oficial</a>.</p>
</section>
</main>'''
    return layout(
        "Próximas investigaciones",
        "Investigaciones de OEIP: CIS 3587 sobre vivienda y empleo, fuentes, estado y límites.",
        body,
        "/investigaciones.html",
    )


def privacidad_page() -> str:
    body = pagehero(
        "Privacidad y aviso legal",
        "Qué datos se tratan y qué no.",
        "OEIP es una publicación estática de análisis. No hay cuentas, cookies de analítica ni publicidad. Hay un formulario opcional de aviso de nuevos estudios. Esta página explica el tratamiento, los derechos y las condiciones de uso.",
        'Inicio <span>/</span> Privacidad y aviso legal',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Sin cookies de seguimiento ni perfilado</strong><span>No se usan Google Analytics, píxeles publicitarios ni herramientas de grabación de sesión. La web solo tiene el formulario opcional de aviso de nuevos estudios; no hay área de usuario.</span></div></div>
  <div class="two-col">
    <div class="panel"><h3>Titular</h3><p class="small"><strong>Miguel Castillo</strong>, responsable del proyecto OEIP / Prueba Pública.</p><p class="small">Contacto para privacidad, correcciones o ejercicio de derechos: <!--email_off--><a href="mailto:info@pruebapublica.com?subject=Privacidad%20OEIP">info@pruebapublica.com</a><!--/email_off-->.</p></div>
    <div class="panel"><h3>Naturaleza del sitio</h3><p class="small">Publicación independiente de análisis de encuestas, indicadores y estadísticas públicas. No es un observatorio electoral oficial, no calcula acierto electoral y no presta asesoramiento jurídico, financiero o electoral. La evaluación metodológica se publica separada.</p></div>
  </div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">01 · Datos personales</p><h2>Qué se trata y con qué finalidad.</h2></div><p class="lede">La web solo solicita un correo si decides activar el aviso de nuevos estudios. El alojamiento y la red de distribución registran datos técnicos necesarios para servir la página y protegerla.</p></div>
  <div class="table-wrap"><table class="data-table"><thead><tr><th>Tratamiento</th><th>Datos</th><th>Finalidad y base</th><th>Conservación</th></tr></thead><tbody>
    <tr><td>Registros técnicos del servidor y de la CDN</td><td>Dirección IP, fecha y hora, URL solicitada, agente de usuario y código de respuesta.</td><td>Seguridad, disponibilidad y prevención de abuso. Interés legítimo en mantener el servicio operativo y seguro.</td><td>El tiempo mínimo necesario para seguridad y diagnóstico; no se usan para elaborar perfiles ni para publicidad.</td></tr>
    <tr><td>Correo de contacto</td><td>Dirección de correo y contenido del mensaje que envíes voluntariamente.</td><td>Atender consultas, correcciones o solicitudes. Consentimiento al enviar el mensaje.</td><td>El tiempo necesario para responder y conservar el registro de la corrección; después se elimina.</td></tr>
    <tr><td>Aviso de nuevos estudios</td><td>Correo electrónico, fecha, página, UTM y host del referrer. No se guarda la IP.</td><td>Enviar un aviso cuando se publique un estudio o una corrección relevante. Consentimiento mediante doble confirmación.</td><td>Hasta la baja; las solicitudes pendientes se eliminan a los 30 días. La baja conserva solo el correo necesario para no volver a escribir.</td></tr>
    <tr><td>Cookies propias</td><td>Ninguna.</td><td>No hay cookies de analítica, publicidad o personalización.</td><td>—</td></tr>
  </tbody></table></div>
  <div class="note-box"><strong>El aviso es opcional y de baja frecuencia.</strong> No es una newsletter de noticias: solo se envía cuando hay un estudio nuevo o una corrección relevante. La confirmación es doble y la baja está en cada mensaje. No se usa la dirección de contacto para enviar comunicaciones no solicitadas.</div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">02 · Destinatarios y derechos</p><h2>Quién interviene y cómo reclamar.</h2></div><p class="lede">El servicio se apoya en un proveedor de alojamiento y una red de distribución. No se venden datos ni se ceden a terceros para publicidad.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Encargados técnicos</h3><p class="small">Alojamiento en la Unión Europea, red de distribución Cloudflare y servicio de envío de correo Resend. Pueden tratar datos técnicos y la dirección de correo como encargados o subencargados, con las garantías contractuales aplicables y, cuando corresponda, cláusulas contractuales tipo. No se cede la dirección a terceros para publicidad.</p></div>
    <div class="panel"><h3>Derechos</h3><p class="small">Puedes solicitar acceso, rectificación, supresión, oposición, limitación o portabilidad escribiendo a <a href="mailto:info@pruebapublica.com?subject=Derechos%20privacidad%20OEIP">info@pruebapublica.com</a>. También puedes reclamar ante la Agencia Española de Protección de Datos (AEPD).</p></div>
  </div>
  <p class="source-line">No se tratan categorías especiales de datos. No se adopta ninguna decisión automatizada sobre las personas. La web no está dirigida a menores de 14 años.</p>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">03 · Aviso legal</p><h2>Uso, autoría y límites.</h2></div><p class="lede">El código y los análisis tienen licencias distintas; los datos de terceros conservan la licencia y atribución de su fuente.</p></div>
  <div class="two-col">
    <div class="panel"><h3>Contenido y licencias</h3><p class="small">El código de OEIP se publica bajo <a href="https://www.gnu.org/licenses/agpl-3.0.html" target="_blank" rel="noopener">AGPL-3.0</a>. Los análisis, textos y visualizaciones propias se publican bajo <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>, con atribución a Miguel Castillo / OEIP. Los datos de terceros (INE, CIS, Sanidad y otros) se rigen por su licencia y se citan en cada expediente.</p></div>
    <div class="panel"><h3>Responsabilidad</h3><p class="small">La información se publica con método y límites declarados, pero no constituye asesoramiento profesional ni una estimación electoral. No se garantiza la ausencia de errores; las correcciones se registran en <a href="/cambios.html">Cambios</a>. Los enlaces externos pertenecen a sus titulares.</p></div>
  </div>
  <p class="source-line">Legislación aplicable: española. Para cualquier controversia sobre el sitio, serán competentes los juzgados y tribunales que correspondan conforme a derecho. Política publicada con la versión 0.4.0 (2026-12-08); página generada el {BUILD_STAMP} · v{VERSION}.</p>
</section>
</main>'''
    return layout("Privacidad y aviso legal", "Privacidad y aviso legal de OEIP: sin cookies de seguimiento; aviso opcional de nuevos estudios con doble confirmación; derechos y licencias.", body, "/privacidad.html")


def suscribirse_page() -> str:
    body = pagehero(
        "Aviso de nuevos estudios",
        "Solo cuando haya algo nuevo que leer.",
        "Un correo cuando publique un análisis nuevo o una corrección relevante. Sin newsletter de noticias, sin envíos diarios y sin cesión de datos. La confirmación es por email y la baja está en cada mensaje.",
        'Inicio <span>/</span> Aviso de nuevos estudios',
    ) + f'''
<section class="page-section">
  <div class="status-strip"><span class="dot" aria-hidden="true"></span><div><strong>Aviso opcional · doble confirmación</strong><span>Te enviaré un correo para confirmar la dirección. Hasta que pulses el enlace, no recibirás avisos. Puedes darte de baja en un clic.</span></div></div>
  <div class="two-col">
    <div class="panel"><h3>Qué recibirás</h3><ul class="small"><li>Un aviso cuando se publique un estudio nuevo.</li><li>Alguna corrección relevante de un expediente.</li><li>Nada más: no hay resumen diario ni publicidad.</li></ul></div>
    <div class="panel"><h3>Qué no recibirás</h3><ul class="small"><li>Una newsletter de noticias generales.</li><li>Mensajes para pedir clics o apoyos.</li><li>Comunicaciones de terceros.</li></ul></div>
  </div>
  {subscribe_cta(compact=True)}
  <p class="source-line">El tratamiento de la dirección se explica en <a href="/privacidad.html">Privacidad y aviso legal</a>: se guarda el correo, la fecha, la página y el origen de la suscripción; no se usa para publicidad. La baja borra los datos de contexto y conserva solo la exclusión necesaria para no volver a escribirte.</p>
</section>
</main>'''
    return layout(
        "Aviso de nuevos estudios",
        "Aviso por email cuando OEIP publique un estudio nuevo o una corrección relevante. Doble confirmación y baja en un clic.",
        body,
        "/suscribirse.html",
        canonical="/suscribirse.html",
    )


def glosario_page() -> str:
    body = pagehero("Glosario", "Las palabras que importan, sin jerga innecesaria.", "Una guía breve para leer OEIP: qué es una fuente primaria, qué significa un hash, por qué importa la base y cuándo una diferencia no es concluyente.", 'Inicio <span>/</span> Glosario') + """
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Cómo leer este sitio</p><h2>Cuatro capas, no una mezcla.</h2></div><p class="lede">La misma página separa el dato, el cálculo, la lectura y el límite. Si una capa no está, se dice.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Capa</th><th>Qué es</th><th>Ejemplo</th></tr></thead>
    <tbody>
      <tr><td><strong>Dato</strong></td><td>Lo que publica la fuente primaria.</td><td>CIS 3574, pregunta P1, 2.644 entrevistas.</td></tr>
      <tr><td><strong>Cálculo</strong></td><td>Una suma, media o diferencia hecha por OEIP.</td><td>52,7 % = suma de las dos categorías positivas.</td></tr>
      <tr><td><strong>Lectura</strong></td><td>Interpretación limitada por el dato.</td><td>“Aprueba con condiciones” no significa “satisfacción alta”.</td></tr>
      <tr><td><strong>Límite</strong></td><td>Lo que no se puede concluir.</td><td>Una oleada no es una serie; una submuestra pequeña no es un ranking.</td></tr>
    </tbody>
  </table></div>
</section>
<section class="page-section">
  <div class="sectionhead"><div><p class="eyebrow">Términos</p><h2>Del documento al resultado.</h2></div><p class="lede">Términos técnicos con una traducción práctica.</p></div>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th>Término</th><th>Qué significa</th><th>Por qué importa</th></tr></thead>
    <tbody>
      <tr><td><strong>Fuente primaria</strong></td><td>Documento original del organismo que produce el dato: CIS, Sanidad, BOE, JEC.</td><td>Evita depender de una noticia de terceros o de una captura.</td></tr>
      <tr><td><strong>SHA-256</strong></td><td>Huella digital del archivo.</td><td>Si el archivo cambia, la huella cambia. Permite comprobar que la copia es la misma que se analizó.</td></tr>
      <tr><td><strong>Base</strong></td><td>Número de casos sobre los que se calcula un porcentaje o una media.</td><td>Un 50 % sobre 30 casos no vale lo mismo que sobre 3.000.</td></tr>
      <tr><td><strong>Ponderación</strong></td><td>Peso que se da a cada entrevista para corregir la afijación.</td><td>Sin ponderar, una comunidad sobrerrepresentada pesaría demasiado.</td></tr>
      <tr><td><strong>PESO / PESOCCAA</strong></td><td>Pesos del conjunto y de cada comunidad autónoma.</td><td>No se mezclan: el total usa PESO; una CCAA usa PESOCCAA.</td></tr>
      <tr><td><strong>Microdatos</strong></td><td>Respuestas individuales, no las tablas agregadas.</td><td>Permiten análisis propios, pero no se publican en OEIP: se enlaza la fuente oficial.</td></tr>
      <tr><td><strong>Intención declarada</strong></td><td>Lo que responde una persona sobre su voto.</td><td>No es una estimación de escaños ni un resultado.</td></tr>
      <tr><td><strong>Estimación</strong></td><td>Cálculo del organismo para aproximar el resultado.</td><td>No es lo mismo que intención directa ni que escrutinio.</td></tr>
      <tr><td><strong>Resultado oficial</strong></td><td>Dato del escrutinio o del organismo competente.</td><td>Es otra capa; no se mezcla con la encuesta.</td></tr>
      <tr><td><strong>verificado / provisional / rechazado</strong><br><code>verified / provisional / rejected</code></td><td>Estado documental: comprobado / pendiente / descartado.</td><td>Indica si la fuente y sus hashes están comprobados.</td></tr>
      <tr><td><strong>no aplica</strong><br><code>not_applicable</code></td><td>No procede evaluación.</td><td>El documento puede ser contexto, no un estudio electoral evaluable.</td></tr>
      <tr><td><strong>No concluyente</strong></td><td>La muestra es demasiado pequeña para sostener una comparación.</td><td>Ceuta (n=32) y Melilla (n=30) tienen márgenes aproximados de ±18 pp.</td></tr>
      <tr><td><strong>Punto porcentual</strong></td><td>Diferencia aritmética entre dos porcentajes.</td><td>Pasar del 40 % al 45 % son 5 puntos, no un 5 % de aumento.</td></tr>
    </tbody>
  </table></div>
</section>
<section class="page-section">
  <div class="two-col">
    <div class="panel"><h3>Qué no significa una banda o un estado</h3><p class="small">Un estado documental no es una evaluación electoral. Un porcentaje alto no es una coordinación confirmada. Una diferencia entre comunidades no es causalidad.</p></div>
    <div class="panel"><h3>Regla de oro</h3><p class="small">Si falta la base, la fecha o la fuente, no hay resultado. Si la muestra es pequeña, se dice. Si el dato no permite una conclusión, no se inventa.</p></div>
  </div>
  <p class="source-line">Glosario de OEIP · v0.5.0. Para dudas o correcciones: <!--email_off--><a href="mailto:info@pruebapublica.com?subject=Corrección%20OEIP">info@pruebapublica.com</a><!--/email_off-->.</p>
</section>
</main>"""
    return layout("Glosario", "Glosario OEIP: fuente primaria, SHA-256, base, ponderación, microdatos, intención, estimación, resultado y estados documentales.", body, "/glosario.html")


def rss_page() -> str:
    items = [
        (
            "Vivienda en España 2026: precios, renta y presión territorial",
            "https://oeip.pruebapublica.com/estudios/vivienda-2026.html",
            "IPV 3T 2026, vivienda nueva y usada, diferencias territoriales y comparación con renta y coste salarial. Sin confundirlo con el alquiler.",
            "Tue, 08 Dec 2026 12:00:00 +0100",
        ),
        (
            "Uso de IA en España 2026: datos del INE y CIS",
            "https://oeip.pruebapublica.com/estudios/tic-ia-2026.html",
            "Uso declarado de IA generativa, habilidades digitales y expectativas sobre robots: dos encuestas distintas, sin cruce individual.",
            "Tue, 08 Dec 2026 09:00:00 +0100",
        ),
        (
            "Paro en España 3T 2026: 10,18 % según la EPA",
            "https://oeip.pruebapublica.com/estudios/epa-3t-2026.html",
            "La ocupación crece y el paro también en el tercer trimestre de 2026. Qué dice la EPA y qué no permite concluir.",
            "Tue, 08 Dec 2026 09:00:00 +0100",
        ),
        (
            "CIS 3574: la sanidad que funciona, pero no siempre llega a tiempo",
            "https://oeip.pruebapublica.com/estudios/cis-3574.html",
            "Listas de espera, atención primaria y especializada, elección público/privada y tecnología sanitaria con microdatos del CIS.",
            "Tue, 08 Dec 2026 09:00:00 +0100",
        ),
        (
            "CIS 3586: encuesta sobre tendencias sociales (VI)",
            "https://oeip.pruebapublica.com/estudios/cis-3586.html",
            "Ficha documental del CIS 3586: contexto preelectoral verificado, sin estimación electoral ni evaluación.",
            "Tue, 08 Dec 2026 09:00:00 +0100",
        ),
        (
            "Corrupción en España: percepción, afectación y experiencia (Eurobarómetro SP573)",
            "https://oeip.pruebapublica.com/estudios/eurobarometer-573.html",
            "Tres capas: corrupción percibida, afectación personal y experiencia o testimonio reciente en España y la UE-27.",
            "Thu, 10 Dec 2026 14:00:00 +0100",
        ),
    ]
    rows = []
    for title, link, desc, date in items:
        rows.append(
            "    <item>\n"
            f"      <title>{esc(title)}</title>\n"
            f"      <link>{esc(link)}</link>\n"
            f"      <guid isPermaLink=\"true\">{esc(link)}</guid>\n"
            f"      <pubDate>{date}</pubDate>\n"
            f"      <description>{esc(desc)}</description>\n"
            "    </item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        "    <title>OEIP · análisis y datos</title>\n"
        "    <link>https://oeip.pruebapublica.com/</link>\n"
        "    <description>Análisis independientes de encuestas y estadísticas públicas, con método y límites declarados.</description>\n"
        "    <language>es-ES</language>\n"
        f"    <lastBuildDate>{BUILD_RFC}</lastBuildDate>\n"
        '    <atom:link href="https://oeip.pruebapublica.com/rss.xml" rel="self" type="application/rss+xml"/>\n'
        + "\n".join(rows)
        + "\n  </channel>\n</rss>\n"
    )


def main() -> int:
    rows = load_inventory()
    manifest = load_manifest()
    row = next((r for r in rows if r["estudio"] == "3586"), None)
    if not row:
        raise SystemExit("falta el expediente 3586")
    (WEB / "index.html").write_text(index_page(), encoding="utf-8")
    (WEB / "estudios.html").write_text(estudios_page(rows), encoding="utf-8")
    (WEB / "estudios").mkdir(exist_ok=True)
    (WEB / "estudios" / "cis-3586.html").write_text(dossier_page(row, manifest), encoding="utf-8")
    from build_cis_3574 import build_page as build_cis_3574_page
    (WEB / "estudios" / "cis-3574.html").write_text(build_cis_3574_page(layout, pagehero), encoding="utf-8")
    from build_cis_3587 import page as cis_3587_page
    (WEB / "estudios" / "cis-3587.html").write_text(cis_3587_page(layout, pagehero), encoding="utf-8")
    from build_confianza import page as confianza_page
    (WEB / "estudios" / "confianza-seguridad.html").write_text(confianza_page(layout, pagehero, esc), encoding="utf-8")
    from build_ine_studies import tic_page, epa_page
    (WEB / "estudios" / "tic-ia-2026.html").write_text(tic_page(layout, pagehero), encoding="utf-8")
    (WEB / "estudios" / "epa-3t-2026.html").write_text(epa_page(layout, pagehero), encoding="utf-8")
    from build_eurobarometer import page as eb_page, write_csv as write_eb_csv
    (WEB / "estudios" / "eurobarometer-573.html").write_text(eb_page(layout, pagehero), encoding="utf-8")
    write_eb_csv(WEB / "data" / "v1" / "eurobarometer-573-2026.csv")
    from build_vivienda import page as vivienda_page, write_csv as write_vivienda_csv
    (WEB / "estudios" / "vivienda-2026.html").write_text(vivienda_page(layout, pagehero), encoding="utf-8")
    from build_nota_social import page as nota_social_page
    (WEB / "estudios" / "inmigracion-coste-vida-2026.html").write_text(nota_social_page(layout, pagehero), encoding="utf-8")
    from build_ine_studies import write_aggregates
    write_aggregates(WEB / "data" / "v1")
    from build_cis_3574 import write_aggregate_csv
    write_aggregate_csv(WEB / "data" / "v1" / "cis-3574-agregados.csv")
    write_vivienda_csv(WEB / "data" / "v1" / "vivienda-2026-agregados.csv")
    from build_data_v1 import main as build_data_v1
    build_data_v1()
    (WEB / "evaluaciones.html").write_text(evaluaciones_page(), encoding="utf-8")
    (WEB / "metodologia.html").write_text(metodologia_page(), encoding="utf-8")
    (WEB / "datos.html").write_text(datos_page(), encoding="utf-8")
    (WEB / "recientes.html").write_text(recientes_page(), encoding="utf-8")
    recientes_src = DATA / "processed" / "recientes.json"
    recientes_dst = WEB / "data" / "v1" / "recientes.json"
    if recientes_src.exists():
        import shutil
        recientes_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(recientes_src, recientes_dst)
    (WEB / "tarjetas.html").write_text(tarjetas_page(), encoding="utf-8")
    (WEB / "cambios.html").write_text(cambios_page(), encoding="utf-8")
    (WEB / "sobre.html").write_text(sobre_page(), encoding="utf-8")
    (WEB / "glosario.html").write_text(glosario_page(), encoding="utf-8")
    (WEB / "privacidad.html").write_text(privacidad_page(), encoding="utf-8")
    (WEB / "suscribirse.html").write_text(suscribirse_page(), encoding="utf-8")
    (WEB / "investigaciones.html").write_text(investigaciones_page(), encoding="utf-8")
    (WEB / "fichas.html").write_text(fichas_page(), encoding="utf-8")
    (WEB / "reproducibilidad.html").write_text(reproducibilidad_page(), encoding="utf-8")
    (WEB / "casos").mkdir(exist_ok=True)
    (WEB / "casos" / "29n.html").write_text(caso_29n_page(), encoding="utf-8")
    (WEB / "evaluaciones").mkdir(exist_ok=True)
    (WEB / "evaluaciones" / "metodologica-cis-3574.html").write_text(evaluacion_metodologica_page(), encoding="utf-8")
    (WEB / "evaluaciones" / "electoral-cis-3411-2023.html").write_text(evaluacion_electoral_3411_page(), encoding="utf-8")
    (WEB / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: https://oeip.pruebapublica.com/sitemap.xml\n", encoding="utf-8")
    (WEB / "rss.xml").write_text(rss_page(), encoding="utf-8")
    print(f"web OEIP v{VERSION}: {len(rows)} filas · 18 páginas + 8 expedientes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
