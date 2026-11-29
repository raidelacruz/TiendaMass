"""Resolución de rutas de recursos relativa al proyecto."""

from pathlib import Path


DIRECTORIO_PROYECTO = Path(__file__).resolve().parents[1]
DIRECTORIO_RECURSOS = DIRECTORIO_PROYECTO / "recursos"


def ruta_recurso(nombre: str) -> Path:
    """Devuelve la ruta absoluta de un recurso del proyecto."""
    return DIRECTORIO_RECURSOS / nombre
