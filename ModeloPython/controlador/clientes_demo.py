"""Datos y búsqueda temporales para visualizar la pantalla de clientes."""

import re


FilaClienteDemo = tuple[str, str, str, str, str, str]

FILAS_CLIENTES_DEMO: tuple[FilaClienteDemo, ...] = (
    (
        "DEMO-001",
        "00000001",
        "Ana Demo",
        "Ejemplo Uno",
        "000000000",
        "cliente01@example.invalid",
    ),
    (
        "DEMO-002",
        "00000002",
        "Luis Prueba",
        "Ejemplo Dos",
        "000000000",
        "cliente02@example.invalid",
    ),
    (
        "DEMO-003",
        "00000003",
        "María Demo",
        "Ejemplo Tres",
        "000000000",
        "cliente03@example.invalid",
    ),
)


class ControladorClientesDemo:
    """Provee filtrado y validación de interfaz, sin guardar registros."""

    def __init__(
        self,
        filas: tuple[FilaClienteDemo, ...] = FILAS_CLIENTES_DEMO,
    ) -> None:
        self._filas = filas

    @property
    def filas(self) -> tuple[FilaClienteDemo, ...]:
        return self._filas

    def buscar(self, consulta: str) -> tuple[FilaClienteDemo, ...]:
        """Filtra las filas de demostración por nombre, apellidos o DNI."""
        consulta = consulta.strip().casefold()
        if not consulta:
            return self._filas
        return tuple(
            fila
            for fila in self._filas
            if consulta in fila[1].casefold()
            or consulta in fila[2].casefold()
            or consulta in fila[3].casefold()
        )

    @staticmethod
    def validar_formulario(valores: tuple[str, ...]) -> str | None:
        """Devuelve el primer error de formulario, o ``None`` si es válido."""
        if len(valores) != 5:
            raise ValueError("El formulario debe contener cinco campos.")
        if any(not valor.strip() for valor in valores):
            return "Completa todos los campos antes de continuar."
        if re.fullmatch(r"\d{8}", valores[0].strip()) is None:
            return "El DNI debe contener exactamente 8 dígitos."
        return None
