"""Lectura de PDF -> lista de párrafos (best-effort).

El PDF no tiene estructura de párrafos como el Word; se extrae texto por página
y se agrupa por líneas. Funciona mejor con PDFs de texto (no escaneados) que
respeten los mismos marcadores ('Hoja N', 'Curso:', 'Unidad N:').
"""
from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


def leer_parrafos(ruta: Path) -> list[str]:
    lector = PdfReader(str(ruta))
    parrafos: list[str] = []
    for pagina in lector.pages:
        texto = pagina.extract_text() or ""
        for linea in texto.splitlines():
            if linea.strip():
                parrafos.append(linea.strip())
    return parrafos
