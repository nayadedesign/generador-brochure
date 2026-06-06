# Generador de Brochures Académicos

App **autónoma** que genera brochures académicos en PDF a partir de un documento
de contenido (Word/PDF), **sin depender de ningún software de diseño** (nada de
InDesign, Illustrator, Canva). Toda la maquetación ocurre dentro de la app vía
**HTML/CSS → PDF**.

La operadora del sistema es **diseñadora gráfica, sin experiencia en programación**:
Claude Code construye y mantiene el sistema; ella lo opera mediante las skills.

## Decisiones de arquitectura (no cambiar sin acuerdo)
- **Sin software de diseño.** El usuario final solo abre el ejecutable.
- **Plantillas propias en HTML/CSS** (CSS Paged Media) renderizadas a PDF.
- **Cross-platform** (Mac + Windows). Motor PDF intercambiable: `chromium` (Playwright)
  o `weasyprint`. Se fija en `config/settings.json` tras el spike de Fase 2.
- **El JSON es el contrato único** entre extracción y maquetación
  (`schemas/brochure.schema.json`). UANDES y UDEP comparten contenido, **no** diseño.
- Variantes: universidad (uandes/udep) × tipo (diplomado/curso) × con/sin docentes.
- Modos: **crear** (contrato nuevo → render) y **actualizar** (cambiar datos → re-render).

## Estructura
- `core/extractor/` — Word/PDF → JSON
- `core/render/` — JSON → HTML (Jinja2) → PDF (`pdf_engine.py` = motor intercambiable)
- `core/images/` — generación IA (Gemini/Nano Banana)
- `core/exporter/` — entregable final
- `core/validador.py` — valida contra el schema
- `templates/<universidad>/<tipo>/` — plantillas HTML/CSS + `_partials/`
- `assets/` — fuentes de marca, logos, imágenes (generadas en `assets/img/generadas/`)
- `app/` — GUI (PySide6) + orquestador (Fase 4)
- `schemas/`, `data/`, `output/`, `reportes/`, `config/`

## Comandos
```bash
# Activar entorno
source .venv/bin/activate            # o usa .venv/bin/python directamente

# Validar un contrato
.venv/bin/python -m core.validador data/<id>.json

# Generar PDF (requiere motor instalado — ver Fase 2)
.venv/bin/python -c "from core.render import renderer; renderer.generar_pdf(renderer.cargar_contrato('data/<id>.json'),'output/<id>.pdf',motor='chromium')"
```

## Skills (interfaz de operación)
`/extraer` · `/generar` · `/generar-imagenes` · `/validar` · `/exportar`

## Subagentes
`maquetador-html` · `extractor-contenido` · `imagen-ia` · `qa-brochure`

## Estado: Fase 0 completa
Hecho: estructura, venv, contrato JSON, render core + validador, skills y agentes.
Siguiente: **Fase 1** (extractor Word/PDF → JSON) y **Fase 2** (plantilla UANDES
diplomado + spike de motor PDF). Ver `PLAN.md`.

## Referencia: proyecto anterior
`/Users/nayadereyes/Desktop/brochure-automatizado/` — versión basada en InDesign
(obsoleta para este enfoque). Útil solo como referencia del extractor de Word
(`scripts/01_extract_word.py`) y del contenido del caso piloto.
