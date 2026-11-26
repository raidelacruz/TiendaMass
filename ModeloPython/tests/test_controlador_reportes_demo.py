"""Pruebas de métricas y filtros del controlador de reportes demo."""

import unittest
from decimal import Decimal

from controlador.reportes_demo import ControladorReportesDemo
from controlador.ventas_demo import ControladorVentasDemo


class ControladorReportesDemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ventas = ControladorVentasDemo()
        self.reportes = ControladorReportesDemo(self.ventas)

    def test_calculates_total_sales_and_accumulated_income(self) -> None:
        self.assertEqual(self.reportes.total_ventas(), 3)
        self.assertEqual(
            self.reportes.ingresos_totales(),
            Decimal("35.10"),
        )

    def test_counts_units_sold_and_calculates_average_per_sale(self) -> None:
        self.assertEqual(self.reportes.cantidad_productos_vendidos(), 9)
        self.assertEqual(
            self.reportes.promedio_por_venta(),
            Decimal("11.70"),
        )

    def test_ranks_products_by_sold_quantities(self) -> None:
        productos = self.reportes.productos_mas_vendidos()

        self.assertEqual(productos[0], ("Agua sin gas 625 ml", 3))
        self.assertIn(("Arroz extra 1 kg", 2), productos)
        self.assertIn(("Jabón de tocador", 2), productos)

    def test_summarizes_sales_and_units_by_date(self) -> None:
        resumen = self.reportes.resumen_por_fecha()

        self.assertEqual(
            resumen,
            (
                ("15/11/2025", 1, 5, Decimal("12.60")),
                ("16/11/2025", 1, 1, Decimal("8.90")),
                ("17/11/2025", 1, 3, Decimal("13.60")),
            ),
        )

    def test_date_filter_applies_to_metrics_products_and_daily_summary(self) -> None:
        fecha = "17/11/2025"

        self.assertEqual(self.reportes.total_ventas(fecha), 1)
        self.assertEqual(self.reportes.ingresos_totales(fecha), Decimal("13.60"))
        self.assertEqual(self.reportes.cantidad_productos_vendidos(fecha), 3)
        self.assertEqual(self.reportes.promedio_por_venta(fecha), Decimal("13.60"))
        self.assertEqual(len(self.reportes.productos_mas_vendidos(fecha)), 2)
        self.assertEqual(
            self.reportes.resumen_por_fecha(fecha),
            (("17/11/2025", 1, 3, Decimal("13.60")),),
        )
        self.assertEqual(self.reportes.total_ventas("01/01/2020"), 0)

    def test_report_updates_when_a_sale_is_registered_in_the_shared_controller(self) -> None:
        cliente = self.ventas.clientes[0]
        product_id = self.ventas.productos_por_categoria(
            self.ventas.categorias[0]
        )[0][0]
        self.ventas.registrar_venta(cliente, ((product_id, 4),))

        self.assertEqual(self.reportes.total_ventas(), 4)
        self.assertEqual(
            self.reportes.cantidad_productos_vendidos(),
            13,
        )
        self.assertEqual(
            self.reportes.ingresos_totales(),
            Decimal("53.10"),
        )

    def test_empty_history_returns_zero_metrics_and_empty_summaries(self) -> None:
        reportes = ControladorReportesDemo(
            ControladorVentasDemo(ventas=())
        )

        self.assertEqual(reportes.total_ventas(), 0)
        self.assertEqual(reportes.ingresos_totales(), Decimal("0.00"))
        self.assertEqual(reportes.cantidad_productos_vendidos(), 0)
        self.assertEqual(reportes.promedio_por_venta(), Decimal("0.00"))
        self.assertEqual(reportes.productos_mas_vendidos(), ())
        self.assertEqual(reportes.resumen_por_fecha(), ())


if __name__ == "__main__":
    unittest.main()
