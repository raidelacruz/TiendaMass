"""Entidades de Pedidos, Facturas y Ventas (integración Alessandra + Rai)."""

from dataclasses import dataclass

from modelo.entidades.cliente import Cliente
from modelo.entidades.producto import Producto


class Pedido:
    """Representa un pedido individual realizado por un cliente (base de Alessandra)."""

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

    def get_cliente(self) -> Cliente:
        return self.cliente

    def get_producto(self) -> Producto:
        return self.producto

    def get_cantidad(self) -> int:
        return self.cantidad

    def get_estado(self) -> str:
        return self.estado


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


@dataclass
class DetalleFactura:
    """Ítem de detalle de una factura / pedido pendiente."""

    producto: Producto
    cantidad: int

    @property
    def subtotal(self) -> float:
        return self.producto.precio * self.cantidad


class Factura:
    """Representa una factura / pedido pendiente en TiendaMass."""

    def __init__(
        self,
        id_factura: int = 0,
        cliente: Cliente | None = None,
        fecha: str = "",
    ) -> None:
        self.id_factura = id_factura
        self.cliente = cliente
        self.fecha = fecha
        self.detalles: list[DetalleFactura] = []
        self.total: float = 0.0

    def agregar_producto(self, producto: Producto, cantidad: int) -> None:
        self.detalles.append(DetalleFactura(producto, int(cantidad)))
        self.total += producto.precio * int(cantidad)

    def agregar_detalle(self, producto: Producto, cantidad: int) -> None:
        self.agregar_producto(producto, cantidad)


class Venta:
    """Representa una venta realizada en TiendaMass (integración Alessandra + Rai)."""

    def __init__(self, cliente: str, fecha: str) -> None:
        self.cliente = cliente.strip()
        self.fecha = fecha.strip()
        self.productos_vendidos: list[ItemVenta] = []
        self.total: float = 0.0

    def agregar_producto(self, producto: Producto, cantidad: int) -> None:
        self.productos_vendidos.append(ItemVenta(producto, int(cantidad)))
        self.total += producto.precio * int(cantidad)

    def get_cliente(self) -> str:
        return self.cliente

    def get_fecha(self) -> str:
        return self.fecha

    def get_total(self) -> float:
        return self.total

    def get_productos_vendidos(self) -> list[ItemVenta]:
        return self.productos_vendidos

    def __str__(self) -> str:
        items_txt = "".join(str(item) for item in self.productos_vendidos)
        return (
            f"Cliente: {self.cliente}\n"
            f"Fecha: {self.fecha}\n"
            f"Productos:\n{items_txt}"
            f"Total: S/ {self.total:.2f}\n"
            f"--------------------------------------------------\n"
        )
