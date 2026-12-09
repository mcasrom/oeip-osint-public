# CIS 3586 · análisis independiente

**Estudio:** 3586 · Encuesta sobre tendencias sociales (VI)  
**Diseño:** transversal (no es una serie temporal)  
**Organismo:** Centro de Investigaciones Sociológicas (CIS)  
**Campo:** 30 de octubre → 11 de noviembre de 2026  
**Publicación:** 3 de diciembre de 2026  
**Muestra:** 8.044 entrevistas realizadas  
**Ámbito:** nacional, población de 18 años y más  
**Método:** CATI; error de muestreo ±1,1 % para el conjunto en el supuesto de muestreo aleatorio simple  
**Estado documental:** `verified`  
**Uso:** `context`

> **Advertencia:** este documento analiza una encuesta transversal sobre opiniones y expectativas. No mide una serie temporal, no es una estimación electoral, no compara sus resultados con el escrutinio del 29N y no entra en la evaluación de encuestas electorales. El módulo C2R se trata solo como parte del estudio social.

## 1. Resumen ejecutivo

El 3586 no es principalmente un estudio electoral. Es una encuesta nacional sobre **cómo se percibe el cambio social, económico y tecnológico**, con módulos sobre instituciones, Estado, trabajo, desigualdad, identidades y un bloque final de actitudes políticas.

Cinco lecturas destacan por su tamaño y consistencia descriptiva:

1. **Hay una demanda amplia de intervención pública.** El 72,8 % cree que el Estado debe intervenir en la economía; solo el 21,1 % prefiere dejarla en manos privadas. El apoyo cae del 90,5 % en la izquierda (1) al 43,4 % en la derecha (10).
2. **La confianza se concentra en la Constitución, no en los actores políticos.** La confianza media es 6,53 para la Constitución, 4,92 para la Justicia y 3,88 para los partidos. El 47,2 % dice confiar menos en los partidos que hace cinco años; solo el 8,8 % confía más.
3. **La automatización se percibe como amenaza laboral.** El 58,2 % cree que los robots aumentarán el paro; el 9,9 % cree que crearán empleo. El 84,2 % espera que haya más robots que sustituyan a trabajadores.
4. **El futuro social se ve bajo presión.** El 76,9 % espera más soledad o aislamiento, el 69,6 % más desastres naturales, el 62,7 % más diferencias sociales y el 57,5 % más deterioro ambiental.
5. **El interés político no es uniforme.** El 63,3 % declara mucho o bastante interés, pero la diferencia por estudios es enorme: 80,1 % entre titulados superiores frente a 33,3 % entre quienes no tienen estudios.

La conclusión general no es “los españoles piensan X”. Es más limitada y más útil: **hay una combinación de demanda de protección pública, desconfianza hacia los partidos y una percepción exigente del cambio tecnológico y social**.

## 2. Qué estudia realmente el 3586

El cuestionario combina cuatro grandes bloques:

- **Política, instituciones y Estado** (P1–P7): interés, igualdad vs esfuerzo, intervención económica, confianza institucional, evolución de esa confianza, medios de influencia.
- **Cambio social y tecnología** (P8–P21): expectativas a diez años, robots, IA, problemas del mundo, religión, familia, trabajo, desigualdad, medio ambiente e identidades.
- **Módulo electoral** (C1–C4): probabilidad de voto, intención declarada, simpatía y preferencia por presidente. Es un módulo dentro de una encuesta social, no una estimación electoral.
- **Perfil social** (C5–C13): recuerdo de voto de 2023, cercanía, ideología, estudios, religión, estado civil, empleo, ingresos y clase subjetiva.

La ficha técnica está en el PDF, pp. 2–3, y en la hoja `Ficha técnica` del Excel. La matriz de cruces tiene **14 hojas**: `Resultados`, `Sexo`, `Edad`, `Nivel de estudios`, `Tamaño de municipio`, `RV EG23`, `Ocupación`, `Clase social`, `Escala de ideología` y `Religiosidad`, además de las hojas técnicas.

## 3. Método de este análisis

### Niveles separados

