"""Pruebas del filtrado, validación y stock temporal de productos demo."""

import unittest
from decimal import Decimal

from controlador.productos_demo import ControladorProductosDemo


class ControladorProductosDemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.controlador = ControladorProductosDemo()

    def test_search_matches_name_or_id_and_filters_by_category(self) -> None:
        self.assertEqual(len(self.controlador.buscar("arroz")), 1)
        self.assertEqual(len(self.controlador.buscar("DEMO-P003")), 1)
        self.assertEqual(
            len(self.controlador.buscar("", "Abarrotes")),
            2,
        )
        self.assertEqual(
            len(self.controlador.buscar("aceite", "Bebidas")),
            0,
        )

    def test_form_validation_requires_values_and_valid_price_and_stock(self) -> None:
        self.assertIsNotNone(
            self.controlador.validar_formulario(("Producto", "", "Bebidas", "2"))
        )
        self.assertIsNotNone(
            self.controlador.validar_formulario(("Producto", "0", "Bebidas", "2"))
        )
        self.assertIsNotNone(
            self.controlador.validar_formulario(("Producto", "2.50", "Bebidas", "-1"))
        )
        self.assertIsNotNone(
            self.controlador.validar_formulario(("Producto", "2.50", "Bebidas", "1.5"))
        )
        self.assertIsNone(
            self.controlador.validar_formulario(("Producto", "2.50", "Bebidas", "0"))
        )

    def test_form_rejects_non_finite_price_and_wrong_field_count(self) -> None:
        self.assertIsNotNone(
            self.controlador.validar_formulario(("Producto", "NaN", "Bebidas", "2"))
        )
        with self.assertRaises(ValueError):
            self.controlador.validar_formulario(("Producto",))

    def test_stock_changes_are_temporary_and_prevent_invalid_quantities(self) -> None:
        original = self.controlador.filas[0]
        self.assertIsNone(
            self.controlador.ajustar_stock(original[0], 3, aumentar=True)
        )
        self.assertEqual(self.controlador.filas[0][4], original[4] + 3)
        self.assertIsNone(
            self.controlador.ajustar_stock(original[0], 5, aumentar=False)
        )
        self.assertEqual(self.controlador.filas[0][4], original[4] - 2)
        self.assertIsNotNone(
            self.controlador.ajustar_stock(original[0], 1000, aumentar=False)
        )
        self.assertIsNotNone(
            self.controlador.ajustar_stock(original[0], 0, aumentar=True)
        )
        self.assertIsNotNone(
            self.controlador.ajustar_stock(original[0], -1, aumentar=True)
        )
        self.assertEqual(original[2], Decimal("4.50"))

    def test_stock_adjustment_rejects_unknown_demo_id(self) -> None:
        with self.assertRaises(KeyError):
            self.controlador.ajustar_stock(
                "UNKNOWN",
                1,
                aumentar=True,
            )


if __name__ == "__main__":
    unittest.main()
