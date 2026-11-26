"""Consulta de ventas de demostración en memoria, sin persistencia."""

from controlador.ventas_demo import ControladorVentasDemo, FilaVentaDemo


class ControladorHistorialDemo:
    """Expone las ventas compartidas en orden inverso y permite filtrarlas."""

    def __init__(
        self,
        controlador_ventas: ControladorVentasDemo | None = None,
    ) -> None:
        self._controlador_ventas = (
            controlador_ventas
            if controlador_ventas is not None
            else ControladorVentasDemo()
        )

    @property
    def controlador_ventas(self) -> ControladorVentasDemo:
        """Controlador compartido, usado también para mostrar detalles."""
        return self._controlador_ventas

    @property
    def ventas(self) -> tuple[FilaVentaDemo, ...]:
        """Ventas más recientes primero, como en la pila del sistema Java."""
        return tuple(reversed(self._controlador_ventas.ventas))

    def buscar(
        self,
        consulta: str = "",
        fecha: str = "",
    ) -> tuple[FilaVentaDemo, ...]:
        """Busca por cliente, fecha o producto y filtra por prefijo de fecha."""
        consulta = consulta.strip().casefold()
        fecha = fecha.strip()
        return tuple(
            venta
            for venta in self.ventas
            if (not fecha or venta[1].startswith(fecha))
            and (
                not consulta
                or consulta in venta[0].casefold()
                or consulta in venta[1].casefold()
                or any(consulta in detalle[1].casefold() for detalle in venta[2])
            )
        )

    def filtrar_por_fecha(self, fecha: str) -> tuple[FilaVentaDemo, ...]:
        """Filtra por fecha completa o parcial, respetando el formato Java."""
        return self.buscar(fecha=fecha)

    def detalle_venta(self, indice: int) -> FilaVentaDemo:
        """Devuelve el detalle de una venta por su índice en el historial visible."""
        ventas = self.ventas
        if not isinstance(indice, int) or isinstance(indice, bool):
            raise IndexError("Índice de venta fuera del historial.")
        if indice < 0 or indice >= len(ventas):
            raise IndexError("Índice de venta fuera del historial.")
        return ventas[indice]

    @staticmethod
    def cantidad_productos(venta: FilaVentaDemo) -> int:
        """Suma las unidades vendidas en todos los detalles."""
        return sum(detalle[3] for detalle in venta[2])

    def calcular_total(self, venta: FilaVentaDemo):
        """Reutiliza el cálculo monetario del controlador de Ventas."""
        return self._controlador_ventas.calcular_total(venta)
