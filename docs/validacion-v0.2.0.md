# Validación · OEIP v0.2.0

Fecha: 2026-12-07  
Estado: shell v0.2.0 y análisis CIS 3586 desplegados en staging privado el 2026-12-07. Producción intacta. Sin nueva versión ni tag.

## Alcance

- Seis páginas editoriales y un expediente documental.
- Sin cálculos electorales.
- Sin resultados, MAE, sesgos ni gráficos de evaluación.
- Sin conexión a Politicus.

## Páginas

- Inicio.
- Estudios.
- Estudios / CIS 3586.
- Evaluaciones.
- Metodología.
- Datos abiertos.
- Registro de cambios.

## CIS 3586

- Estado documental: `verified`.
- Uso: `contexto`.
- Estado de evaluación: `not_applicable`.
- No es estimación electoral.
- PDF y Excel descargados de la web del CIS.
- SHA-256 comprobados por el validador.

### Hashes

| Documento | SHA-256 |
|---|---|
| PDF de resultados | `3d851b859bfa55b42ef652ca893cd7ed744beb3c615abbae285a0661dcdc59a9` |
| Excel de cruces | `fd43fdeebc8867fa392ed29288c91c862cfbee0bfff594c4d8feb3d0a8a28fc8` |

## Comprobaciones

- Inventario: OK.
- `calculate_errors.py`: insuficiente, como debe ser.
- Tests: **17 OK** (incluye validación de valores contra el Excel del CIS y de la página publicable).
- Enlaces internos: OK.
- Sin JSON/CSV servidos en `web/`.
- Sin CSS externo: CSS inline.
- `noindex` en todas las páginas.
- Accesibilidad básica: navegación con enlaces, `details` para móvil, sin dependencia de JS.
- Escritorio y móvil: revisados por captura local.
- Análisis 3586: 54 preguntas, 14 hojas, 24 hallazgos normalizados, 5 figuras.

## No modificado

- DNS.
- Nginx.
- Cloudflare Access.
- mTLS.
- TLS.
- Staging: **`oeip-v0.2.0` con el análisis CIS 3586 desplegado**. Backup previo al análisis: `/var/www/oeip-staging.bak-preanalysis-20261207T175442Z`.
- Producción: no existe.

## Pendiente

1. Verificar estudios CIS electorales 2015–2023.
2. Normalizar resultados oficiales y candidaturas.
3. Crear `processed`.
4. Implementar y probar cálculo.
5. Autorizar publicación.

## Archivos principales

- `scripts/build_web.py`
- `web/index.html`
- `web/estudios.html`
- `web/estudios/cis-3586.html`
- `web/evaluaciones.html`
- `web/metodologia.html`
- `web/datos.html`
- `web/cambios.html`
- `web/assets/css/oeip.css`
- `data/estudios_cis.csv`
- `data/raw/cis/3586/manifest.json`
- `data/raw/cis/3586/3586-avance-resultados.pdf`
- `data/raw/cis/3586/3586-cruces.xlsx`
- `docs/analisis_cis_3586.md`
- `docs/figuras/3586-*.png`
- `data/processed/cis-3586-inventario.csv`
- `data/processed/cis-3586-hallazgos.csv`
- `tests/test_web_shell.py`
- `tests/test_cis_3586_content.py`
- `scripts/validate.py`
- `VERSION`
- `README.md`

## Versión

`oeip-v0.2.0`

## Nota de infraestructura

Se ha desplegado en staging conservando Access, OTP, mTLS y TLS Full (strict). Backup de `oeip-staging-v0.1.1` en `/var/www/oeip-staging.bak-v0.1.1-20261207T170509Z`. Producción intacta.
