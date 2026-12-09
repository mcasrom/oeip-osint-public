# OEIP — expedientes pendientes · 8-dic-2026

Estado: **ambos publicados el 8-dic-2026**; este documento conserva la ficha de viabilidad y los límites acordados. Sanidad (CIS 3574) ya estaba publicado.
Páginas: `https://oeip.pruebapublica.com/estudios/tic-ia-2026.html` y `https://oeip.pruebapublica.com/estudios/epa-3t-2026.html`.

## 2. IA: expectativas frente a utilización real

**Documento:** INE, *Encuesta TIC en los hogares 2026*, publicación 11-nov-2026.

**Datos citados:** 54,8 % de la población de 16–74 años usó IA generativa en los últimos tres meses; +16,9 pp respecto a 2025; brecha de uso por sexo de 1,1 pp; 70,9 % con habilidades digitales básicas o avanzadas.

**Cruce propuesto:** contrastar con el CIS 3586, que mide expectativas sobre robots y empleo.

**Viabilidad:**
- **Alta como comparación agregada**, si el INE publica tablas por edad, sexo y CCAA.
- **Media como cruce**: son dos encuestas distintas, con universos, fechas y preguntas diferentes. No hay enlace individual entre personas.
- **Baja para inferencia causal** o para presentarlo como “la IA cambia las expectativas”.

**Límites que hay que declarar:**
- TIC: **16–74 años**; CIS 3586: **18+**. No comparar sin ajuste o restricción de edad.
- “IA generativa” no es “robots” ni automatización industrial. Son tecnologías y preguntas distintas.
- La utilización es declarada en los últimos tres meses; las expectativas del CIS son una escala de opinión.
- Comprobar enunciado exacto, modo, base y disponibilidad de microdatos antes de cerrar la ficha.

**Tareas para mañana:**
1. Localizar ficha, nota de prensa y tablas INEbase; URL, fecha, SHA-256.
2. Confirmar si hay microdatos y si la variable de IA generativa es comparable por edad, sexo y territorio.
3. Extraer la tabla agregada y contrastarla con el dato de prensa.
4. Si no hay microdatos, limitar el expediente a comparación de agregados y decirlo.
5. No publicar una página hasta verificar fuente, base y límites.

**Decisión:** viable como **expediente descriptivo de dos capas**; no como estudio longitudinal ni como cruce individual.

## 3. Empleo: EPA, tercer trimestre de 2026

**Documento:** INE, *Encuesta de Población Activa*, tercer trimestre de 2026, publicación 27-oct-2026.

**Datos citados:** 22.852.600 ocupados; 2.591.200 desempleados; tasa de paro 10,18 %; +73.600 ocupados en el trimestre; +95.900 parados en el trimestre; +465.500 ocupados en el año.

**Viabilidad:**
- **Alta para el expediente agregado**: ocupación, paro, tasa, variación trimestral y anual.
- **Alta-media para microdatos**: EPA permite territorio, sector, temporalidad, jornada y hogares; hay que mapear variables y bases.
- **Media para “hogares con todos sus activos en paro”**: exige fichero de hogares/relaciones y tamaños muestrales suficientes; no es un cálculo trivial de una tabla.
- **No es un registro administrativo**: es una encuesta de hogares. Si se quieren registros administrativos, habría que añadir SEPE/Tesorería General de la Seguridad Social y declararlo aparte.

**Límites que hay que declarar:**
- Variaciones trimestrales y anuales no son series desestacionalizadas salvo que se use la tabla correspondiente.
- Ocupado/parado sigue definiciones EPA; no es “personas registradas en el paro”.
- Los cruces por hogar y territorio tienen bases pequeñas; no publicar rankings sin n.
- No mezclar la tasa de paro EPA con la del SEPE.

