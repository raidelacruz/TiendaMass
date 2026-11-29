"""Cálculo de reportes de ventas de demostración en memoria."""

from decimal import Decimal

from controlador.ventas_demo import ControladorVentasDemo, FilaVentaDemo


ProductoMasVendidoDemo = tuple[str, int]
ResumenFechaDemo = tuple[str, int, int, Decimal]


class ControladorReportesDemo:
    """Calcula métricas a partir de las ventas compartidas de la sesión."""

    def __init__(
        self,
        controlador_ventas: ControladorVentasDemo | None = None,
    ) -> None:
        self._controlador_ventas = (
            controlador_ventas
            if controlador_ventas is not None
            else ControladorVentasDemo()
        )

    def filtrar_por_fecha(self, fecha: str = "") -> tuple[FilaVentaDemo, ...]:
        """Filtra por el prefijo dd/MM/yyyy del campo de fecha de cada venta."""
        fecha = fecha.strip()
        if not fecha:
            return self._controlador_ventas.ventas
        return tuple(
            venta
            for venta in self._controlador_ventas.ventas
            if venta[1].startswith(fecha)
        )

    def total_ventas(self, fecha: str = "") -> int:
        """Cuenta las ventas que coinciden con el filtro opcional."""
        return len(self.filtrar_por_fecha(fecha))

    def ingresos_totales(self, fecha: str = "") -> Decimal:
        """Suma los totales calculados por el controlador de Ventas."""
        return sum(
            (
                self._controlador_ventas.calcular_total(venta)
                for venta in self.filtrar_por_fecha(fecha)
            ),
            start=Decimal("0.00"),
        )

    def cantidad_productos_vendidos(self, fecha: str = "") -> int:
        """Suma las cantidades de todos los artículos vendidos."""
        return sum(
            detalle[3]
            for venta in self.filtrar_por_fecha(fecha)
            for detalle in venta[2]
        )

    def promedio_por_venta(self, fecha: str = "") -> Decimal:
        """Calcula el ingreso promedio; devuelve cero si no hay ventas."""
        cantidad = self.total_ventas(fecha)
        if not cantidad:
            return Decimal("0.00")
        return (self.ingresos_totales(fecha) / cantidad).quantize(
            Decimal("0.01")
        )

    def productos_mas_vendidos(
        self,
        fecha: str = "",
    ) -> tuple[ProductoMasVendidoDemo, ...]:
        """Ordena todos los productos por unidades, agrupados por nombre."""
        cantidades: dict[str, int] = {}
        for venta in reversed(self.filtrar_por_fecha(fecha)):
            for detalle in venta[2]:
                nombre = detalle[1]
                cantidades[nombre] = cantidades.get(nombre, 0) + detalle[3]
        return tuple(
            sorted(cantidades.items(), key=lambda producto: producto[1], reverse=True)
        )

    def resumen_por_fecha(
        self,
        fecha: str = "",
    ) -> tuple[ResumenFechaDemo, ...]:
        """Agrupa ventas por día: fecha, ventas, unidades e ingresos."""
        resumen: dict[str, tuple[int, int, Decimal]] = {}
        for venta in self.filtrar_por_fecha(fecha):
            dia = venta[1].split(" ", 1)[0]
            cantidad_ventas, unidades, ingresos = resumen.get(
                dia,
                (0, 0, Decimal("0.00")),
            )
            resumen[dia] = (
                cantidad_ventas + 1,
                unidades + sum(detalle[3] for detalle in venta[2]),
                ingresos + self._controlador_ventas.calcular_total(venta),
            )
        return tuple(
            (dia, cantidad_ventas, unidades, ingresos)
            for dia, (cantidad_ventas, unidades, ingresos) in resumen.items()
        )
