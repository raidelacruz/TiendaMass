from src.tiendamass.algoritmos.ordenamiento import Ordenamiento
from src.tiendamass.modelo.producto import Producto


class ColaProducto:
    """
    Colección FIFO de productos asociada a una categoría del Árbol Binario.
    En Python utiliza un arreglo dinámico (list[Producto]) en lugar de NodoProducto,
    simplificando copias, recorridos e indexación para ordenamiento.
    """

    def __init__(self) -> None:
        self.productos: list[Producto] = []

    def agregar_producto(self, producto: Producto) -> None:
        for idx, existente in enumerate(self.productos):
            if existente.id == producto.id:
                self.productos[idx] = producto
                return
        self.productos.append(producto)

    def eliminar_producto_por_id(self, id_producto: int) -> Producto | None:
        for idx, prod in enumerate(self.productos):
            if prod.id == id_producto:
                return self.productos.pop(idx)
        return None

    def buscar_producto_por_id(self, id_producto: int) -> Producto | None:
        for prod in self.productos:
            if prod.id == id_producto:
                return prod
        return None

    def contar_productos(self) -> int:
        return len(self.productos)

    def esta_vacia(self) -> bool:
        return len(self.productos) == 0

    def mostrar_productos(self) -> None:
        for prod in self.productos:
            print(f"   - {prod}")

    def __str__(self) -> str:
        return "".join(f"   - {prod}\n" for prod in self.productos)

    def copiar_productos(self) -> list[Producto]:
        return list(self.productos)

    def obtener_productos_ordenados_por_precio(self) -> list[Producto]:
        copia = self.copiar_productos()
        Ordenamiento.burbuja_por_precio(copia)
        return copia

    def obtener_productos_ordenados_por_nombre(self) -> list[Producto]:
        copia = self.copiar_productos()
        Ordenamiento.quicksort_por_nombre(copia)
        return copia

    def obtener_productos_in_orden(self) -> list[Producto]:
        return self.copiar_productos()

    def obtener_productos_pre_orden(self) -> list[Producto]:
        return self.copiar_productos()

    def obtener_productos_post_orden(self) -> list[Producto]:
        return self.productos[::-1]