| Nivel | Qué es |
|---|---|
| Dato original | Porcentaje o media publicado por el CIS en PDF/Excel. |
| Cálculo OEIP | Sumas de categorías, diferencias en puntos porcentuales o agrupaciones explícitas. |
| Interpretación | Lectura analítica de OEIP, separada del dato. |
| Limitación | Qué no permite afirmar el dato. |

### Reglas aplicadas

- Se usan los **porcentajes ponderados** del CIS. Las hojas de cruce son porcentajes verticales y sus `(N)` son bases ponderadas.
- No se dispone de microdatos; no se calculan intervalos de confianza ni tests de significación propios.
- Las diferencias se comentan solo cuando son **grandes y consistentes** con la distribución publicada. No se convierten en causalidad.
- Las bases pequeñas se señalan. No se presentan como hallazgos las diferencias de 1–2 puntos.
- Las respuestas espontáneas y multirrespuesta no se tratan como porcentajes que deban sumar 100.
- No se calculan escaños, provincias ni medias electorales.

## 4. Trazabilidad de los titulares

| Titular | Pregunta | Base | Fuente |
|---|---|---:|---|
| 72,75 % apoya intervención del Estado | P3 | 8.044 | PDF p. 3; Excel `Resultados` |
| 63,32 % mucho/bastante interés | P1 (suma) | 8.044 | PDF p. 2; Excel `Nivel de estudios` |
| 58,20 % robots aumentarán el paro | P12 | 8.044 | PDF p. 7; Excel `Nivel de estudios` |
| 6,53 confianza media en la Constitución | P4 | 7.809 | PDF p. 4; Excel `Resultados` |
| 3,88 confianza media en partidos | P4 | 7.932 | PDF p. 4; Excel `Resultados` |
| 84,2 % más robots que sustituyen | P19 | 8.044 | PDF p. 10 |
| 76,9 % más soledad | P17 | 8.044 | PDF p. 10 |
| 62,7 % más diferencias sociales | P18 | 8.044 | PDF p. 10 |
| 47,2 % dice confiar menos en partidos | P5 | 8.044 | PDF p. 4 |
| 8,95 probabilidad media de voto | C1 | 8.012 | PDF p. 12 |
| 78,9 % marca 10 en probabilidad de voto | C1 | 8.044 | PDF p. 12 |

Las sumas y diferencias son cálculos OEIP; el resto son datos publicados. Las bases de P4 y C1 excluyen NS/NC cuando el CIS calcula la media.

## 5. Hallazgos

### 4.1. Estado, igualdad y confianza

**Dato:** P3. El 72,75 % cree que el Estado debe intervenir en la economía; el 21,09 % cree que no. El 1,37 % responde “depende” y el 4,80 % NS/NC/duda.

La intervención no es un bloque homogéneo: el 88,0 % de quienes se sitúan en el 4 apoya la intervención, frente al 64,8 % en el 5, el 51,6 % en el 7 y el 43,4 % en el 10. La caída es gradual y sitúa el punto de inflexión en el centro.

| Autoubicación | Apoya intervención | Base ponderada |
|---|---:|---:|
| 1 Izquierda | 90,45 % | 1.452,9 |
| 2 | 95,92 % | 511,2 |
| 3 | 95,28 % | 1.086,1 |
| 4 | 88,04 % | 676,3 |
| 5 | 64,75 % | 1.635,6 |
| 6 | 60,68 % | 598,5 |
| 7 | 51,59 % | 565,0 |
| 8 | 45,11 % | 479,4 |
| 9 | 43,68 % | 102,4 |
| 10 Derecha | 43,41 % | 631,6 |

Fuente: Excel `Escala de ideología`, P3. Porcentajes verticales ponderados; `(N)` ponderada.

La clase subjetiva añade otro corte: el 86,6 % de la clase trabajadora/obrera/proletaria apoya la intervención, frente al 67,2 % de la clase alta y media alta. La base de esta última es pequeña (270,6), así que la diferencia se interpreta como descriptiva, no como una estimación precisa.

**Confianza institucional (P4).** Medias de 1 a 10:

