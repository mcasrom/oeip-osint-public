# CIS 3574 — Barómetro Sanitario 2026, segunda oleada

## Ficha y fuente

- **Estudio:** 3574, Barómetro Sanitario 2026, segunda oleada.
- **Fuente:** CIS y Ministerio de Sanidad.
- **Campo:** 21–24 de julio de 2026.
- **Muestra realizada:** 2.644 entrevistas; diseño general de 7.800 entrevistas en tres oleadas.
- **Ámbito:** 17 comunidades autónomas, Ceuta y Melilla; 50 provincias y 953 municipios en el diseño.
- **Muestreo:** no proporcional; pesos `PESO` para el conjunto y `PESOCCAA` para cada comunidad autónoma.
- **Documentos:** nota de resultados, tabulaciones, ficha técnica, cuestionario y nota técnica del Ministerio.
- **Microdatos:** `MD3574.zip`, disponible en la web del CIS; contiene `3574.sav`, CSV, codebook y ficheros de documentación.
- **Copia local:** `data/raw/cis/3574/`; el ZIP y los documentos originales se conservan fuera de la web pública.
- **Manifiesto:** `data/raw/cis/3574/manifest.json` con URL, tamaño y SHA-256 de los seis ficheros.

## Lectura general

El CIS 3574 no dibuja un sistema sanitario con una valoración única. La mayoría relativa aprueba el funcionamiento general, pero lo hace con exigencias de cambio: solo un 13,0 % considera que “funciona bastante bien”; el 39,7 % pide “algunos cambios”; el 29,7 % cree que necesita “cambios fundamentales”; y el 17,2 % reclama “cambios profundos”.

La insatisfacción no es marginal: un 46,9 % se sitúa en las dos categorías negativas. Además, la valoración media del sistema es de **6,19/10**. La percepción sobre la evolución de las **listas de espera** es claramente negativa: **40,7 % cree que han empeorado**, frente a **8,2 % que cree que han mejorado** y **44,5 % que ve continuidad**.

## Hallazgos concretos

### 1. Valoración general: aprobado débil, no satisfacción

- **52,7 %** valora el funcionamiento como positivo, pero ese bloque incluye a quienes piden cambios.
- **13,0 %** “funciona bastante bien”.
- **39,7 %** “funciona bien, aunque son necesarios algunos cambios”.
- **29,7 %** “necesita cambios fundamentales”.
- **17,2 %** “funciona mal y necesita cambios profundos”.
- **6,19/10** de valoración media.
- **46,9 %** en las categorías negativas.

Lectura OEIP: no es correcto titular “la mayoría está satisfecha”. Lo defendible es “la mayoría aprueba con condiciones y casi la mitad suspende”.

### 2. Listas de espera: empeoramiento percibido

- **40,7 %** cree que el problema de las listas de espera ha empeorado en los últimos doce meses.
- **44,5 %** cree que sigue igual.
- **8,2 %** cree que ha mejorado.
- **6,5 %** no sabe o no contesta (5,7 % N.S. + 0,8 % N.C.).

La distancia entre “aprobado débil” y “empeoramiento percibido” es uno de los hallazgos más útiles: el nivel del sistema se sostiene, pero la dirección de la lista de espera se percibe negativa.

### 3. Atención primaria: acceso y espera, no solo calidad

- **82,2 %** acudió al médico de familia de la sanidad pública en el último año.
- **82,0 %** de quienes acudieron valoran la atención como buena o muy buena.
- **72,0 %** que necesitaba cita no la obtuvo para el mismo día o el día siguiente.
- **Espera media:** **9,71 días**.
- **23,7 %** necesitó consultar y no lo consiguió.
- Entre quienes necesitaron consultar, **28,7 %** no lo consiguió.
- Motivo principal de no conseguir cita: **72,5 %** “no había cita disponible”.
- **55,5 %** de quienes no consiguieron cita acudieron a urgencias.

Lectura OEIP: el problema de primaria aparece más como **barrera de acceso** que como mala valoración del trato. La atención gusta; conseguirla, no.

### 4. Especializada y listas de espera

- **55,7 %** acudió al especialista en el último año.
- De ellos, **63,6 %** fue solo a la sanidad pública, **21,1 %** solo a la privada y **15,4 %** a ambas.
- **78,5 %** valora positivamente la atención especializada recibida.
- **23,0 %** está en lista de espera.
- **Espera media declarada:** **139,58 días** en la derivación desde primaria; **181,99 días** en la consulta de seguimiento del especialista.
- **19,9 %** esperó más de 6 meses para la consulta de especialista tras derivación; **30,8 %** esperó más de 6 meses para el seguimiento.
- La espera se considera poco o nada aceptable especialmente en especialista, pruebas y cirugía.

Lectura OEIP: la especializada obtiene buena valoración de proceso, pero la lista de espera es un problema estructural y no un detalle de gestión.

### 5. Sanidad pública y privada: preferencia pública con uso privado relevante

- **72,3 %** prefiere atención primaria pública.
- **78,2 %** prefiere hospital público.
- **74,1 %** prefiere urgencias públicas.
- **21,9 %** tiene seguro privado propio; **6,7 %** lo tiene por empresa; **70,9 %** no tiene.
- El uso de especialista privado no anula la preferencia por la provisión pública.

Lectura OEIP: la defensa de lo público y el uso de lo privado conviven; no son respuestas contradictorias, sino una estrategia de acceso.

