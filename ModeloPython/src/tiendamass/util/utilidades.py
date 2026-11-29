from pathlib import Path
from typing import TYPE_CHECKING
import unicodedata

if TYPE_CHECKING:
    from src.tiendamass.modelo.lista_productos import ListaProductos
    from src.tiendamass.modelo.producto import Producto

# Directorio base `src/` resuelto dinámicamente sin importar desde dónde se ejecute Python
BASE_SRC_DIR = Path(__file__).resolve().parents[2]
RECURSOS_DIR = BASE_SRC_DIR / "recursos"
VISTA_DIR = BASE_SRC_DIR / "tiendamass" / "vista"


def normalizar_texto(texto: str) -> str:
    """
    Normaliza una cadena eliminando tildes/diacríticos y convirtiendo a minúsculas.
    Ej: 'Lácteos' -> 'lacteos', 'Óscar Pérez' -> 'oscar perez'.
    """
    descompuesto = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(ch for ch in descompuesto if unicodedata.category(ch) != "Mn")


def resolver_ruta_recurso(ruta_o_nombre: str) -> Path:
    """Resuelve de forma segura la ruta hacia un archivo en src/recursos/."""
    candidato = Path(ruta_o_nombre)
    if candidato.is_absolute() and candidato.exists():
        return candidato
    en_recursos = RECURSOS_DIR / candidato.name
    if en_recursos.exists() or candidato.parent.name == "recursos" or len(candidato.parts) == 1:
        return en_recursos
    return BASE_SRC_DIR.parent / candidato


def obtener_ruta_logo() -> Path:
    """Devuelve la ruta absoluta al logotipo institucional de TiendaMass."""
    return VISTA_DIR / "logo_tiendamass.png"


class Utilidades:
    """Métodos auxiliares para trabajar con arreglos dinámicos (listas de Python)."""

    @staticmethod
    def convertir_a_arreglo(lista: "ListaProductos") -> list["Producto"]:
        """Retorna una copia superficial del arreglo dinámico de productos."""
        return list(lista.obtener_todos())
