"""Pruebas del filtrado y validación de la vista de demostración de clientes."""

import unittest

from controlador.clientes_demo import ControladorClientesDemo


class ControladorClientesDemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.controlador = ControladorClientesDemo()

    def test_search_matches_names_surnames_and_dni(self) -> None:
        self.assertEqual(len(self.controlador.buscar("ana")), 1)
        self.assertEqual(len(self.controlador.buscar("ejemplo dos")), 1)
        self.assertEqual(len(self.controlador.buscar("00000003")), 1)
        self.assertEqual(self.controlador.buscar("sin coincidencia"), ())

    def test_blank_search_returns_all_demo_rows(self) -> None:
        self.assertEqual(self.controlador.buscar(" "), self.controlador.filas)

    def test_form_rejects_empty_fields_and_invalid_dni(self) -> None:
        empty_fields = ("", "Nombres", "Apellidos", "Teléfono", "Correo")
        self.assertIsNotNone(
            self.controlador.validar_formulario(empty_fields)
        )
        self.assertEqual(
            self.controlador.validar_formulario(
                ("1234", "Nombres", "Apellidos", "Teléfono", "Correo")
            ),
            "El DNI debe contener exactamente 8 dígitos.",
        )

    def test_form_accepts_eight_digit_dni_and_required_fields(self) -> None:
        self.assertIsNone(
            self.controlador.validar_formulario(
                ("12345678", "Nombres", "Apellidos", "Teléfono", "Correo")
            )
        )

    def test_form_rejects_wrong_number_of_fields(self) -> None:
        with self.assertRaises(ValueError):
            self.controlador.validar_formulario(("12345678",))


if __name__ == "__main__":
    unittest.main()
