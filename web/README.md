# OEIP · shell editorial v0.2.1

Fuente local de la web pública. `web_public/` se genera y se despliega sin documentos internos.

## Ver

```bash
python3 -m http.server 8080 --directory web
```

Abrir `http://localhost:8080/`.

## Páginas

- `/` · Inicio
- `/estudios.html`
- `/estudios/cis-3586.html`
- `/evaluaciones.html`
- `/metodologia.html`
- `/datos.html`
- `/cambios.html`

## Regla

- Sin datos de evaluación.
- Sin resultados ficticios.
- Sin JSON electoral servido.
- El 3586 es contexto documental, no estimación electoral.
- El 3574 es análisis de salud pública.
- La web pública se genera con `scripts/make_public_web.py`.
