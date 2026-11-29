from dataclasses import dataclass
from src.tiendamass.modelo.cliente import Cliente
from src.tiendamass.modelo.producto import Producto


@dataclass
class DetalleFactura:
    """Ítem de detalle de una factura/pedido (sustituye a NodoDetalleFactura)."""

    producto: Producto
    cantidad: int

    @property
    def subtotal(self) -> float:
        return self.producto.precio * self.cantidad


class Factura:
    """
    Representa una factura / pedido pendiente en TiendaMass.
    Almacena sus detalles en un arreglo dinámico (list[DetalleFactura]).
    """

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

    def mostrar_factura(self) -> None:
        print(str(self))

    def __str__(self) -> str:
        cliente_str = str(self.cliente) if self.cliente else "Sin cliente"
        lineas = [
            f"Factura N° {self.id_factura}",
            f"Cliente: {cliente_str}",
            f"Fecha: {self.fecha}",
            "Productos:",
        ]
        for det in self.detalles:
            lineas.append(
                f"- {det.producto.nombre} x{det.cantidad} = S/ {det.subtotal:.2f}"
            )
        lineas.append(f"Total: S/ {self.total:.2f}")
        return "\n".join(lineas)
