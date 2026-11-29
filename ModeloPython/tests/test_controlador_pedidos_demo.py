"""Pruebas del filtrado, cálculos, validación y atención de pedidos demo."""

import unittest
from decimal import Decimal

from controlador.pedidos_demo import (
    ESTADO_PENDIENTE,
    FILAS_PEDIDOS_DEMO,
    ControladorPedidosDemo,
)


class ControladorPedidosDemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.controlador = ControladorPedidosDemo()

    def test_search_matches_order_id_or_customer(self) -> None:
        self.assertEqual(len(self.controlador.buscar("DEMO-002")), 1)
        self.assertEqual(len(self.controlador.buscar("cliente de demostración 03")), 1)
        self.assertEqual(self.controlador.buscar("sin coincidencia"), ())

    def test_only_pending_state_is_available_for_queue_view(self) -> None:
        self.assertEqual(
            self.controlador.buscar("", ESTADO_PENDIENTE),
            self.controlador.filas,
        )
        with self.assertRaisesRegex(ValueError, "no disponible"):
            self.controlador.buscar("", "Cancelado")

    def test_quantity_and_total_are_derived_from_invoice_details(self) -> None:
        first = self.controlador.filas[0]
        self.assertEqual(self.controlador.cantidad_productos(first), 6)
        self.assertEqual(self.controlador.calcular_total(first), Decimal("38.00"))

    def test_attending_removes_pending_orders_in_fifo_order(self) -> None:
        first = self.controlador.atender_siguiente()
        second = self.controlador.atender_siguiente()

        self.assertEqual(first, FILAS_PEDIDOS_DEMO[0])
        self.assertEqual(second, FILAS_PEDIDOS_DEMO[1])
        self.assertEqual(self.controlador.filas, (FILAS_PEDIDOS_DEMO[2],))

    def test_attending_empty_demo_returns_none_without_mutating_seed_data(self) -> None:
        for _ in FILAS_PEDIDOS_DEMO:
            self.controlador.atender_siguiente()

        self.assertIsNone(self.controlador.atender_siguiente())
        self.assertEqual(ControladorPedidosDemo().filas, FILAS_PEDIDOS_DEMO)

    def test_form_requires_positive_integer_ids_and_quantity(self) -> None:
        self.assertIsNotNone(
            self.controlador.validar_formulario(("1", "", "2"))
        )
        self.assertIsNotNone(
            self.controlador.validar_formulario(("0", "2", "1"))
        )
        self.assertIsNotNone(
            self.controlador.validar_formulario(("1", "2", "0"))
        )
        self.assertIsNotNone(
            self.controlador.validar_formulario(("1", "abc", "2"))
        )
        self.assertIsNotNone(
            self.controlador.validar_formulario(("999999999999999999999", "2", "3"))
        )
        self.assertIsNone(
            self.controlador.validar_formulario(("1", "2", "3"))
        )

    def test_form_rejects_wrong_number_of_fields(self) -> None:
        with self.assertRaises(ValueError):
            self.controlador.validar_formulario(("1",))


if __name__ == "__main__":
    unittest.main()
