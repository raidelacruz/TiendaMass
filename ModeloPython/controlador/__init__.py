"""Coordinación de casos de uso y validaciones del sistema."""

from controlador.dashboard import ControladorDashboard
from controlador.clientes_demo import ControladorClientesDemo
from controlador.login import ControladorLogin
from controlador.pedidos_demo import ControladorPedidosDemo
from controlador.productos_demo import ControladorProductosDemo
from controlador.ventas_demo import ControladorVentasDemo

__all__ = [
    "ControladorClientesDemo",
    "ControladorDashboard",
    "ControladorLogin",
    "ControladorPedidosDemo",
    "ControladorProductosDemo",
    "ControladorVentasDemo",
]
