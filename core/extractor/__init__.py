"""Extractor: documento (Word/PDF) -> contrato JSON validado.

Punto de entrada del paquete. Despacha por extensión y delega el parsing a
`parser.parsear`. Cross-platform (no usa win32com).
"""
from __future__ import annotations

import json
from pathlib import Path

from . import parser, pdf_extractor, word_extractor


def extraer(
    ruta: str | Path,
    universidad: str,
    tipo: str,
    *,
    area: str = "negocios",
    incluye_docentes: bool = False,
    id: str | None = None,
    institucional: dict | None = None,
    version: str = "2026",
) -> dict:
    """Lee el documento y devuelve el contrato (dict). No escribe a disco."""
    ruta = Path(ruta)
    ext = ruta.suffix.lower()
    if ext == ".docx":
        parrafos = word_extractor.leer_parrafos(ruta)
    elif ext == ".pdf":
        parrafos = pdf_extractor.leer_parrafos(ruta)
    else:
        raise ValueError(f"Formato no soportado: {ext}. Usa .docx o .pdf.")

    meta = {
        "version": version,
        "universidad": universidad,
        "tipo": tipo,
        "area": area,
        "id": id,
        "incluye_docentes": incluye_docentes,
        "fuente_origen": str(ruta),
    }
    return parser.parsear(parrafos, meta, institucional=institucional)


def extraer_a_json(ruta, universidad, tipo, salida: str | Path, **kwargs) -> Path:
    """Extrae y guarda el contrato en `salida`. Devuelve la ruta."""
    contrato = extraer(ruta, universidad, tipo, **kwargs)
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(contrato, f, ensure_ascii=False, indent=2)
    return salida
