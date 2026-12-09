# Errata mínima · Informe externo OEIP (9-dic-2026)

**Versión:** v1.1-min · **Fecha:** 2026-12-09  
**Alcance:** correcciones factuales para incorporar al informe original. No sustituye el análisis completo ni el juicio editorial.

> **Nota de actualización (9-dic-2026).** El informe original se elaboró con copias del 7–9 de diciembre y no llegó a ver el sitio renderizado ni todas las páginas. Desde entonces se corrigieron la fecha, el contador de evaluaciones, las cifras de CIS 3574 y las etiquetas de Vivienda; además, el RSS es visible y el repositorio de código es público. Las afirmaciones que se corrigen abajo deben leerse con esta nota delante. El resto del informe se mantiene como lectura de la versión revisada, no como auditoría definitiva.

## 1. Correcciones que hay que incorporar

| Afirmación del informe | Corrección |
|---|---|
| «0 evaluaciones» | **0 evaluaciones del 29N**. Hay **1 evaluación electoral de 2023** (CIS 3411) y **1 evaluación metodológica**. |
| «0 estimaciones verificadas» | Hay estimaciones del 29N (CIS 3584); **ninguna está contrastada aún con el resultado oficial**. |
| «Repositorio aún privado» | El **código es público** en `github.com/mcasrom/oeip-osint-public`. El archivo completo con PDF, Excel y microdatos sigue privado por licencias de terceros. |
| «Sin RSS» | `rss.xml` existe, responde **200** y ahora está **enlazado en el pie**. |
| «Datos y Cambios son copias del 7-dic» | Ya incluyen el **9-dic**, las dos evaluaciones y las correcciones de esta versión. |
| «Sin aviso legal, glosario o política de correcciones» | Existen `privacidad.html` (con aviso legal), `glosario.html` y `metodologia.html#correcciones`. |
| «Fecha cabecera/pie contradictoria» | Corregida: la fecha de generación es única. La versión 0.4.0 se identifica como **publicada el 8-dic** y la página como **generada el 9-dic**. |
| «CIS 3574: 28,7 %, 140 días, bases 482/567» | Total ponderado **29,3 %**; espera **139,58 días**; bases **484/512** de la nota técnica y **482/567** del recálculo, declaradas. |
| «Mayoría relativa» y «familiaridad con la IA» | Sustituidos por **«52,7 % valora positivamente»** y **«conocimiento declarado»**. |
| «No es un problema de confianza en el médico» | Corregido: **P5A no mide confianza**, mide haber necesitado una consulta y no haber podido conseguirla. |
| «Sin mapa real» | La página de Vivienda incluye un **mapa coroplético estático** del IPV por CCAA. |
| «Sin gráficos compartibles» | Existe **`/tarjetas.html`** con seis PNG 1200×630, fuente y licencia. |

## 2. Estado actual que debe reflejar el informe

- **5 análisis publicados**.
- **1 evaluación electoral de 2023** (CIS 3411/23J).
- **1 evaluación metodológica** (CIS 3574).
- **0 evaluaciones del 29N**: faltan escrutinio oficial definitivo y candidaturas normalizadas.
- **Repo público de código** + repo privado de archivo.
- **RSS visible**, glosario, privacidad, aviso legal y política de correcciones.
- **Mapa y tarjetas** publicados.

## 3. Correcciones sobre la puntuación y los bloqueantes

- **«Valor entregado hoy: 4»** no se sostiene con «0 evaluaciones»: hay dos evaluaciones y estimaciones del 29N. La nota debe recalcularse; el 6,4 no debe presentarse como una medición objetiva.
- **«Los cinco bloqueantes»** ya no son cinco. Fecha, contador, CIS 3574 y etiquetas están corregidos; el repositorio público, el RSS y las páginas legales también. Quedan sobre todo:
  1. evaluación del 29N;
  2. revisión externa independiente.
- **«100–300 suscriptores»** es un objetivo irreal para el punto de partida: OEIP no tiene suscriptores externos propios y el blog tiene una base mínima. Un objetivo honesto es **10–25**.
- **«Correo directo a 15–20 politólogos»** requiere **autorización expresa y lista cerrada**; no es una acción automática.

## 4. Qué se mantiene del informe

Siguen siendo válidos, con matices:

- La evaluación del 29N es la pieza central que falta.
- El autor es único y no hay revisión externa.
- La trazabilidad y la separación entre dato, estimación y resultado son el punto fuerte.
- El hard launch debe esperar a la evaluación del 29N.
- El soft launch debe buscar correcciones y validadores, no alcance.

## 5. Cómo circularlo

Si el informe se envía fuera:

1. Anteponer esta errata o publicar una **v1.1** con la tabla de cambios.
2. No borrar la v1: conservarla como histórico.
3. Citar la web actual y los commits del repositorio, no solo las copias del 7-dic.
4. No presentar la nota 6,4 como una medición; es un juicio experto y debe recalcularse.

**No se ha enviado nada a terceros.** Esta errata es un documento de trabajo para actualizar el informe, no una comunicación externa.
