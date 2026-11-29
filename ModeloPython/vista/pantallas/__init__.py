"""Pantallas de acceso, dashboard y módulos funcionales."""

from vista.pantallas.dashboard import DashboardScreen
from vista.pantallas.clientes import ClientesScreen
from vista.pantallas.historial import HistorialScreen
from vista.pantallas.login import LoginScreen
from vista.pantallas.pedidos import PedidosScreen
from vista.pantallas.productos import ProductosScreen
from vista.pantallas.reportes import ReportesScreen
from vista.pantallas.ventas import VentasScreen

__all__ = [
    "ClientesScreen",
    "DashboardScreen",
    "HistorialScreen",
    "LoginScreen",
    "PedidosScreen",
    "ProductosScreen",
    "ReportesScreen",
    "VentasScreen",
]