| Institución | Media |
|---|---:|
| Constitución de 1978 | 6,53 |
| Tribunal Constitucional | 4,94 |
| Justicia | 4,92 |
| Organizaciones empresariales | 4,53 |
| Medios de comunicación | 4,36 |
| Parlamento | 4,34 |
| Gobierno de España | 4,14 |
| Partidos políticos | 3,88 |
| Sindicatos | 3,84 |

Fuente: PDF p. 4; Excel `Resultados`, P4. Medias calculadas por el CIS; `N` válido entre 7.809 y 8.020 según institución.

La **tensión** es clara: hay demanda de intervención pública y, al mismo tiempo, baja confianza en los partidos y en el Gobierno. No es una contradicción lógica: se puede querer más acción pública y desconfiar de quién la ejecuta. La Constitución, en cambio, mantiene una confianza media alta.

La declaración retrospectiva es coherente con esa desconfianza, pero no demuestra por sí sola un descenso observado: el 47,2 % **dice** confiar menos en los partidos que hace cinco años, frente al 8,8 % que dice confiar más (P5). La expectativa a cinco años también es negativa: 38,5 % espera confiar menos y 22,8 % más (P6). Son opiniones declaradas, no una serie objetiva de confianza.

### 4.2. Interés político y fuentes de influencia

**Dato:** P1. El 22,41 % tiene mucho interés y el 40,91 % bastante: **63,32 %** en conjunto. El 8,80 % tiene poco y el 7,32 % nada. El 20,11 % se queda en “regular”.

El interés se distribuye de forma muy desigual por estudios:

| Nivel de estudios | Mucho + bastante | Base ponderada |
|---|---:|---:|
| Sin estudios | 33,30 % | 220,2 |
| Primaria | 43,38 % | 735,6 |
| Secundaria 1.ª etapa | 54,02 % | 2.242,0 |
| Secundaria 2.ª etapa | 69,42 % | 1.191,7 |
| FP | 61,63 % | 1.369,8 |
| Superiores | 80,14 % | 2.216,6 |

Fuente: Excel `Nivel de estudios`, P1; suma de “Mucho” y “Bastante”. `(N)` ponderada. No se incluyen “Otros” ni “N.C.” por base pequeña.

La diferencia entre superiores y sin estudios es de **46,8 puntos**. Es un hallazgo robusto en tamaño, aunque no permite separar el efecto de la educación del de la edad, la ocupación o el entorno.

**Influencia declarada (P7).** En primera o segunda mención, las candidaturas y sus actos suman 38,2 %; las redes sociales e Internet, 27,7 %; la televisión, 24,1 %; una persona concreta, 21,8 %; la radio, 12,8 %; los periódicos, 12,4 %. Es una pregunta multirrespuesta: los totales no suman 100.

### 4.3. Tecnología, robots e IA

**Dato:** P11. El 43,0 % cree que los robots aumentarán mucho y el 39,0 % bastante: **82,0 %** espera una expansión fuerte. Solo el 1,4 % cree que no aumentarán nada o casi nada.

**Dato:** P12. El 58,2 % cree que los robots aumentarán el paro; el 9,9 % cree que crearán más empleo; el 23,5 % cree que no influirán. La lectura dominante es, por tanto, **riesgo laboral**, no optimismo tecnológico.

La educación modula esa lectura:

| Nivel de estudios | Robots aumentarán el paro | Crearán más empleo | Base |
|---|---:|---:|---:|
| Sin estudios | 50,75 % | 11,88 % | 220,2 |
| Primaria | 66,20 % | 2,75 % | 735,6 |
| Secundaria 1.ª | 63,15 % | 6,66 % | 2.242,0 |
| Secundaria 2.ª | 57,39 % | 12,43 % | 1.191,7 |
| FP | 59,60 % | 10,38 % | 1.369,8 |
| Superiores | 50,92 % | 13,60 % | 2.216,6 |

Fuente: Excel `Nivel de estudios`, P12. Porcentajes verticales ponderados.

El temor al paro es mayor en primaria y secundaria que en superiores; la expectativa de creación de empleo es mayor en superiores. No se puede concluir que la educación “cause” la diferencia: también cambia la ocupación, la exposición a la automatización y la posición en el mercado laboral.

