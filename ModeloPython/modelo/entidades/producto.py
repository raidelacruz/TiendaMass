"""Entidad Producto (base de Alessandra + soporte de stock de Rai)."""


class Producto:
    """Representa un artículo del inventario disponible en TiendaMass."""

    def __init__(
        self,
        id: int | str,
        nombre: str,
        precio: float,
        categoria: str,
        stock: int = 0,
    ) -> None:
        try:
            self.id: int | str = int(id)
        except (TypeError, ValueError):
            self.id = str(id).strip()
        self.nombre = nombre.strip()
        self.precio = float(precio)
        self.categoria = categoria.strip()
        self.stock = int(stock)

    def set_id(self, id: int | str) -> None:
        self.id = id

    def set_nombre(self, nombre: str) -> None:
        self.nombre = nombre.strip()

    def set_precio(self, precio: float) -> None:
        self.precio = float(precio)

    def set_categoria(self, categoria: str) -> None:
        self.categoria = categoria.strip()

    def set_stock(self, stock: int) -> None:
        self.stock = int(stock)

    def get_id(self) -> int | str:
        return self.id

    def get_nombre(self) -> str:
        return self.nombre

    def get_precio(self) -> float:
        return self.precio

    def get_categoria(self) -> str:
        return self.categoria

    def get_stock(self) -> int:
        return self.stock

    def to_csv(self) -> str:
        return f"{self.id},{self.nombre},{self.precio},{self.categoria},{self.stock}"

    def __str__(self) -> str:
        return f"{self.id:<4} | {self.nombre:<16} | S/ {self.precio:<6.2f} | {self.categoria:<11} | {self.stock}"
