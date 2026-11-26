"""Filtrado y operaciones temporales para los pedidos de demostración."""

from decimal import Decimal


DetallePedidoDemo = tuple[str, str, Decimal, int]
FilaPedidoDemo = tuple[str, str, str, tuple[DetallePedidoDemo, ...]]

ESTADO_PENDIENTE = "Pendiente"
MAX_ENTERO_JAVA = 2_147_483_647

FILAS_PEDIDOS_DEMO: tuple[FilaPedidoDemo, ...] = (
    (
        "DEMO-001",
        "Cliente de demostración 01",
        "15/11/2025 09:15",
        (
            ("DEMO-P001", "Producto de muestra A", Decimal("12.50"), 2),
            ("DEMO-P002", "Producto de muestra B", Decimal("3.25"), 4),
        ),
    ),
    (
        "DEMO-002",
        "Cliente de demostración 02",
        "16/11/2025 11:40",
        (("DEMO-P003", "Producto de muestra C", Decimal("8.90"), 1),),
    ),
    (
        "DEMO-003",
        "Cliente de demostración 03",
        "17/11/2025 14:05",
        (
            ("DEMO-P001", "Producto de muestra A", Decimal("12.50"), 1),
            ("DEMO-P004", "Producto de muestra D", Decimal("6.75"), 2),
        ),
    ),
)


class ControladorPedidosDemo:
    """Provee filas de muestra; no crea una cola ni persiste pedidos."""

    def __init__(
        self,
        filas: tuple[FilaPedidoDemo, ...] = FILAS_PEDIDOS_DEMO,
    ) -> None:
        self._filas = filas

    @property
    def filas(self) -> tuple[FilaPedidoDemo, ...]:
        """Devuelve los pedidos demo que siguen pendientes."""
        return self._filas

    def buscar(
        self,
        consulta: str = "",
        estado: str = "",
    ) -> tuple[FilaPedidoDemo, ...]:
        """Filtra pedidos por ID/cliente; el único estado activo es Pendiente."""
        if estado not in {"", ESTADO_PENDIENTE}:
            raise ValueError(f"Estado de pedido no disponible: {estado}")
        consulta = consulta.strip().casefold()
        return tuple(
            fila
            for fila in self._filas
            if not consulta
            or consulta in fila[0].casefold()
            or consulta in fila[1].casefold()
        )

    @staticmethod
    def cantidad_productos(fila: FilaPedidoDemo) -> int:
        """Suma unidades de los detalles, como las cantidades de la factura."""
        return sum(detalle[3] for detalle in fila[3])

    @staticmethod
    def calcular_total(fila: FilaPedidoDemo) -> Decimal:
        """Calcula el total a partir de precio unitario y cantidad por detalle."""
        return sum(
            (detalle[2] * detalle[3] for detalle in fila[3]),
            start=Decimal("0.00"),
        )

    def atender_siguiente(self) -> FilaPedidoDemo | None:
        """Retira de la muestra el pedido pendiente más antiguo (orden FIFO)."""
        if not self._filas:
            return None
        atendido = self._filas[0]
        self._filas = self._filas[1:]
        return atendido

    @staticmethod
    def validar_formulario(valores: tuple[str, ...]) -> str | None:
        """Valida IDs y cantidad numéricos positivos, sin buscar ni guardar."""
        if len(valores) != 3:
            raise ValueError("El formulario debe contener tres campos.")
        if any(not valor.strip() for valor in valores):
            return "Completa todos los campos antes de continuar."
        nombres = ("ID del cliente", "ID del producto", "Cantidad")
        for nombre, valor in zip(nombres, valores):
            texto = valor.strip()
            try:
                numero = int(texto)
            except ValueError:
                return f"{nombre} debe ser un entero mayor que cero."
            if not 0 < numero <= MAX_ENTERO_JAVA:
                return f"{nombre} debe ser un entero mayor que cero."
        return None
