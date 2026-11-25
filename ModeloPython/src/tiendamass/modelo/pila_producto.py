from src.tiendamass.modelo.producto import Producto


class PilaProducto:
    """
    Pila LIFO para almacenar productos eliminados recientemente (permite deshacer).
    En Python se implementa directamente sobre un arreglo dinámico (list[Producto])
    usando append() y pop() en O(1) amortizado.
    """

    def __init__(self) -> None:
        self._pila: list[Producto] = []

    def apilar(self, producto: Producto) -> None:
        self._pila.append(producto)

    def desapilar(self) -> Producto | None:
        if self.esta_vacia():
            return None
        return self._pila.pop()

    def esta_vacia(self) -> bool:
        return len(self._pila) == 0

    def ver_ultimo_eliminado(self) -> Producto | None:
        return self._pila[-1] if self._pila else None

    def contar(self) -> int:
        return len(self._pila)
