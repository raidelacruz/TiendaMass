from src.tiendamass.modelo.cola_venta import ColaVenta
from src.tiendamass.modelo.item_venta import ItemVenta
from src.tiendamass.modelo.producto import Producto


class Venta:
    """Representa una venta realizada en TiendaMass."""

    def __init__(self, cliente: str, fecha: str) -> None:
        self.cliente = cliente.strip()
        self.fecha = fecha.strip()
        self.productos_vendidos = ColaVenta()
        self.total: float = 0.0

    def agregar_producto(self, producto: Producto, cantidad: int) -> None:
        self.productos_vendidos.encolar(ItemVenta(producto, cantidad))
        self.total += producto.precio * cantidad

    def __str__(self) -> str:
        return (
            f"Cliente: {self.cliente}\n"
            f"Fecha: {self.fecha}\n"
            f"Productos:\n"
            f"{self.productos_vendidos}"
            f"Total: S/ {self.total:.2f}\n"
            f"--------------------------------------------------\n"
        )
