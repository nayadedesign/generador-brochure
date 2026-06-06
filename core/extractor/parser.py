"""Lógica de parsing compartida: lista de párrafos -> contrato JSON.

Independiente del origen (Word o PDF). Reutiliza la estrategia de marcadores
probada en el proyecto anterior, pero produce el contrato nuevo
(schemas/brochure.schema.json) y soporta un número variable de cursos/unidades.

Marcadores que el documento debe respetar:
  - Párrafo 0: nombre del programa
  - "Hoja 5: ¿Por qué estudiar..."  -> bullets
  - "Hoja 6: ..."                   -> Descripción del programa / Resultado de aprendizaje / Dirigido a
  - "Hoja 7: Plan de estudio"       -> nombre + bajada por curso
  - "Hoja N–M"                      -> inicio de bloque de curso
       "Curso: <nombre>"
       "Descripción del curso"
       "Resultado de aprendizaje"
       "Hoja N: Unidades del curso"
       "Unidad K: <nombre>\\n<bajada>"   (nombre y bajada en el mismo párrafo, separados por salto suave)
"""
from __future__ import annotations

import re
import unicodedata


# ── utilidades de búsqueda ────────────────────────────────────────────────
def _idx(pars: list[str], marker: str) -> int:
    """Índice del primer párrafo que contiene `marker` (case-insensitive)."""
    m = marker.lower()
    for i, p in enumerate(pars):
        if m in p.lower():
            return i
    return -1


def _subseccion(pars: list[str], start_key: str, stop_keys: list[str]) -> list[str]:
    """Párrafos entre `start_key` (excluido) y el primero de `stop_keys`."""
    dentro = False
    out: list[str] = []
    for p in pars:
        if start_key.lower() in p.lower():
            dentro = True
            continue
        if dentro:
            if any(k.lower() in p.lower() for k in stop_keys):
                break
            if p.strip():
                out.append(p.strip())
    return out


def _slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t


def _limpiar_bullet(p: str) -> str:
    return re.sub(r"^[•\-\*\d]+[\.\)]*\s*", "", p).strip()


# ── parsing de un bloque de curso ─────────────────────────────────────────
def _parse_curso(block: list[str], orden: int) -> dict:
    nombre = ""
    for p in block:
        if p.lower().startswith("curso:"):
            nombre = p.split(":", 1)[1].strip()
            break

    descripcion = _subseccion(
        block, "Descripción del curso",
        ["Resultado de aprendizaje", "Resultados de aprendizaje", "Unidades", "Unidad 1"],
    )
    ra = _subseccion(
        block, "Resultado de aprendizaje",
        ["Unidades del curso", "Unidad 1", "Hoja"],
    )

    unidades: list[dict] = []
    dentro = False
    for p in block:
        if "unidades del curso" in p.lower():
            dentro = True
            continue
        if not dentro:
            continue
        # nombre y bajada en el mismo párrafo, separados por salto suave (\n o \v)
        partes = re.split(r"[\n\v]", p, maxsplit=1)
        cabeza = partes[0].strip()
        bajada = partes[1].strip() if len(partes) > 1 else ""
        m = re.match(r"^Unidad\s+(\d+)\s*:\s*(.+)$", cabeza)
        if m:
            unidades.append({
                "id": f"u{len(unidades) + 1:02d}",
                "orden": len(unidades) + 1,
                "nombre": m.group(2).strip(),
                "bajada": bajada,
            })

    return {
        "id": f"c{orden:02d}",
        "orden": orden,
        "nombre": nombre,
        "bajada_plan_estudio": "",
        "descripcion": descripcion,
        "resultado_aprendizaje": " ".join(ra).strip(),
        "imagen": {"prompt": "", "archivo": None, "motor": "gemini-nano-banana", "estado": "pendiente"},
        "unidades": unidades,
    }


