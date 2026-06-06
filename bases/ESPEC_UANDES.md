# Sistema de diseño — UANDES Online (extraído del brochure real)

Fuente de verdad: `bases/Marketing Digital & e-Commerc.pdf` (23 páginas, aprobado).
Render de referencia: `bases/_ref_render/ref_NN.png` (generado con pymupdf).

## Tokens
- **Tamaño de página:** Carta / Letter — 216×279 mm (612×792 pt).
- **Colores:**
  - Rojo primario `#AF001E`
  - Rojo oscuro (headers de tarjeta, sombras) `#75001F`
  - Navy (cajas de título, texto de titulares) `#1D222C`
  - Off-white (diagramas, notas) `#F3F3F3`
  - Texto `#222` / `#333`
- **Tipografía:** **DM Sans** (titulares 700, cuerpo 400, "Unidad N" italic). Gratis en
  Google Fonts. El wordmark original usa DIN Next LT Pro (comercial) → se aproxima con DM Sans.
- **Cuerpo de texto:** justificado en descripción, metodología y cursos.

## Componentes
- **Topbar:** wordmark `uandes ›online` (izq) + sello UANDES y "Universidad de los Andes" (der).
- **Número de página:** caja roja `#AF001E`, texto blanco, esquina inferior derecha. Por
  contador CSS (soporta nº variable de cursos). No aparece en portada ni contraportada.
- **Banner de sección:** rojo con patrón geométrico a la derecha. Título blanco a la izquierda.
- **Caja de título:** navy (por qué online) o roja (requisitos, SENCE), esquinas redondeadas.
- **Cards rojas sólidas:** "por qué online" (2×3), razones (pág 5), plan de estudio (pág 7).
- **Tarjeta de unidad (dos tonos):** header `#75001F` con "Unidad N" en itálica + cuerpo
  `#AF001E` con título y bajada. Esquinas rectas. Grilla de 3 columnas, fondo blanco.
- **Patrón geométrico:** cuartos de círculo + rectángulos en `#AF001E`/`#75001F`. Macro
  `geo(cols, rows)`. Portada (banda superior) y contraportada (página completa).

## Estructura de páginas (diplomado)
1 Portada · 2 Directora · 3 UANDES · 4 ¿Por qué online? · 5 ¿Por qué este diplomado? ·
6 Descripción + RA + Dirigido a · 7 Plan de estudio · 8 Metodología (+diagrama) ·
9 Siempre acompañado · 10 Certificado · 11–18 Cursos (intro + unidades por curso) ·
[Docentes si aplica] · 19 Requisitos · 20 SENCE (si aplica) · 21 Información general ·
22 Contáctanos · 23 Contraportada.

## Pendientes de fidelidad (no bloqueantes)
- RA en página de unidades: en el original va a 2 columnas; actual a 1.
- Ajuste fino de proporciones de banda de portada y altos de foto por página.
- (Resueltos: logos, patrón geométrico y fotos ahora usan los assets reales de bases/Links.)

## Inventario de assets reales (NO recrear — usar tal cual)
Fuente original: `bases/Links/`. Copiados y renombrados a `assets/`.

**Marca UANDES** (`assets/img/uandes/`, fijos para todo brochure UANDES):
- `patron-geometrico.jpeg` — patrón geométrico oficial (portada, banners, contraportada).
- `wordmark-dark.png` / `wordmark-white.png` — "uandes ›online".
- `logo-uandes-dark.png` / `logo-uandes-white.png` — sello + "Universidad de los Andes".
- `cobranding-horizontal.png` — lockup uandes online | UANDES (contraportada).
- `cobranding.png`, `uandes-postgrados-white.png` — variantes de logo.
- `certificado-mockup.png` — diploma (pág 10).
- `piramide.jpg` — edificio/pirámide UANDES (pág 3).
- `icono-whatsapp.png`, `icono-2.png` — íconos de contacto.
- `secciones/` — fotos stock fijas: acompanado, requisitos, sence, info, contacto.

**Programa** (`assets/img/programa-<id>/`, específicas; en F3 las genera IA):
- `portada.jpg`, `directora.jpg`, `curso-1..4.jpg`, `porque-estudiar.jpg`, `plan-estudio.jpg`.
Estas se referencian desde el CONTRATO (portada.imagen, curso.imagen, directora.foto).

REGLA: el patrón geométrico es una IMAGEN (`patron-geometrico.jpeg`), nunca se recrea con SVG/CSS.