### 6. Tecnología y IA: poca familiaridad y incomodidad

- **64,5 %** ha oído hablar de la IA aplicada a la sanidad.
- Comodidad media con “hablar con un sistema de IA”: **3,41/10**.
- **44,9 %** se siente totalmente incómodo con esa opción.
- Comodidad media con cirugía robótica: **4,55/10**.
- Comodidad media con lectura automatizada de radiografías: **4,65/10**.
- Comodidad media con seguimiento virtual: **3,61/10**.

Lectura OEIP: la IA no se rechaza de forma absoluta, pero **no hay demanda social de sustitución**. La comodidad aumenta cuando la tecnología se presenta como apoyo diagnóstico, no como relación clínica.

### 7. Transparencia y alfabetización sanitaria

- **39,2 %** ha accedido a su historia clínica por internet.
- **30,0 %** no sabía que podía hacerlo.
- **44,9 %** sabe que puede consultar informes de otras comunidades autónomas.
- **51,9 %** no lo sabe.
- **45,2 %** encuentra difícil juzgar si un tratamiento es adecuado.
- **52,5 %** encuentra difícil evaluar información sobre salud mental.
- **41,1 %** encuentra difícil valorar información sanitaria en medios.

Lectura OEIP: hay brecha de uso y de comprensión; la digitalización no equivale a acceso efectivo.

## Territorio: qué se puede y qué no se puede decir

El microdatos permite calcular estimaciones por **comunidad autónoma** con `PESOCCAA`; no es una muestra diseñada para provincia ni municipio.

| CCAA | n | Valoración positiva P1 (%) | Listas de espera: ha empeorado P14 (%) |
|---|---:|---:|---:|
| Cantabria | 93 | 64,1 | 51,4 |
| Balears (Illes) | 109 | 62,8 | 34,0 |
| Navarra | 86 | 62,6 | 50,1 |
| Asturias | 102 | 58,6 | 51,1 |
| Castilla y León | 148 | 58,3 | 47,7 |
| Comunitat Valenciana | 217 | 57,9 | 34,8 |
| Galicia | 148 | 57,1 | 51,3 |
| Rioja (La) | 78 | 56,3 | 46,9 |
| Extremadura | 101 | 56,3 | 36,7 |
| País Vasco | 136 | 55,4 | 43,2 |
| Cataluña | 301 | 52,9 | 37,5 |
| Canarias | 131 | 52,0 | 30,7 |
| Murcia | 117 | 51,6 | 33,6 |
| Ceuta | 32 | 50,8 | 46,4 |
| Aragón | 118 | 50,8 | 42,3 |
| Melilla | 30 | 50,0 | 45,0 |
| Madrid | 252 | 48,5 | 43,1 |
| Andalucía | 314 | 42,7 | 39,8 |
| Castilla-La Mancha | 131 | 39,3 | 49,1 |

**Lectura correcta:** hay variación territorial descriptiva, pero no un ranking robusto. Los tamaños por comunidad van de **30 a 314** casos; la ficha advierte errores elevados en las submuestras autonómicas. La diferencia entre extremos puede orientar hipótesis, no concluir que una comunidad “funciona peor”.

**Provincia:** hay 52 códigos, pero **22 provincias tienen menos de 30 casos** y **33 tienen menos de 50**. No sirve para estimaciones provinciales estables.

**Municipio:** existen `MUN` y `TAMUNI`, pero el diseño no garantiza representatividad municipal. No debe usarse para rankings de municipios.

## Qué aporta el microdatos

- Permite reproducir los marginales del PDF con `PESO`.
- Permite estimaciones autonómicas con `PESOCCAA`.
- Permite cruces por edad, sexo, estudios, clase social, ideología y tamaño de municipio.
- Permite documentar `n` y valores perdidos, no solo porcentajes.
- **No permite** estimaciones municipales defendibles ni series de panel por individuo.
- **No convierte** un barómetro sanitario en una evaluación causal de políticas.

## Límites

1. **Muestra de 2.644**, no 7.800: usar la submuestra de la segunda oleada.
2. **Campo de cuatro días** (21–24 julio): no representa el año completo.
3. **Afijación no proporcional** y pesos: los porcentajes ponderados no son “recuentos” de entrevistas.
4. **Submuestras autonómicas pequeñas:** muchas diferencias caben dentro del error muestral.
5. **Sin panel:** no se puede seguir a las mismas personas entre oleadas.
6. **Preguntas de IA y digitalización** tienen base y formulación específicas; no deben convertirse en un índice general de “aceptación de la IA”.
7. **Módulo político**: es contexto, no el objeto del barómetro sanitario; no mezclar con el 29N.
8. **No hay que confundir valoración del sistema con intención de voto ni con satisfacción con el gobierno.**

## Conclusión OEIP

**Sí hay material para un expediente OEIP**: un análisis de acceso, espera y confianza en el sistema sanitario, con microdatos y lectura territorial prudente.

**No hay base para** un ranking de comunidades, una estimación municipal ni una conclusión causal. La pieza útil sería explicar la brecha entre **valoración del trato** y **dificultad de acceso**, no convertir el barómetro en una competición territorial.

## Estado

- Análisis: **completado en esta fase**.
- Página pública: **no creada**.
- Versión OEIP: **sin cambios**.
- Despliegue: **no realizado**.
- Originales y microdatos: **conservados**; manifiesto actualizado.