**IA y tecnologías (P13).** El 61,9 % cree que la inteligencia artificial se desarrollará mucho y el 29,6 % bastante; el 91,5 % espera una expansión alta o bastante. En cambio, la expectativa de sustitución laboral (P19) es aún más extendida: **84,2 %** cree que habrá más robots que sustituyan a trabajadores.

### 4.4. Cambio social, futuro y malestar

La encuesta dibuja un futuro de **más presión social y ambiental**, no de estabilidad:

| Expectativa (P19/P17/P18) | “Más que ahora” |
|---|---:|
| Robots que sustituyen a trabajadores | 84,2 % |
| Soledad o aislamiento | 76,9 % |
| Teletrabajo en casa | 76,1 % |
| Desastres naturales | 69,6 % |
| Diferencias sociales y económicas | 62,7 % |
| Deterioro del medio ambiente | 57,5 % |

Fuente: PDF pp. 9–10; P17, P18 y P19. Porcentajes ponderados.

No todo es negativo: el 70,2 % cree que habrá más mujeres en puestos de responsabilidad, el 72,7 % más interés por la salud y el 64,6 % más integración de personas con discapacidad (P16). El cambio social se percibe, a la vez, como **más igualitario en género y salud** y **más frágil en soledad, familia y medio ambiente**.

**Problemas del mundo a diez años (P15).** Las guerras son la primera mención más frecuente (21,2 % del total), seguidas del hambre (16,7 %), la pobreza y desigualdad (16,2 %), el paro (13,7 %), el cambio climático (12,6 %) y las tecnologías (12,3 %). Son respuestas espontáneas y multirrespuesta.

**Edad y tecnología.** La preocupación por la tecnología como problema mundial es mucho mayor entre 18–24 años (23,6 %) que entre 75 y más (7,5 %). Es una diferencia descriptiva de 16,1 puntos, coherente con una generación más expuesta y más crítica con la tecnología.

**Expectativas de cambio (P8/P9).** El 69,9 % cree que habrá muchos o bastantes cambios sociales y económicos en diez años. Entre quienes esperan cambios, el 47,8 % los ve positivos o muy positivos y el 34,3 % negativos o muy negativos; el 11,6 % los considera indiferentes. La expectativa de cambio es mayoritaria; su valoración está dividida.

### 4.5. Desigualdad, clase e identidad

El 62,7 % cree que habrá más diferencias sociales y económicas. La clase subjetiva no elimina esa percepción: la desigualdad aparece como una expectativa extendida, no como una preocupación de un solo grupo.

La identidad elegida en P21 es más generacional que política:

| Identificación | Primera + segunda mención |
|---|---:|
| Misma edad y generación | 42,6 % |
| Mismas aficiones, gustos, modas | 26,6 % |
| Mismas ideas políticas | 25,5 % |
| Misma profesión y trabajo | 21,4 % |
| Misma clase social | 15,1 % |
| Mismo municipio | 13,3 % |
| Mismo género | 12,5 % |

Fuente: PDF p. 11; P21. Multirrespuesta; no suma 100.

La generación pesa más que la política o la clase cuando se pregunta por intereses comunes. Eso no significa que la política sea irrelevante: significa que, en esta batería, no es la primera identidad elegida.

### 4.6. Módulo electoral: solo contexto

El módulo C1–C4 permite describir actitudes declaradas, no estimar el resultado del 29N.

- **C1:** probabilidad media declarada de ir a votar, 8,95 sobre 10; el 78,9 % marca 10.
- **C2R:** PSOE 26,06 %, PP 15,61 %, VOX 11,41 %, Frente Amplio 4,07 %; No sabe 15,67 %, N.C. 4,2 %, No votaría 3,8 %.
- **C3a (voto + simpatía):** PSOE 29,3 %, PP 17,8 %, VOX 12,0 %.
- **C4R:** Pedro Sánchez 30,3 %, Alberto Núñez Feijóo 16,1 %, Santiago Abascal 9,2 %; Ninguno 10,9 %, N.S. 9,1 %, N.C. 2,8 %.

