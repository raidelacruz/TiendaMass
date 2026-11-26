"""Pruebas unitarias del controlador de inicio de sesión."""

import tempfile
import unittest
from pathlib import Path

from controlador.login import ControladorLogin


class ControladorLoginTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temporary_directory = tempfile.TemporaryDirectory()
        self._credentials_path = Path(self._temporary_directory.name) / "usuarios.txt"
        self._credentials_path.write_text(
            "cajero,clave-demo\nusuario-con-espacios,clave-secreta   \n",
            encoding="utf-8",
        )
        self._controller = ControladorLogin(self._credentials_path)

    def tearDown(self) -> None:
        self._temporary_directory.cleanup()

    def test_authenticates_matching_credentials(self) -> None:
        self.assertTrue(self._controller.autenticar("cajero", "clave-demo"))

    def test_ignores_surrounding_whitespace(self) -> None:
        self.assertTrue(
            self._controller.autenticar(
                " usuario-con-espacios ",
                "clave-secreta",
            )
        )

    def test_rejects_empty_or_incorrect_credentials(self) -> None:
        self.assertFalse(self._controller.autenticar("", "clave-demo"))
        self.assertFalse(self._controller.autenticar("cajero", ""))
        self.assertFalse(self._controller.autenticar("cajero", "incorrecta"))

    def test_reports_malformed_credential_lines(self) -> None:
        self._credentials_path.write_text("fila-invalida\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "línea 1"):
            self._controller.autenticar("cajero", "clave-demo")


if __name__ == "__main__":
    unittest.main()
