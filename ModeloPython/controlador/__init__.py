"""Coordinación de casos de uso y validaciones del sistema."""

from controlador.dashboard import ControladorDashboard
from controlador.clientes_demo import ControladorClientesDemo
from controlador.login import ControladorLogin
from controlador.productos_demo import ControladorProductosDemo

__all__ = [
    "ControladorClientesDemo",
    "ControladorDashboard",
    "ControladorLogin",
    "ControladorProductosDemo",
]
