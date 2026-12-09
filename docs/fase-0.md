# Fase 0 · inventario

## Hecho

- Creado el esqueleto del proyecto.
- Fijadas las elecciones generales 2015–2026.
- Separado el 3586 como contexto.
- Definidas las métricas y las exclusiones.
- Creado un validador para impedir filas “verificadas” sin fuente.

## Pendiente

1. Verificar los estudios CIS preelectorales de 2015, 2016, 2019-A, 2019-N y 2023; pasarlos de `provisional` a `verified`.
2. Normalizar los resultados oficiales por partido y documentar el diccionario de candidaturas.
3. Verificar la muestra y el campo de cada estudio.
4. Decidir qué estudios son intención y cuáles estimación.
5. Añadir las últimas encuestas privadas.
6. Construir el JSON de la primera evaluación.

## No hacer

- No usar el 3586 como estimación.
- No calcular errores sin resultado oficial.
- No comparar intención directa con estimación.
- No publicar una nota global.
