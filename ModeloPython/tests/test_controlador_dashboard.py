"""Pruebas del estado de navegación del dashboard."""

import unittest

from controlador.dashboard import ControladorDashboard


class ControladorDashboardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.controlador = ControladorDashboard()

    def test_starts_on_home_and_exposes_all_sections(self) -> None:
        self.assertEqual(self.controlador.seccion_actual.clave, "inicio")
        self.assertEqual(
            [seccion.clave for seccion in self.controlador.secciones],
            [
                "inicio",
                "clientes",
                "productos",
                "pedidos",
                "ventas",
                "historial",
                "reportes",
            ],
        )

    def test_navigation_updates_the_active_section(self) -> None:
        selected = self.controlador.seleccionar("reportes")

        self.assertEqual(selected.titulo, "Reportes")
        self.assertEqual(self.controlador.seccion_actual.clave, "reportes")

    def test_unknown_sections_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "desconocida"):
            self.controlador.seleccionar("inventario")

    def test_reset_clears_navigation_state(self) -> None:
        self.controlador.seleccionar("ventas")
        self.controlador.reiniciar()

        self.assertEqual(self.controlador.seccion_actual.clave, "inicio")


if __name__ == "__main__":
    unittest.main()
