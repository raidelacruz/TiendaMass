"""Algoritmos clásicos de ordenamiento sobre arreglos dinámicos (aporte de Rai De La Cruz)."""

from modelo.entidades.producto import Producto
from util.rutas import normalizar_texto


class Ordenamiento:
    """Bubble Sort, Selection Sort, QuickSort y MergeSort sobre list[Producto]."""

    @staticmethod
    def burbuja_por_precio(productos: list[Producto]) -> None:
        n = len(productos)
        for i in range(n - 1):
            intercambio = False
            for j in range(n - i - 1):
                if productos[j].precio > productos[j + 1].precio:
                    productos[j], productos[j + 1] = productos[j + 1], productos[j]
                    intercambio = True
            if not intercambio:
                break

    @staticmethod
    def quicksort_por_nombre(
        productos: list[Producto], inicio: int = 0, fin: int | None = None
    ) -> None:
        if not productos:
            return
        if fin is None:
            fin = len(productos) - 1
        if inicio < fin:
            piv = Ordenamiento._particionar_nombre(productos, inicio, fin)
            Ordenamiento.quicksort_por_nombre(productos, inicio, piv - 1)
            Ordenamiento.quicksort_por_nombre(productos, piv + 1, fin)

    @staticmethod
    def _particionar_nombre(productos: list[Producto], inicio: int, fin: int) -> int:
        pivote = normalizar_texto(productos[fin].nombre)
        i = inicio - 1
        for j in range(inicio, fin):
            if normalizar_texto(productos[j].nombre) <= pivote:
                i += 1
                productos[i], productos[j] = productos[j], productos[i]
        productos[i + 1], productos[fin] = productos[fin], productos[i + 1]
        return i + 1

    @staticmethod
    def quicksort_por_id(
        productos: list[Producto], inicio: int = 0, fin: int | None = None
    ) -> None:
        if not productos:
            return
        if fin is None:
            fin = len(productos) - 1
        if inicio < fin:
            piv = Ordenamiento._particionar_id(productos, inicio, fin)
            Ordenamiento.quicksort_por_id(productos, inicio, piv - 1)
            Ordenamiento.quicksort_por_id(productos, piv + 1, fin)

    @staticmethod
    def _particionar_id(productos: list[Producto], inicio: int, fin: int) -> int:
        pivote = int(productos[fin].id)
        i = inicio - 1
        for j in range(inicio, fin):
            if int(productos[j].id) <= pivote:
                i += 1
                productos[i], productos[j] = productos[j], productos[i]
        productos[i + 1], productos[fin] = productos[fin], productos[i + 1]
        return i + 1

    @staticmethod
    def mergesort_por_precio(productos: list[Producto]) -> list[Producto]:
        if len(productos) <= 1:
            return list(productos)
        medio = len(productos) // 2
        izq = Ordenamiento.mergesort_por_precio(productos[:medio])
        der = Ordenamiento.mergesort_por_precio(productos[medio:])
        res: list[Producto] = []
        i = j = 0
        while i < len(izq) and j < len(der):
            if izq[i].precio <= der[j].precio:
                res.append(izq[i])
                i += 1
            else:
                res.append(der[j])
                j += 1
        res.extend(izq[i:])
        res.extend(der[j:])
        return res
