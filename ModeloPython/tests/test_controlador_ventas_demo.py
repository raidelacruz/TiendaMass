"""Pruebas del cálculo, validación, búsqueda y registro de ventas demo."""

import unittest
from decimal import Decimal

from controlador.productos_demo import FILAS_PRODUCTOS_DEMO
from controlador.ventas_demo import ControladorVentasDemo


class ControladorVentasDemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.controlador = ControladorVentasDemo()

    def test_subtotals_and_sale_total_are_calculated_from_line_items(self) -> None:
        venta = self.controlador.ventas[0]

        self.assertEqual(
            self.controlador.calcular_subtotal(venta[2][0]),
            Decimal("9.00"),
        )
        self.assertEqual(
            self.controlador.calcular_total(venta),
            Decimal("12.60"),
        )

    def test_line_validation_requires_client_product_and_positive_integer_quantity(self) -> None:
        product_id = FILAS_PRODUCTOS_DEMO[0][0]
        cliente = self.controlador.clientes[0]

        self.assertIsNotNone(
            self.controlador.validar_linea_venta("", product_id, "1")
        )
        self.assertIsNotNone(
            self.controlador.validar_linea_venta(cliente, "", "1")
        )
        self.assertIsNotNone(
            self.controlador.validar_linea_venta(cliente, product_id, "")
        )
        self.assertIsNotNone(
            self.controlador.validar_linea_venta(cliente, product_id, "0")
        )
        self.assertIsNotNone(
            self.controlador.validar_linea_venta(cliente, product_id, "1.5")
        )
        self.assertIsNotNone(
            self.controlador.validar_linea_venta(cliente, product_id, "1_0")
        )
        self.assertIsNone(
            self.controlador.validar_linea_venta(cliente, product_id, "2")
        )

    def test_line_validation_rejects_products_with_invalid_prices(self) -> None:
        valid_product = FILAS_PRODUCTOS_DEMO[0]
        invalid_product = (
            valid_product[0],
            valid_product[1],
            Decimal("0"),
            valid_product[3],
            valid_product[4],
        )
        controlador = ControladorVentasDemo(ventas=(), productos=(invalid_product,))

        self.assertEqual(
            controlador.validar_linea_venta(
                controlador.clientes[0],
                invalid_product[0],
                "1",
            ),
            "El precio del producto debe ser mayor que cero.",
        )

    def test_search_matches_customer_date_product_and_total(self) -> None:
        self.assertEqual(len(self.controlador.buscar("ana demo")), 1)
        self.assertEqual(len(self.controlador.buscar("15/11/2025")), 1)
        self.assertEqual(len(self.controlador.buscar("arroz extra")), 1)
        self.assertEqual(len(self.controlador.buscar("12.60")), 1)
        self.assertEqual(self.controlador.buscar("sin coincidencia"), ())

    def test_register_sale_appends_a_demo_sale_without_changing_other_sessions(self) -> None:
        customer = self.controlador.clientes[1]
        product_id = FILAS_PRODUCTOS_DEMO[2][0]
        original_count = len(self.controlador.ventas)

        sale = self.controlador.registrar_venta(customer, ((product_id, 3),))

        self.assertEqual(len(self.controlador.ventas), original_count + 1)
        self.assertIs(self.controlador.ventas[-1], sale)
        self.assertEqual(sale[0], customer)
        self.assertTrue(sale[1])
        self.assertEqual(self.controlador.calcular_total(sale), Decimal("3.60"))
        self.assertEqual(len(ControladorVentasDemo().ventas), original_count)

    def test_register_sale_rejects_missing_details_and_invalid_products(self) -> None:
        customer = self.controlador.clientes[0]
        with self.assertRaisesRegex(ValueError, "al menos un producto"):
            self.controlador.registrar_venta(customer, ())
        with self.assertRaisesRegex(ValueError, "producto"):
            self.controlador.registrar_venta(customer, (("INVALID", 1),))


if __name__ == "__main__":
    unittest.main()
