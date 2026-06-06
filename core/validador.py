"""Validación del contrato JSON contra el schema.

El JSON es el contrato: si es válido, el resto del pipeline funciona.
Validar antes de renderizar es crítico.
"""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft7Validator

RAIZ = Path(__file__).resolve().parents[1]
SCHEMA = RAIZ / "schemas" / "brochure.schema.json"


def cargar_schema() -> dict:
    with open(SCHEMA, encoding="utf-8") as f:
        return json.load(f)


def validar(datos: dict) -> list[str]:
    """Devuelve una lista de errores legibles (vacía si el contrato es válido)."""
    validator = Draft7Validator(cargar_schema())
    errores = []
    for err in sorted(validator.iter_errors(datos), key=lambda e: list(e.path)):
        ubicacion = " -> ".join(str(p) for p in err.path) or "(raíz)"
        errores.append(f"[{ubicacion}] {err.message}")
    return errores


def validar_archivo(ruta_json: Path) -> list[str]:
    with open(ruta_json, encoding="utf-8") as f:
        return validar(json.load(f))


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Uso: python -m core.validador <ruta.json>")
        sys.exit(2)
    errs = validar_archivo(Path(sys.argv[1]))
    if not errs:
        print("✅ Contrato válido.")
    else:
        print(f"❌ {len(errs)} error(es):")
        for e in errs:
            print("  -", e)
        sys.exit(1)
