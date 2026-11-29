"""Pruebas del historial compartido de ventas de demostración."""

import unittest

from controlador.historial_demo import ControladorHistorialDemo
from controlador.ventas_demo import ControladorVentasDemo


class ControladorHistorialDemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ventas = ControladorVentasDemo()
        self.historial = ControladorHistorialDemo(self.ventas)

    def test_historial_shows_sales_from_newest_to_oldest(self) -> None:
        historial = self.historial.ventas

        self.assertEqual(len(historial), len(self.ventas.ventas))
        self.assertIs(historial[0], self.ventas.ventas[-1])
        self.assertIs(historial[-1], self.ventas.ventas[0])

    def test_search_matches_customer_date_and_product(self) -> None:
        self.assertEqual(len(self.historial.buscar("ana demo")), 1)
        self.assertEqual(len(self.historial.buscar("15/11/2025")), 1)
        self.assertEqual(len(self.historial.buscar("arroz extra")), 1)
        self.assertEqual(self.historial.buscar("sin coincidencia"), ())

    def test_date_filter_matches_the_java_date_prefix(self) -> None:
        ventas = self.historial.filtrar_por_fecha("16/11/2025")

        self.assertEqual(len(ventas), 1)
        self.assertTrue(ventas[0][1].startswith("16/11/2025"))

    def test_detail_returns_selected_sale_and_rejects_invalid_index(self) -> None:
        selected = self.historial.detalle_venta(1)

        self.assertIs(selected, self.historial.ventas[1])
        with self.assertRaises(IndexError):
            self.historial.detalle_venta(-1)
        with self.assertRaises(IndexError):
            self.historial.detalle_venta(len(self.historial.ventas))

    def test_registered_sale_is_visible_through_the_shared_history(self) -> None:
        cliente = self.ventas.clientes[0]
        producto = self.ventas.productos_por_categoria(
            self.ventas.categorias[0]
        )[0][0]
        registered = self.ventas.registrar_venta(cliente, ((producto, 1),))

        self.assertIs(self.historial.ventas[0], registered)
        self.assertEqual(self.historial.buscar(cliente)[0], registered)

    def test_empty_sales_collection_returns_no_matches(self) -> None:
        empty_history = ControladorHistorialDemo(
            ControladorVentasDemo(ventas=())
        )

        self.assertEqual(empty_history.ventas, ())
        self.assertEqual(empty_history.buscar(), ())
        self.assertEqual(empty_history.filtrar_por_fecha("15/11/2025"), ())


if __name__ == "__main__":
    unittest.main()
