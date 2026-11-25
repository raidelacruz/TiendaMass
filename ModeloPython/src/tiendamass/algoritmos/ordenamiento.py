from src.tiendamass.modelo.producto import Producto


class Ordenamiento:
    """
    Algoritmos clásicos de ordenamiento sobre arreglos dinámicos (list[Producto]):
    - Bubble Sort por precio: O(n^2)
    - Selection Sort por precio: O(n^2)
    - QuickSort por nombre / por ID: O(n log n) promedio
    - MergeSort por precio: O(n log n) garantizado
    """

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
    def seleccion_por_precio(productos: list[Producto]) -> None:
        n = len(productos)
        for i in range(n - 1):
            min_idx = i
            for j in range(i + 1, n):
                if productos[j].precio < productos[min_idx].precio:
                    min_idx = j
            if min_idx != i:
                productos[i], productos[min_idx] = productos[min_idx], productos[i]

    @staticmethod
    def quicksort_por_nombre(
        productos: list[Producto], inicio: int = 0, fin: int | None = None
    ) -> None:
        if not productos:
            return
        if fin is None:
            fin = len(productos) - 1
        if inicio < fin:
            pivote_idx = Ordenamiento._particionar_nombre(productos, inicio, fin)
            Ordenamiento.quicksort_por_nombre(productos, inicio, pivote_idx - 1)
            Ordenamiento.quicksort_por_nombre(productos, pivote_idx + 1, fin)

    @staticmethod
    def _particionar_nombre(productos: list[Producto], inicio: int, fin: int) -> int:
        pivote = productos[fin].nombre.lower()
        i = inicio - 1
        for j in range(inicio, fin):
            if productos[j].nombre.lower() <= pivote:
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
            pivote_idx = Ordenamiento._particionar_id(productos, inicio, fin)
            Ordenamiento.quicksort_por_id(productos, inicio, pivote_idx - 1)
            Ordenamiento.quicksort_por_id(productos, pivote_idx + 1, fin)

    @staticmethod
    def _particionar_id(productos: list[Producto], inicio: int, fin: int) -> int:
        pivote = productos[fin].id
        i = inicio - 1
        for j in range(inicio, fin):
            if productos[j].id <= pivote:
                i += 1
                productos[i], productos[j] = productos[j], productos[i]
        productos[i + 1], productos[fin] = productos[fin], productos[i + 1]
        return i + 1

    @staticmethod
    def mergesort_por_precio(productos: list[Producto]) -> list[Producto]:
        if len(productos) <= 1:
            return list(productos)
        medio = len(productos) // 2
        izquierda = Ordenamiento.mergesort_por_precio(productos[:medio])
        derecha = Ordenamiento.mergesort_por_precio(productos[medio:])
        return Ordenamiento._combinar_precio(izquierda, derecha)

    @staticmethod
    def _combinar_precio(
        izquierda: list[Producto], derecha: list[Producto]
    ) -> list[Producto]:
        resultado: list[Producto] = []
        i = j = 0
        while i < len(izquierda) and j < len(derecha):
            if izquierda[i].precio <= derecha[j].precio:
                resultado.append(izquierda[i])
                i += 1
            else:
                resultado.append(derecha[j])
                j += 1
        resultado.extend(izquierda[i:])
        resultado.extend(derecha[j:])
        return resultado
