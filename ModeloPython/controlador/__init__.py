"""Coordinación de casos de uso y validaciones del sistema TiendaMass."""

from controlador.clientes import ControladorClientes
from controlador.dashboard import ControladorDashboard
from controlador.historial import ControladorHistorial
from controlador.login import ControladorLogin
from controlador.pedidos import ControladorPedidos
from controlador.productos import ControladorProductos
from controlador.reportes import ControladorReportes
from controlador.ventas import ControladorVentas

__all__ = [
    "ControladorClientes",
    "ControladorDashboard",
    "ControladorHistorial",
    "ControladorLogin",
    "ControladorPedidos",
    "ControladorProductos",
    "ControladorReportes",
    "ControladorVentas",
]
