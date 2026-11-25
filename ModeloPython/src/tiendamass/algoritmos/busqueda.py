from src.tiendamass.modelo.producto import Producto
from src.tiendamass.util.utilidades import normalizar_texto


class Busqueda:
    """
    Algoritmos de búsqueda sobre arreglos dinámicos (list[Producto]).
    Conserva la lógica algorítmica del proyecto original (Secuencial O(n) y Binaria O(log n))
    aprovechando la indexación directa en O(1) de las listas de Python.
    """

    @staticmethod
    def busqueda_secuencial(
        productos: list[Producto], nombre_buscado: str
    ) -> Producto | None:
        objetivo = normalizar_texto(nombre_buscado)
        for producto in productos:
            if normalizar_texto(producto.nombre) == objetivo:
                return producto
        return None

    @staticmethod
    def busqueda_secuencial_por_id(
        productos: list[Producto], id_buscado: int
    ) -> Producto | None:
        for producto in productos:
            if producto.id == id_buscado:
                return producto
        return None

    @staticmethod
    def busqueda_binaria(
        productos_ordenados: list[Producto], id_buscado: int
    ) -> Producto | None:
        """Búsqueda binaria O(log n) en arreglo ordenado ascendentemente por ID."""
        inicio = 0
        fin = len(productos_ordenados) - 1

        while inicio <= fin:
            medio = (inicio + fin) // 2
            id_actual = productos_ordenados[medio].id

            if id_actual == id_buscado:
                return productos_ordenados[medio]
            if id_actual < id_buscado:
                inicio = medio + 1
            else:
                fin = medio - 1

        return None