**Tareas para mañana:**
1. Localizar nota, tablas y microdatos de EPA 3T-2026; URL, fecha, SHA-256.
2. Verificar las cifras de titulares contra la tabla oficial.
3. Mapear variables: ocupados, parados, sector, temporalidad, CCAA, hogar.
4. Calcular primero el bloque agregado y la evolución; dejar vulnerabilidad de hogares como segunda fase.
5. Comprobar si el “empleo indefinido” y “hogares con todos los activos en paro” están disponibles con n suficiente.

**Decisión:** **viable**; es el más autocontenido de los dos y el que antes puede dar un expediente completo con datos propios.

## Orden recomendado

1. **Sanidad** (en curso/publicado).
2. **EPA 3T-2026**: más autocontenido y con microdatos; empezar por el bloque agregado y ampliar después.
3. **TIC + CIS 3586**: hacerlo solo como comparación agregada y con una nota metodológica explícita.

No abrir los expedientes 2 y 3 como páginas hasta tener fuente, base, ficha y hashes verificados.

## Cola editorial posterior · propuesta de 8-dic-2026

Esta lista queda anotada para los próximos expedientes. La cartera pública ya muestra las prioridades 1 y 2 en `/investigaciones.html`; no son análisis publicados ni tienen fecha comprometida. Antes de publicar cualquiera se exige fuente localizada, campo, muestra, base y hash.

| Prioridad | Investigación | Fuente de partida | Viabilidad | Estado |
|---:|---|---|---|---|
| 1 | Vivienda y desigualdad de acceso | CIS 3587 + INE | Muy alta | **En cartera · análisis pendiente.** Publicada la ficha de cartera en `/investigaciones.html`. CIS 3587 verificado. No duplicar `vivienda-2026`: aquel mide precios, renta y territorio; este debe mirar acceso, esfuerzo y percepción. |
| 2 | Empleo, precariedad y percepción económica | CIS 3587 + EPA | Muy alta | **En cartera · análisis pendiente.** Publicada la ficha de cartera en `/investigaciones.html`. No duplicar `epa-3t-2026`: la EPA ya cubre mercado laboral agregado; este expediente debe añadir precariedad y percepción declarada, sin cruce individual. |
| 3 | Pensiones y seguridad económica | Estudios CIS sobre pensiones + estadísticas oficiales | Pendiente de localizar expediente específico | **Pendiente · fuente por localizar.** Si no aparece un estudio CIS con pregunta, base y campo verificables, no se abre la ficha. |
| 4 | Sanidad y desigualdad de acceso | CIS 3574 + Barómetro Sanitario | Muy alta; ya analizado | **Cubierto.** `cis-3574` ya analiza acceso, esperas, primaria/especializada y público/privado. No reabrir como expediente duplicado; solo ampliar si hay datos nuevos de equidad territorial. |
| 5 | Inmigración y percepción social | CIS 3587 + estudios específicos del CIS | Alta, pero requiere localizar un estudio específico | **Pendiente · fuente por localizar.** No usar el CIS 3586 como si midiera inmigración; localizar el estudio específico y declarar universo, base y límites. |

### Reglas para esta cola

1. **Una fuente primaria por afirmación**: CIS, INE, Seguridad Social o el organismo que produzca el dato; una noticia de terceros no sustituye la ficha.
2. **CIS 3587 ya está verificado**: Barómetro de noviembre de 2026, 8.034 entrevistas, campo 10–17 nov, ±1,1 %, PDF y XLSX con SHA-256 en `data/raw/cis/3587/`. Verificado como documento, no como análisis publicado.
3. **No cruzar encuestas individualmente** si no comparten muestra; como máximo, comparación agregada con universos y preguntas declarados.
4. **No convertir percepción en causalidad** ni una diferencia descriptiva en una explicación.
5. **Sanidad no se duplica**: el expediente 3574 ya está publicado; una ampliación exige datos nuevos, no reescribir la misma lectura.
6. **Publicar solo tras ficha, hashes, tests y revisión editorial**. Hasta entonces, esta lista es una nota de trabajo.
