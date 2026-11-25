from src.tiendamass.modelo.cola_producto import ColaProducto


class NodoCategoria:
    """
    Nodo del Árbol Binario de Búsqueda (BST) de categorías.
    Se conserva como estructura arbórea explícita para soportar los recorridos
    InOrden, PreOrden y PostOrden del módulo de Gestión de Productos.
    """

    def __init__(self, nombre_categoria: str) -> None:
        self.nombre_categoria = nombre_categoria.strip()
        self.productos = ColaProducto()
        self.izquierda: NodoCategoria | None = None
        self.derecha: NodoCategoria | None = None

    @property
    def categoria(self) -> str:
        return self.nombre_categoria