La intención declarada varía por edad: PSOE 15,62 % en 18–24 y 39,10 % en 75+; VOX 14,73 % y 4,43 %, respectivamente. Son diferencias de composición declarada, no una proyección.

> **No se usa este módulo para calcular MAE, sesgo, escaños ni comparación con el escrutinio.** Es una parte del estudio social y se mantiene como contexto.

## 6. Tensiones y lecturas que merecen atención

1. **Más Estado, menos confianza en los partidos.** No es contradictorio, pero obliga a separar “demanda de intervención” de “confianza en quien gobierna”.
2. **Expectativa de expansión y temor a sus consecuencias.** Hay una expectativa masiva de expansión de robots e IA y, a la vez, una mayoría que los asocia a más paro. No se mide si la tecnología se “desea”.
3. **Cambio social ambivalente.** Más presencia esperada de mujeres en puestos de responsabilidad y más interés por la salud, pero más soledad, menos familia y más desigualdad esperada.
4. **Probabilidad declarada de voto alta y alta indeterminación electoral.** En C1, la probabilidad media declarada es **8,95/10** y el **78,9 %** marca 10; base de la media: **8.012**. Pero el 15,7 % no sabe a quién votaría y el 4,2 % no contesta en C2R. No es una predicción de participación.
5. **Instituciones no equivalentes.** La Constitución y la Justicia no reciben la misma confianza que los partidos y el Gobierno. Agruparlas en un solo “apoyo institucional” ocultaría la diferencia.

## 7. Qué no puede concluirse

- No se puede afirmar una **tendencia temporal** con una sola encuesta transversal.
- No se puede atribuir **causalidad** a educación, edad, clase o ideología: son asociaciones descriptivas.
- No se pueden calcular **intervalos propios** ni tests de significación sin microdatos y diseño completo.
- No se pueden estimar **provincias, escaños o gobiernos**.
- No se puede convertir C2R en una **estimación electoral** ni compararlo con el 29N.
- No se puede tratar una **diferencia pequeña** como hallazgo sustantivo.
- No se puede generalizar a toda la población sin recordar la **no respuesta**, la ponderación y el modo CATI.
- No se puede usar el 3586 como prueba de una tesis política previa: es una encuesta de opinión, no un test de hipótesis causales.

## 8. Trazabilidad y decisiones

- Preguntas examinadas: **54**.
- Hojas examinadas: **14**.
- Inventario: [`data/processed/cis-3586-inventario.csv`](../data/processed/cis-3586-inventario.csv).
- Hallazgos normalizados: [`data/processed/cis-3586-hallazgos.csv`](../data/processed/cis-3586-hallazgos.csv).
- PDF original: `data/raw/cis/3586/3586-avance-resultados.pdf`.
- Excel original: `data/raw/cis/3586/3586-cruces.xlsx`.
- Manifest y hashes: `data/raw/cis/3586/manifest.json`.

Las cifras de este documento proceden del PDF y del Excel del CIS. Las sumas y diferencias son cálculos OEIP; las lecturas son interpretación; las limitaciones están declaradas junto a cada bloque.

## 9. Figuras

![Apoyo a la intervención económica por ideología](figuras/3586-intervencion-ideologia.png)

![Interés político por nivel de estudios](figuras/3586-interes-estudios.png)

![Temor al paro tecnológico por estudios](figuras/3586-robots-estudios.png)

![Expectativas sociales a diez años](figuras/3586-expectativas.png)

![Confianza media en las instituciones](figuras/3586-confianza.png)

## 10. Conclusión

El 3586 permite describir una opinión pública que **pide protección pública, desconfía de los partidos y mira con ambivalencia el cambio tecnológico**. Su valor no está en confirmar una etiqueta política, sino en mostrar dónde se concentran las tensiones: Estado y ejecutores, tecnología y empleo, igualdad y soledad, cambio y miedo al cambio.

La lectura correcta es la que separa dato, cálculo, interpretación y límite. La lectura incorrecta sería convertir estas respuestas en un pronóstico electoral o en una sentencia sobre “la sociedad española”.
