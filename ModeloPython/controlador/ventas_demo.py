"""Ventas en memoria que reutilizan los catálogos de demostración existentes."""

from datetime import datetime
from decimal import Decimal

from controlador.clientes_demo import FILAS_CLIENTES_DEMO
from controlador.productos_demo import (
    CATEGORIAS_DEMO,
    FILAS_PRODUCTOS_DEMO,
    FilaProductoDemo,
)


DetalleVentaDemo = tuple[str, str, Decimal, int]
FilaVentaDemo = tuple[str, str, tuple[DetalleVentaDemo, ...]]
LineaVentaDemo = tuple[str, int]

MAX_ENTERO_JAVA = 2_147_483_647
VENTAS_INICIALES_DEMO: tuple[
    tuple[int, str, tuple[LineaVentaDemo, ...]], ...
] = (
    (
        0,
        "15/11/2025 09:15",
        (("DEMO-P001", 2), ("DEMO-P003", 3)),
    ),
    (
        1,
        "16/11/2025 11:40",
        (("DEMO-P002", 1),),
    ),
    (
        2,
        "17/11/2025 14:05",
        (("DEMO-P004", 2), ("DEMO-P005", 1)),
    ),
)


class ControladorVentasDemo:
    """Gestiona ventas ficticias en memoria, sin entidad ni persistencia."""

    def __init__(
        self,
        ventas: tuple[FilaVentaDemo, ...] | None = None,
        productos: tuple[FilaProductoDemo, ...] = FILAS_PRODUCTOS_DEMO,
    ) -> None:
        self._clientes = tuple(
            f"{fila[2]} {fila[3]}" for fila in FILAS_CLIENTES_DEMO
        )
        self._productos = productos
        self._ventas = ventas if ventas is not None else self._crear_ventas_iniciales()

    @property
    def ventas(self) -> tuple[FilaVentaDemo, ...]:
        return self._ventas

    @property
    def clientes(self) -> tuple[str, ...]:
        """Nombres completos disponibles en el catálogo de clientes demo."""
        return self._clientes

    @property
    def categorias(self) -> tuple[str, ...]:
        return CATEGORIAS_DEMO

    def productos_por_categoria(self, categoria: str) -> tuple[FilaProductoDemo, ...]:
        return tuple(
            producto for producto in self._productos if producto[3] == categoria
        )

    def producto_por_id(self, product_id: str) -> FilaProductoDemo | None:
        return next(
            (producto for producto in self._productos if producto[0] == product_id),
            None,
        )

    def buscar(self, consulta: str = "") -> tuple[FilaVentaDemo, ...]:
        """Busca por cliente, fecha, productos o total, campos del modelo Java."""
        consulta = consulta.strip().casefold()
        if not consulta:
            return self._ventas
        return tuple(
            venta
            for venta in self._ventas
            if consulta in venta[0].casefold()
            or consulta in venta[1].casefold()
            or consulta in f"{self.calcular_total(venta):.2f}".casefold()
            or any(
                consulta in detalle[0].casefold()
                or consulta in detalle[1].casefold()
                or consulta in str(detalle[2])
                or consulta in str(detalle[3])
                for detalle in venta[2]
            )
        )

    @staticmethod
    def calcular_subtotal(detalle: DetalleVentaDemo) -> Decimal:
        return detalle[2] * detalle[3]

    @classmethod
    def calcular_total(cls, venta: FilaVentaDemo) -> Decimal:
        return sum(
            (cls.calcular_subtotal(detalle) for detalle in venta[2]),
            start=Decimal("0.00"),
        )

    def validar_linea_venta(
        self,
        cliente: str,
        product_id: str,
        cantidad_texto: str,
    ) -> str | None:
        """Valida cliente, producto, precio del catálogo y cantidad positiva."""
        if not cliente.strip():
            return "Selecciona un cliente."
        if cliente not in self._clientes:
            return "Selecciona un cliente de demostración válido."
        if not product_id:
            return "Selecciona un producto."
        producto = self.producto_por_id(product_id)
        if producto is None:
            return "Selecciona un producto de demostración válido."
        precio = producto[2]
        if not precio.is_finite() or precio <= 0:
            return "El precio del producto debe ser mayor que cero."
        cantidad_texto = cantidad_texto.strip()
        if not cantidad_texto.isdecimal():
            return "La cantidad debe ser un entero mayor que cero."
        try:
            cantidad = int(cantidad_texto)
        except ValueError:
            return "La cantidad debe ser un entero mayor que cero."
        if not 0 < cantidad <= MAX_ENTERO_JAVA:
            return "La cantidad debe ser un entero mayor que cero."
        return None

    def registrar_venta(
        self,
        cliente: str,
        lineas: tuple[LineaVentaDemo, ...],
    ) -> FilaVentaDemo:
        """Registra una venta únicamente en la tupla en memoria de esta sesión."""
        if not cliente.strip():
            raise ValueError("Selecciona un cliente.")
        if cliente not in self._clientes:
            raise ValueError("Selecciona un cliente de demostración válido.")
        if not lineas:
            raise ValueError("Agrega al menos un producto a la venta.")

        detalles: tuple[DetalleVentaDemo, ...] = ()
        for product_id, cantidad in lineas:
            error = self.validar_linea_venta(cliente, product_id, str(cantidad))
            if error:
                raise ValueError(error)
            producto = self.producto_por_id(product_id)
            if producto is None:
                raise ValueError("Selecciona un producto de demostración válido.")
            detalles += ((producto[0], producto[1], producto[2], cantidad),)

        venta: FilaVentaDemo = (
            cliente,
            datetime.now().strftime("%d/%m/%Y %H:%M"),
            detalles,
        )
        self._ventas = self._ventas + (venta,)
        return venta

    def _crear_ventas_iniciales(self) -> tuple[FilaVentaDemo, ...]:
        ventas: tuple[FilaVentaDemo, ...] = ()
        for cliente_index, fecha, lineas in VENTAS_INICIALES_DEMO:
            if cliente_index >= len(self._clientes):
                continue
            detalles = tuple(
                self._detalle_demo(product_id, cantidad)
                for product_id, cantidad in lineas
            )
            ventas += ((self._clientes[cliente_index], fecha, detalles),)
        return ventas

    def _detalle_demo(self, product_id: str, cantidad: int) -> DetalleVentaDemo:
        producto = self.producto_por_id(product_id)
        if producto is None:
            raise ValueError(f"Producto demo inicial no encontrado: {product_id}")
        return (producto[0], producto[1], producto[2], cantidad)
