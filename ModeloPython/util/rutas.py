"""Resolución de rutas y utilidades de normalización de texto (Gia + Rai)."""

from pathlib import Path
import unicodedata


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIRECTORIO_RECURSOS = RAIZ_PROYECTO / "recursos"


def ruta_recurso(nombre: str) -> Path:
    """Devuelve la ruta absoluta de un archivo dentro de ``recursos/``."""
    candidato = Path(nombre)
    if candidato.is_absolute():
        return candidato
    return DIRECTORIO_RECURSOS / candidato.name


def normalizar_texto(texto: str) -> str:
    """Normaliza una cadena eliminando tildes y convirtiendo a minúsculas."""
    descompuesto = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(ch for ch in descompuesto if unicodedata.category(ch) != "Mn")
