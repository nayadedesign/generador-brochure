"""Genera PNGs de cada página del brochure para inspección visual.

Útil porque en macOS sin poppler no se puede rasterizar el PDF directamente.
Usa Chromium (Playwright) para capturar cada elemento `.page` del HTML.
"""
from __future__ import annotations

from pathlib import Path

from . import renderer

RAIZ = Path(__file__).resolve().parents[2]


def generar_previews(datos: dict, carpeta: Path, escala: int = 1) -> list[Path]:
    """Captura cada `.page` del brochure como PNG. Devuelve las rutas."""
    from playwright.sync_api import sync_playwright

    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    html = renderer.render_html(datos)
    rutas: list[Path] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=escala)
        page.goto(RAIZ.as_uri() + "/")
        page.set_content(html, wait_until="networkidle")
        for i, el in enumerate(page.query_selector_all(".page"), 1):
            destino = carpeta / f"pg_{i:02d}.png"
            el.screenshot(path=str(destino))
            rutas.append(destino)
        browser.close()
    return rutas
