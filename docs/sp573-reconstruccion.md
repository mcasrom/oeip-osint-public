# SP573 · reconstrucción del estudio

**Estado:** en curso. La página distingue tres capas (percepción, afectación personal y experiencia o testimonio reciente), incorpora QC9a y seis rankings de país; sigue marcada como versión de trabajo y se sustituirá por el estudio completo en la misma URL. **Actualizado:** 10-dic-2026.

## Matriz

`data/processed/sp573-matriz.csv` es la fuente de trabajo. Campos:

`id · pregunta QC · indicador · categoría · España 2026 · UE-27 2026 · España 2025 · UE-27 2025 · diferencia · fuente/página · estado · nota`

- Solo se rellenan valores confirmados en la factsheet o el informe.
- Los cruces no publicados no se inventan.
- La distinción entre percepción, experiencia, tolerancia y denuncia es obligatoria.

## Hecho

- Matriz de **30 indicadores**.
- **Ranking QC2 de 27 países** en `data/processed/sp573-paises-qc2.csv` y `/data/v1/sp573-paises-qc2.csv`; España **4.ª de 27** (92 %), tras Grecia (99 %), Chipre (95 %) y Portugal (94 %).
- Página con top 5, España y cola de 5; Δ 2025–2026 visible.
- **Corrección conceptual:** el título ya no dice «sufrida»; se distingue 53 % (se siente afectado) de 4 % (experiencia o testimonio reciente) y se explica que no son contradictorios.
- **Cinco visualizaciones SVG**: mapa de países (percepción QC2 × afectación personal QC12a.4), barras emparejadas España/UE para los seis indicadores, barras divergentes de cambio 2025–2026, barras de política/economía y dumbbell de barreras para denunciar (QC11, España vs UE-27). Sin JavaScript, con texto alternativo y tooltips nativos.
- **Sección de política y economía** con QC12a.12–.15: empresas-política (83/79), impunidad de altos cargos (78/69), favoritismo/competencia (78/67) y necesidad de conexiones (54/54). Son percepciones, no pruebas de captura.
- **Seis indicadores de país** (`data/processed/sp573-paises-dimensiones.csv`): afectación personal (España 53 %, 6.ª de 27), instituciones locales (85 %, 6.ª, empatada con Italia), instituciones nacionales (90 %, 2.ª, empatada con Portugal), partidos políticos (75 %, 2.ª), tolerancia —inaceptable— (77 %, 2.ª, tras Portugal 81 %) y confianza en la justicia (33 %, 5.ª, tras Suecia 63 %, Dinamarca 41 %, Países Bajos 35 % y Grecia 34 %). Ranking con empates por competición (mismo valor, mismo puesto).

## Siguiente fase

1. Validar la matriz completa y las variaciones 2025 contra el informe.
2. Añadir rankings y evolución por país para afectación personal e instituciones.
3. Pasar la matriz a CSV/JSON públicos y completar ficha/datos.
4. Redactar los bloques analíticos y construir las 10 visualizaciones.
5. Sustituir la ficha actual y actualizar tests.

## Límite

Con PDF y factsheet se pueden hacer comparaciones agregadas, países, evolución y grupos publicados. No se pueden hacer correlaciones individuales ni modelos multivariantes sin microdatos acreditados.

## Matriz ampliada (10-dic-2026)

30 indicadores extraídos de la factsheet de España y el informe:

- **Percepción:** QC2.
- **Tres capas separadas:** QC2 (percepción), QC12a.4 (afectación personal) y QC9a (experiencia o testimonio en 12 meses).
- **Experiencia:** QC12a.4, QC9a, QC5.
- **Instituciones:** QC12a nacional/local, QC4 partidos/políticos/contratación/empresas.
- **Política y economía:** QC12a relaciones, impunidad, favoritismo, conexiones.
- **Tolerancia:** QC1T.
- **Denuncia:** QC11 (ocho barreras).
- **Confianza:** QC8 (policía, justicia, agencia, defensor, medios, ONG, político).

Los valores de 2025 se derivan de las variaciones publicadas en la factsheet cuando están disponibles. Los cruces no publicados no se incorporan.

## Validación interna (10-dic-2026)

`tests/test_sp573.py` comprueba 30 filas, IDs únicos, valores 0–100, diferencia España-UE y rankings con empates por competición. Es una validación **interna**; la comprobación externa pregunta por pregunta contra el informe sigue pendiente.
