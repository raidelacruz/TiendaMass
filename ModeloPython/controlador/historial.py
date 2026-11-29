"""Controlador real de Historial conectado a ControladorVentas / PilaVentas."""

from decimal import Decimal

from controlador.ventas import ControladorVentas, FilaVenta
from util.rutas import normalizar_texto


class ControladorHistorial:
    """Expone las ventas reales en orden LIFO (más recientes primero) con filtros."""

    def __init__(self, controlador_ventas: ControladorVentas | None = None) -> None:
        self._controlador_ventas = controlador_ventas or ControladorVentas()

    @property
    def controlador_ventas(self) -> ControladorVentas:
        return self._controlador_ventas

    @property
    def ventas(self) -> tuple[FilaVenta, ...]:
        return tuple(reversed(self._controlador_ventas.ventas))

    def buscar(self, consulta: str = "", fecha: str = "") -> tuple[FilaVenta, ...]:
        obj_q = normalizar_texto(consulta)
        fecha = fecha.strip()
        return tuple(
            venta
            for venta in self.ventas
            if (not fecha or venta[1].startswith(fecha))
            and (
                not obj_q
                or obj_q in normalizar_texto(venta[0])
                or obj_q in normalizar_texto(venta[1])
                or any(obj_q in normalizar_texto(d[1]) for d in venta[2])
            )
        )

    def filtrar_por_fecha(self, fecha: str) -> tuple[FilaVenta, ...]:
        return self.buscar(fecha=fecha)

    def detalle_venta(self, indice: int) -> FilaVenta:
        ventas = self.ventas
        if not isinstance(indice, int) or isinstance(indice, bool) or not 0 <= indice < len(ventas):
            raise IndexError("Índice de venta fuera del historial.")
        return ventas[indice]

    @staticmethod
    def cantidad_productos(venta: FilaVenta) -> int:
        return sum(detalle[3] for detalle in venta[2])

    def calcular_total(self, venta: FilaVenta) -> Decimal:
        return self._controlador_ventas.calcular_total(venta)
