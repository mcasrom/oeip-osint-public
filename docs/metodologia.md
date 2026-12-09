# Método · Fase 0

## Regla principal

No hay una nota global del CIS. Se evalúan capacidades separadas:

1. **Intención directa**: qué declaran los encuestados.
2. **Estimación**: cómo transforma el organismo esa intención.
3. **Resultado**: qué ocurrió oficialmente.

No son lo mismo y no se comparan como si lo fueran.

## Unidad de análisis

- elección;
- estudio;
- partido;
- tipo de dato;
- fuente;
- fecha de campo;
- fecha de publicación;
- muestra;
- resultado oficial;
- error.

## Métricas previstas

- error firmado: `estimación − oficial`;
- error absoluto: `|error|`;
- MAE por partido y por elección;
- RMSE;
- sesgo medio;
- error ponderado por voto oficial;
- cobertura y número de observaciones.

## Reglas

- Solo se calcula si la definición es comparable.
- Una intención directa no se presenta como estimación.
- Un estudio posterior a la elección no entra en la foto preelectoral.
- El 3586 es contexto; no es estimación electoral.
- Muestra pequeña: se publica `n` y no se sobreinterpreta.
- Sin fuente y fecha, no hay fila.
- Sin resultado oficial, no hay error.
- No se simulan escaños desde encuestas.

## Fases

- **Fase 0:** inventario y validación.
- **Fase 1:** CIS vs oficial, 2015–2023.
- **Fase 2:** encuestadoras privadas y medias.
- **Fase 3:** indicadores sociales/económicos y transparencia.

## Criterio de publicación

Si faltan datos, la web dirá **insuficiente**, no rellenará huecos.
