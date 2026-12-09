# Decisiones de normalización

## Regla

No se fusionan candidaturas por parecido de nombre. Cada equivalencia se documenta y conserva el dato original.

## Casos que no se pueden tratar como equivalentes sin decisión expresa

- Unidas Podemos, Podemos, Izquierda Unida y Sumar.
- Coaliciones territoriales.
- Cambios de denominación entre elecciones.
- Candidaturas que solo existen en una provincia.

## Requisitos

- Mapa explícito en `data/processed/candidaturas.json`.
- Fuente de cada equivalencia.
- Periodo de validez.
- Estado: `verified`, `provisional` o `rejected`.
- Nunca sumar porcentajes con denominadores distintos.

## Denominadores

- Voto válido, voto a candidaturas y censo no son intercambiables.
- Cada serie declara su denominador.
- Si no se puede reconstruir, no se compara.