# ── parser principal ──────────────────────────────────────────────────────
def parsear(pars: list[str], meta: dict, institucional: dict | None = None) -> dict:
    """Convierte la lista de párrafos en el contrato. `meta` debe traer al menos
    universidad, tipo y, opcionalmente, area/id/incluye_docentes."""
    pars = [p.strip() for p in pars if p and p.strip()]
    if not pars:
        raise ValueError("El documento no tiene contenido legible.")

    nombre = pars[0].strip()

    # ¿Por qué estudiar? (entre Hoja 5 y Hoja 6)
    i5, i6 = _idx(pars, "Hoja 5"), _idx(pars, "Hoja 6")
    bullets: list[str] = []
    if i5 != -1:
        fin = i6 if i6 != -1 else len(pars)
        for p in pars[i5 + 1:fin]:
            t = _limpiar_bullet(p)
            if t and "¿por qué" not in t.lower() and not t.lower().startswith("hoja"):
                bullets.append(t)

    # Hoja 6: descripción / RA / dirigido a
    i7 = _idx(pars, "Hoja 7")
    h6 = [p for p in pars[i6 + 1:i7] if p.strip()] if i6 != -1 else []
    descripcion = [p for p in _subseccion(
        h6, "Descripción del programa",
        ["Resultado de aprendizaje", "Resultados de aprendizaje", "Dirigido a"],
    ) if p.lower() != nombre.lower()]
    ra_prog = _subseccion(h6, "Resultado de aprendizaje", ["Dirigido a", "Hoja"])
    dirigido = _subseccion(h6, "Dirigido a", ["Hoja", "Arancel"])

    # Hoja 7: plan de estudio (nombre + bajada alternados)
    primer_curso = _idx(pars, "Hoja 11")
    if primer_curso == -1:
        primer_curso = next(
            (i for i, p in enumerate(pars) if re.match(r"^Hoja\s+\d+\s*[–\-]\s*\d+$", p.strip())),
            len(pars),
        )
    plan = [p for p in pars[i7 + 1:primer_curso]
            if "plan de estudio" not in p.lower() and "malla" not in p.lower()] if i7 != -1 else []
    plan_pares: list[tuple[str, str]] = []
    k = 0
    while k < len(plan) - 1:
        nom, baj = plan[k].strip(), plan[k + 1].strip()
        if len(baj) > 20 and not baj.lower().startswith("hoja"):
            plan_pares.append((nom, baj))
            k += 2
        else:
            k += 1

    # Bloques de curso, delimitados por marcadores "Hoja N–M"
    marcadores = [i for i, p in enumerate(pars) if re.match(r"^Hoja\s+\d+\s*[–\-]\s*\d+$", p.strip())]
    cursos: list[dict] = []
    for j, ini in enumerate(marcadores):
        fin = marcadores[j + 1] if j + 1 < len(marcadores) else len(pars)
        i19 = _idx(pars, "Hoja 19")
        if j + 1 == len(marcadores) and i19 != -1:
            fin = i19
        curso = _parse_curso(pars[ini:fin], orden=j + 1)
        if j < len(plan_pares):
            curso["bajada_plan_estudio"] = plan_pares[j][1]
        cursos.append(curso)

    contrato = {
        "meta": {
            "version": meta.get("version", "2026"),
            "universidad": meta["universidad"],
            "tipo": meta["tipo"],
            "area": meta.get("area", "negocios"),
            "id": meta.get("id") or f"{meta['tipo']}-{_slug(nombre)}",
            "fecha_actualizacion": meta.get("fecha_actualizacion", ""),
            "incluye_docentes": bool(meta.get("incluye_docentes", False)),
            "fuente_origen": meta.get("fuente_origen", ""),
            "notas": "Generado automáticamente desde documento.",
        },
        "programa": {
            "nombre": nombre,
            "por_que_estudiar": bullets,
            "presentacion": {
                "titulo": "Presentación del diplomado" if meta["tipo"] == "diplomado" else "Presentación del curso",
                "descripcion": descripcion,
                "resultado_aprendizaje": " ".join(ra_prog).strip(),
                "dirigido_a": dirigido,
            },
            "cursos": cursos,
        },
        "institucional": institucional or {
            "arancel": {"valor": 0, "moneda": "UF"},
            "contacto": {"telefono": "", "email": ""},
            "sence": {"aplica": False, "codigo": ""},
            "directora": {"nombre": "", "cargo": "Directora del programa", "palabras": ""},
        },
        "portada": {
            "imagen": {"prompt": "", "archivo": None, "motor": "gemini-nano-banana", "estado": "pendiente"},
        },
    }
    return contrato
