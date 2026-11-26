"""Coordinación de casos de uso y validaciones del sistema."""

from controlador.dashboard import ControladorDashboard
from controlador.clientes_demo import ControladorClientesDemo
from controlador.historial_demo import ControladorHistorialDemo
from controlador.login import ControladorLogin
from controlador.pedidos_demo import ControladorPedidosDemo
from controlador.productos_demo import ControladorProductosDemo
from controlador.reportes_demo import ControladorReportesDemo
from controlador.ventas_demo import ControladorVentasDemo

__all__ = [
    "ControladorClientesDemo",
    "ControladorDashboard",
    "ControladorHistorialDemo",
    "ControladorLogin",
    "ControladorPedidosDemo",
    "ControladorProductosDemo",
    "ControladorReportesDemo",
    "ControladorVentasDemo",
]
