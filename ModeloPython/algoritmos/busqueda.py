"""Algoritmos de búsqueda sobre arreglos dinámicos (aporte de Rai De La Cruz)."""

from modelo.entidades.producto import Producto
from util.rutas import normalizar_texto


class Busqueda:
    """Búsqueda secuencial O(n) y búsqueda binaria O(log n)."""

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
    def busqueda_binaria(
        productos_ordenados: list[Producto], id_buscado: int
    ) -> Producto | None:
        inicio = 0
        fin = len(productos_ordenados) - 1
        while inicio <= fin:
            medio = (inicio + fin) // 2
            id_actual = int(productos_ordenados[medio].id)
            if id_actual == id_buscado:
                return productos_ordenados[medio]
            if id_actual < id_buscado:
                inicio = medio + 1
            else:
                fin = medio - 1
        return None
