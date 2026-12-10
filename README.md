# OEIP · Observatorio de Encuestas e Indicadores Públicos

Observatorio independiente de encuestas, estadísticas e indicadores públicos. Publica datos agregados, metodología y límites; no convierte encuestas en escaños ni atribuye fraude.

**Versión:** v0.4.0 · **Actualizado:** 10-dic-2026 · **Web:** https://oeip.pruebapublica.com

## Qué es

Un servicio estático de investigación con seis expedientes documentales:

- Vivienda 2026.
- CIS 3586 · tendencias sociales (contexto).
- CIS 3574 · salud pública.
- TIC 2026 + CIS 3586 · IA, uso y expectativas.
- EPA 3T 2026 · empleo y paro.
- Eurobarómetro SP573 · corrupción percibida, afectación personal y experiencia.

Además, dos evaluaciones: la electoral de 2023 (CIS 3411) y la metodológica del CIS 3574.

## Estado del SP573

- **Investigación abierta**, no estudio definitivo.
- Tres capas separadas: **percepción** (QC2), **afectación personal** (QC12a.4) y **experiencia o testimonio reciente** (QC9a).
- **30/30 filas** cotejadas contra la factsheet y el anexo oficiales.
- Una incidencia corregida: agencia anticorrupción y Defensor del Pueblo estaban intercambiados en QC8.
- **5 visualizaciones** publicadas.
- **56 tests** superados, incluida la auditoría de coherencia y el registro de trazabilidad SP573.
- Validación externa: `data/processed/sp573-validacion-externa.csv` y `docs/sp573-validacion-externa.md`.
- Trazabilidad por indicador: `data/processed/trazabilidad-sp573.csv` (30 filas).
- No hay evaluación del 29N: faltan escrutinio oficial y candidaturas.
- **Recientes:** página con los últimos 10 Eurobarómetros y 10 estudios CIS; actualización diaria mediante `scripts/update_recientes.py`.

## Qué no es

- No es una nota global del CIS.
- No atribuye intención ni fraude.
- No convierte encuestas en escaños.
- No publica cifras sin fuente, fecha y base.
- No mezcla CIS con la media congelada del 29N.
- No publica microdatos ni PDF originales de terceros.

## Reproducir

```bash
python3 scripts/build_web.py
python3 -m unittest discover -s tests
python3 -m http.server 8080 --directory web
```

La web pública se genera sin documentos internos:

```bash
python3 scripts/make_public_web.py
```

## Estructura

```text
data/
  processed/      agregados, matrices y validación
  raw/            originales de trabajo, fuera de la web pública
scripts/
  build_web.py            generador principal
  update_recientes.py     últimos 10 Eurobarómetros y CIS (cron diario)
  build_eurobarometer.py
  make_public_web.py
  audit_coherencia.py     catálogo, datos y estudios
tests/
  test_sp573.py
  test_web_shell.py
web/              salida privada de trabajo
web_public/       salida pública lista para desplegar
```

## Publicación

- Público: `https://oeip.pruebapublica.com`
- Staging: `https://oeip-staging.pruebapublica.com` (Cloudflare Access)
- GitHub: `mcasrom/oeip-osint` (privado) y `mcasrom/oeip-osint-public` (público).

## Licencia

AGPL-3.0 para el código. Análisis y visualizaciones propias: CC BY 4.0. Los datos de terceros conservan su licencia y atribución.
