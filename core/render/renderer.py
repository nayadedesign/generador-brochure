"""Render core: JSON (contrato) -> HTML (Jinja2) -> PDF.

Selecciona la plantilla por (universidad, tipo) y la variante con/sin docentes.
No depende de ningún software de diseño.
"""
from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import pdf_engine

# Raíz del proyecto (.../generador-brochure)
RAIZ = Path(__file__).resolve().parents[2]
TEMPLATES = RAIZ / "templates"


# Términos compuestos de marca que nunca deben partirse entre líneas
# (REGLAS_VISUALES_UANDES 6.2).
_TERMINOS_NBSP = [
    "Marketing Digital", "Growth Marketing", "Business Intelligence",
    "Paid Media", "Inbound Marketing", "Data Science", "e-Commerce",
]


def _nbsp(texto: str) -> str:
    """Reemplaza el espacio interno de términos compuestos por non-breaking space."""
    if not texto:
        return texto
    for termino in _TERMINOS_NBSP:
        texto = texto.replace(termino, termino.replace(" ", " "))
    return texto


def _entorno_jinja() -> Environment:
    env = Environment(
        loader=FileSystemLoader([str(TEMPLATES), str(TEMPLATES / "_partials")]),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["nbsp"] = _nbsp
    return env


def ruta_plantilla(universidad: str, tipo: str) -> str:
    """Devuelve el nombre de la plantilla raíz para (universidad, tipo)."""
    return f"{universidad}/{tipo}/brochure.html"


def render_html(datos: dict) -> str:
    """Renderiza el contrato `datos` a HTML usando la plantilla correspondiente."""
    meta = datos["meta"]
    env = _entorno_jinja()
    plantilla = env.get_template(ruta_plantilla(meta["universidad"], meta["tipo"]))
    return plantilla.render(
        meta=meta,
        programa=datos["programa"],
        institucional=datos["institucional"],
        docentes=datos.get("docentes", []) if meta.get("incluye_docentes") else [],
        portada=datos.get("portada", {}),
        assets_url=(RAIZ / "assets").as_uri(),
    )


def generar_pdf(datos: dict, salida: Path, motor: str = "chromium") -> Path:
    """JSON -> HTML -> PDF. Devuelve la ruta del PDF."""
    html = render_html(datos)
    return pdf_engine.render_pdf(html, Path(salida), base_url=RAIZ, motor=motor)


def cargar_contrato(ruta_json: Path) -> dict:
    with open(ruta_json, encoding="utf-8") as f:
        return json.load(f)
