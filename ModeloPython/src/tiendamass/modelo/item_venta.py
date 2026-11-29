from src.tiendamass.modelo.producto import Producto


class ItemVenta:
    """Representa un producto vendido junto con la cantidad adquirida."""

    def __init__(self, producto: Producto, cantidad: int) -> None:
        self.producto = producto
        self.cantidad = int(cantidad)

    @property
    def subtotal(self) -> float:
        return self.producto.precio * self.cantidad

    def __str__(self) -> str:
        return f"- {self.producto.nombre} x{self.cantidad} - S/ {self.subtotal:.2f}\n"
