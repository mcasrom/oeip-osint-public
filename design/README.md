# OEIP · identidad visual

Mockup de alta fidelidad aprobado. Ya existe una versión local en `web/index.html`, sin datos de evaluación y con `noindex,nofollow`.

## Archivos

- `mockup.html` — página navegable, responsive, sin dependencias externas.
- `mockup-desktop.png` — captura completa de escritorio, **1440 × 3240**.
- `mockup-mobile.png` — captura completa de móvil, **390 × 5415**.
- `README.md` — esta guía.

## Cómo visualizarlo

Desde la raíz del proyecto:

```bash
python3 -m http.server 8080 --directory design
```

Abrir:

```text
http://localhost:8080/mockup.html
```

También se puede abrir directamente `design/mockup.html` en el navegador.

## Dirección

- **Azul petróleo:** `#123c46`
- **Blanco cálido:** `#f7f2e8`
- **Grafito:** `#1e292d`
- **Ámbar:** `#d99532`
- Tipografía de sistema, cifras tabulares.
- Estética de expediente: rejilla, fichas, reglas finas y estados.
- Sin fotos, sin ilustraciones genéricas, sin apariencia de portal de noticias.

## Regla de estado

Mientras no haya estimaciones y resultados verificados:

> **Investigación en curso · Evaluación no disponible**

No se dibujan series ni comparaciones que aparenten resultados.

## Revisión solicitada

1. Identidad propia dentro de Prueba Pública.
2. Comprensión del propósito en la primera pantalla.
3. Que el estado vacío se lea como rigor, no como web incompleta.
4. Jerarquía, legibilidad, contraste y adaptación móvil.
5. CTA claros: **Ver método**, **Explorar evaluaciones · en preparación**, **Ver estado**.
6. Navegación móvil mediante el menú **Secciones**.
7. Sin datos, porcentajes, gráficos ni evaluaciones ficticias.

## Siguiente paso

No convertir todavía a web definitiva. Primero revisar y aprobar este mockup.

Después:

1. Validar identidad y jerarquía.
2. Convertir el mockup en HTML/CSS estático.
3. Conectar solo datos `verified`.
4. Publicar cuando exista la primera evaluación reproducible.
