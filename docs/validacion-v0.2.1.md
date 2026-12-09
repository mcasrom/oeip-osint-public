# Validación · OEIP v0.2.1

Fecha: 2026-12-07  
Estado: shell y análisis CIS 3586 publicados en `https://oeip.pruebapublica.com`. Staging privado se conserva.

## Contenido

- Seis páginas editoriales y expediente de lectura CIS 3586.
- Análisis con resumen ejecutivo, tablas, cinco gráficos, interpretación y límites.
- Sin evaluación electoral, MAE, sesgos, escaños o pronóstico.
- Sin conexión a Politicus.

## CIS 3586

- Estado documental: `verified`.
- Uso: `contexto`.
- Estado de evaluación: `not_applicable`.
- PDF y Excel originales con SHA-256 verificado.
- 54 preguntas inventariadas.
- 14 hojas examinadas.
- 24 hallazgos trazables.
- 5 figuras.

## Comprobaciones

- Tests: **17 OK**.
- Valores de la página comprobados contra el Excel del CIS.
- Enlaces internos: OK.
- Sin JSON/CSV electorales en `web/`.
- CSS inline.
- `noindex` en todas las páginas.
- Escritorio y móvil revisados.
- Acceso anónimo a staging: 302 a Cloudflare Access.
- Origen directo: 400.

## Infraestructura

No se ha modificado DNS, Nginx, Access, mTLS ni TLS. Staging conserva Access y OTP. El público está en `oeip.pruebapublica.com`, sin Access.

## Backups

- Antes del análisis: `/var/www/oeip-staging.bak-preanalysis-20261207T175442Z`
- Antes de v0.2.1: `/var/www/oeip-staging.bak-v0.2.0-analysis-20261207T181144Z`

## Versión

`oeip-v0.2.1`
