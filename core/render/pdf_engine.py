"""Capa de motor HTML -> PDF, intercambiable.

El resto de la app NO sabe qué motor se usa: pide `render_pdf(html, out, base_url)`
y este módulo decide. En la Fase 2 se evalúan ambos motores con una página real
del brochure y se fija el ganador en config/settings.json -> render.motor.

Motores soportados:
  - "chromium"   : Playwright + Chromium headless. Máxima fidelidad de CSS moderno.
  - "weasyprint" : WeasyPrint. Liviano, control fino de CSS Paged Media.

Ninguno depende de software de diseño (InDesign/Illustrator/Canva).
"""
from __future__ import annotations

from pathlib import Path


class MotorNoDisponible(RuntimeError):
    """El motor pedido no está instalado en este entorno."""


def render_pdf(html: str, salida: Path, base_url: Path, motor: str = "chromium") -> Path:
    """Renderiza `html` a un PDF en `salida`.

    `base_url` es la carpeta raíz para resolver rutas relativas (CSS, fuentes,
    imágenes). Devuelve la ruta del PDF generado.
    """
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    motor = motor.lower()
    if motor == "chromium":
        return _render_chromium(html, salida, Path(base_url))
    if motor == "weasyprint":
        return _render_weasyprint(html, salida, Path(base_url))
    raise ValueError(f"Motor desconocido: {motor!r}. Usa 'chromium' o 'weasyprint'.")


def motores_disponibles() -> dict[str, bool]:
    """Devuelve qué motores están instalados, para el spike de comparación."""
    disponibles = {}
    # WeasyPrint puede fallar con OSError (faltan libs nativas), no solo ImportError.
    for nombre, modulo in (("chromium", "playwright"), ("weasyprint", "weasyprint")):
        try:
            __import__(modulo)
            disponibles[nombre] = True
        except Exception:
            disponibles[nombre] = False
    return disponibles


def _render_chromium(html: str, salida: Path, base_url: Path) -> Path:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:  # pragma: no cover
        raise MotorNoDisponible(
            "Playwright no está instalado. Ejecuta:\n"
            "  .venv/bin/pip install playwright && .venv/bin/playwright install chromium"
        ) from exc

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        # base_url permite que el HTML use rutas relativas a la raíz del proyecto.
        page.goto(base_url.resolve().as_uri() + "/")
        page.set_content(html, wait_until="networkidle")
        # El tamaño de página y márgenes los define el CSS @page (prefer_css_page_size).
        page.pdf(path=str(salida), print_background=True, prefer_css_page_size=True)
        browser.close()
    return salida


def _render_weasyprint(html: str, salida: Path, base_url: Path) -> Path:
    try:
        from weasyprint import HTML
    except ImportError as exc:  # pragma: no cover
        raise MotorNoDisponible(
            "WeasyPrint no está instalado. Ejecuta:\n"
            "  .venv/bin/pip install weasyprint\n"
            "(en macOS además: brew install pango cairo gdk-pixbuf libffi)"
        ) from exc

    HTML(string=html, base_url=str(base_url.resolve())).write_pdf(str(salida))
    return salida
