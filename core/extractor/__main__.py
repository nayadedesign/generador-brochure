"""CLI del extractor.

Ejemplo:
  .venv/bin/python -m core.extractor \\
      --doc "input/Diplomado.docx" --universidad uandes --tipo diplomado \\
      --area negocios --salida data/mi-diplomado.json
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import extraer_a_json
from .. import validador


def main() -> int:
    ap = argparse.ArgumentParser(description="Extrae un Word/PDF al contrato JSON del brochure.")
    ap.add_argument("--doc", required=True, help="Ruta del documento (.docx o .pdf).")
    ap.add_argument("--universidad", required=True, choices=["uandes", "udep"])
    ap.add_argument("--tipo", required=True, choices=["diplomado", "curso"])
    ap.add_argument("--area", default="negocios")
    ap.add_argument("--incluye-docentes", action="store_true")
    ap.add_argument("--id", default=None)
    ap.add_argument("--salida", required=True, help="Ruta del JSON de salida.")
    args = ap.parse_args()

    salida = extraer_a_json(
        args.doc, args.universidad, args.tipo, args.salida,
        area=args.area, incluye_docentes=args.incluye_docentes, id=args.id,
    )
    print(f"📄 Contrato guardado en: {salida}")

    errores = validador.validar_archivo(salida)
    if errores:
        print(f"⚠️  {len(errores)} problema(s) de validación:")
        for e in errores:
            print("   -", e)
        return 1
    print("✅ Contrato válido contra el schema.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
