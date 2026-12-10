# Trazabilidad por indicador

## Alcance

Un registro por **indicador publicado**: KPI, serie de gráfico y fila principal de tabla. No se registra cada celda de una tabla de decenas de filas: eso se resuelve con el dataset agregado y su ficha.

## Niveles

- **documentado:** existe fuente, variable y página.
- **contrastado:** el valor se ha cotejado con la tabla oficial o el recálculo.
- **replicado:** otra persona puede repetir el cálculo con los insumos publicados.
- **no replicable:** falta microdato o el diseño no lo permite; se declara.

## Campos

`id · estudio · sección · indicador · fuente · variable · universo · base · ponderación · transformación · resultado_es · resultado_ue · unidad · estado · validación`

## Orden de trabajo

1. **SP573**: 30 indicadores y validación documental ya hecha.
2. **CIS 3574**: microdatos y evaluación metodológica; mayor valor para replicación.
3. **EPA 3T 2026**: indicadores principales y tablas oficiales.
4. **TIC 2026 + CIS 3586**: series separadas, sin cruce individual.
5. **Vivienda 2026**: indicadores y territorio.
6. **CIS 3586**: solo contexto; sin dataset propio.

## Regla

La trazabilidad no convierte una tabla oficial en microdato. Si no hay microdato, el estado máximo es **contrastado**, no **replicado**.
