"""Lectura de Word (.docx) -> lista de párrafos. Cross-platform (python-docx)."""
from __future__ import annotations

from pathlib import Path

import docx


def leer_parrafos(ruta: Path) -> list[str]:
    """Devuelve los párrafos no vacíos del .docx, preservando saltos suaves (\\n)."""
    documento = docx.Document(str(ruta))
    parrafos = []
    for p in documento.paragraphs:
        # p.text conserva los saltos de línea suaves (Shift+Enter) como '\n',
        # que el parser usa para separar nombre y bajada de cada unidad.
        if p.text.strip():
            parrafos.append(p.text)
    return parrafos
