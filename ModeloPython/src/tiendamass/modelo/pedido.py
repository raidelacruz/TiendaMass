from src.tiendamass.modelo.cliente import Cliente
from src.tiendamass.modelo.producto import Producto


class Pedido:
    """Representa un pedido individual realizado por un cliente."""

    def __init__(
        self,
        cliente: Cliente,
        producto: Producto,
        cantidad: int,
        estado: str = "Pendiente",
    ) -> None:
        self.cliente = cliente
        self.producto = producto
        self.cantidad = int(cantidad)
        self.estado = estado
