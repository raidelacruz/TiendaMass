from collections.abc import Iterator
from src.tiendamass.modelo.item_venta import ItemVenta


class ColaVenta:
    """
    Cola que almacena los productos vendidos en una venta.
    En Python se implementa sobre un arreglo dinámico (list[ItemVenta]),
    eliminando la clase auxiliar NodoItemVenta.
    """

    def __init__(self) -> None:
        self.items: list[ItemVenta] = []

    def esta_vacia(self) -> bool:
        return len(self.items) == 0

    def encolar(self, item: ItemVenta) -> None:
        self.items.append(item)

    def obtener_items(self) -> list[ItemVenta]:
        return list(self.items)

    def __iter__(self) -> Iterator[ItemVenta]:
        return iter(self.items)

    def __str__(self) -> str:
        return "".join(str(item) for item in self.items)
