# OEIP · código público

Código y páginas generadas del Observatorio de Encuestas, Indicadores y Estadísticas Públicas.

- Web: https://oeip.pruebapublica.com
- Autor: Miguel Castillo
- DOI: 10.5281/zenodo.25003070
- Código: AGPL-3.0
- Análisis y visualizaciones propias: CC BY 4.0
- Datos de terceros: condiciones de su fuente

## Qué incluye

- `scripts/`: generadores de la web, validaciones y utilidades.
- `web/`: HTML, CSS, tarjetas OG y datos agregados publicados.
- `tests/`: tests de contrato de la web.
- `docs/`: metodología y notas editoriales.
- `data/raw/*/manifest.json`: URL, tamaño, SHA-256 y fecha de consulta de los originales.
- `data/raw/*/README.md`: condiciones de uso y alcance del archivo privado.

El índice de estudios no es una nota global del CIS ni una evaluación agregada: cada cifra conserva fuente, base y límite. Los originales no se redistribuyen; se enlazan y se verifican por hash.
- `data/*.csv` y `data/processed/`: inventario y datos derivados.

## Qué no incluye

No se redistribuyen los PDF, XLSX, ZIP ni microdatos originales de CIS/INE. Están fuera de este repositorio por tamaño y por las condiciones de sus fuentes. Los manifiestos permiten descargarlos y verificarlos.

## Reproducir

Requiere disponer de los originales en `data/raw/` con los nombres y hashes de los manifiestos. Después:

```bash
python3 scripts/build_web.py
python3 scripts/make_public_web.py
python3 -m unittest discover -s tests -q
```

## Citar

Usa `CITATION.cff` y cita el análisis concreto. No hay DOI todavía.
