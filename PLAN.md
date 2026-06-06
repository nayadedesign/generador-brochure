# Plan de construcción

Sistema autónomo de generación de brochures (HTML/CSS → PDF, sin software de diseño).

| Fase | Contenido | Skills/Agentes | Estado |
|------|-----------|----------------|--------|
| **0. Fundaciones** | Estructura, venv, JSON schema, render core, validador, skills y agentes | (init) | ✅ Hecho |
| **1. Extractor** | Word/PDF → JSON por universidad/tipo | `/extraer`, `extractor-contenido` | ✅ Hecho |
| **2. Plantilla + render** | HTML/CSS UANDES diplomado + spike → **Chromium** | `/generar`, `maquetador-html` | ✅ Hecho |
| **3. Imágenes IA** | Pipeline Gemini/Nano Banana + estados + revisión | `/generar-imagenes`, `imagen-ia` | ⬜ Siguiente |
| **4. App ejecutable** | GUI con selectores + orquestador + empaquetado .app/.exe | (app/) | ⬜ |
| **5. Expansión** | UDEP, cursos, variante con/sin docentes | (extiende plantillas) | ⬜ |
| **6. Exportar + QA** | PDF final + reporte | `/exportar`, `/validar`, `qa-brochure` | ⬜ |

## Selección del usuario (definida)
- Universidad: UANDES / UDEP
- Tipo: Diplomado / Curso
- Acción: Crear nuevo / Actualizar (= re-render con datos nuevos)
- Variante: con / sin docentes

## Decisiones tomadas
- **Motor PDF = Chromium (Playwright)** — spike Fase 2. WeasyPrint descartado por
  requerir libs nativas (pango/libgobject) inviables cross-platform. Fijado en
  `config/settings.json`.
