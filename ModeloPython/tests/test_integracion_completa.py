"""Pruebas completas del sistema integrado: Gia (UI/Login/Dashboard) + Ale (Entidades/Listas) + Rai (Backend/Algoritmos)."""

from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from algoritmos.busqueda import Busqueda
from algoritmos.ordenamiento import Ordenamiento
from controlador.clientes import ControladorClientes
from controlador.dashboard import ControladorDashboard
from controlador.historial import ControladorHistorial
from controlador.login import ControladorLogin
from controlador.pedidos import ESTADO_PENDIENTE, ControladorPedidos
from controlador.productos import ControladorProductos
from controlador.reportes import ControladorReportes
from controlador.ventas import ControladorVentas
from modelo.entidades.cliente import Cliente
from modelo.entidades.producto import Producto
from modelo.estructuras.listas_enlazadas.listas_academicas import (
    ListaClientesEnlazada,
    ListaProductosEnlazada,
)


class TestIntegracionEquipo(unittest.TestCase):
    def test_estructuras_enlazadas_alessandra(self) -> None:
        lc = ListaClientesEnlazada()
        self.assertTrue(lc.agregar_cliente(Cliente("C001", "Juan", "Pérez", "Gómez")))
        self.assertFalse(lc.agregar_cliente(Cliente("C001", "Duplicado", "X", "Y")))
        self.assertEqual(lc.contar_clientes(), 1)
        self.assertTrue(lc.eliminar_cliente_por_id("C001"))
        self.assertEqual(lc.contar_clientes(), 0)

        lp = ListaProductosEnlazada()
        lp.agregar_producto(Producto("P001", "Arroz", 4.5, "Abarrotes", 10))
        self.assertIsNotNone(lp.buscar_producto_por_id("P001"))
        self.assertEqual(lp.contar_productos(), 1)
        self.assertTrue(lp.eliminar_producto_por_id("P001"))

    def test_dashboard_y_login(self) -> None:
        dash = ControladorDashboard()
        self.assertEqual(dash.seccion_actual.clave, "inicio")
        self.assertEqual(len(dash.secciones), 7)
        dash.seleccionar("ventas")
        self.assertEqual(dash.seccion_actual.clave, "ventas")
        with self.assertRaises(ValueError):
            dash.seleccionar("inexistente")
        dash.reiniciar()
        self.assertEqual(dash.seccion_actual.clave, "inicio")

        ctrl_login = ControladorLogin()
        for user in ("admin", "rai", "gia", "alessandra", "enrique", "andre"):
            self.assertTrue(ctrl_login.autenticar(user, "1234"))
        self.assertFalse(ctrl_login.autenticar("admin", "incorrecta"))
        self.assertFalse(ctrl_login.autenticar("", ""))

    def test_validaciones_formularios_reales(self) -> None:
        self.assertIsNotNone(ControladorClientes.validar_formulario(("123", "Ana", "López", "", "")))
        self.assertIsNone(ControladorClientes.validar_formulario(("12345678", "Ana", "López", "999111222", "ana@utp.edu.pe")))

        self.assertIsNotNone(ControladorProductos.validar_formulario(("Arroz", "-5", "Abarrotes", "10")))
        self.assertIsNotNone(ControladorProductos.validar_formulario(("Arroz", "4.50", "Abarrotes", "-1")))
        self.assertIsNone(ControladorProductos.validar_formulario(("Arroz", "4.50", "Abarrotes", "10")))

        self.assertIsNotNone(ControladorPedidos.validar_formulario(("0", "1", "2")))
        self.assertIsNone(ControladorPedidos.validar_formulario(("1", "2", "3")))
        self.assertEqual(ESTADO_PENDIENTE, "Pendiente")

    def test_flujo_completo_persistencia_y_algoritmos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p_cli = Path(tmp) / "clientes.txt"
            p_prod = Path(tmp) / "productos.txt"
            p_ped = Path(tmp) / "pedidos.txt"
            p_ven = Path(tmp) / "ventas.txt"

            p_cli.write_text("1,Juan,Pérez,Ramírez\n2,Óscar,Escobar,Huerta\n", encoding="utf-8")
            p_prod.write_text(
                "1,Aceite,15.5,Abarrotes,40\n21,Leche,4.5,Lácteos,70\n", encoding="utf-8"
            )
            p_ped.write_text("", encoding="utf-8")
            p_ven.write_text("", encoding="utf-8")

            c_cli = ControladorClientes(p_cli)
            self.assertEqual(len(c_cli.filas), 2)
            self.assertEqual(len(c_cli.buscar("oscar")), 1)
            self.assertIsNone(c_cli.agregar_cliente(("12345678", "Rai", "De La Cruz", "999888777", "rai@utp.edu.pe")))
            self.assertEqual(len(ControladorClientes(p_cli).filas), 3)

            c_prod = ControladorProductos(p_prod)
            self.assertEqual(len(c_prod.buscar(categoria="lacteos")), 1)
            self.assertIsNone(c_prod.agregar_producto(("Yogur Natural", "5.50", "lacteos", "25")))
            self.assertEqual(len(c_prod.categorias), 2)
            self.assertIsNone(c_prod.ajustar_stock("1", 5, aumentar=True))
            self.assertEqual(c_prod.arbol.buscar_producto_por_id_global(1).stock, 45)  # type: ignore[union-attr]
            self.assertIsNotNone(c_prod.ajustar_stock("1", 500, aumentar=False))

            todos = c_prod.arbol.obtener_todos_in_orden()
            Ordenamiento.quicksort_por_id(todos)
            self.assertIsNotNone(Busqueda.busqueda_binaria(todos, 21))
            self.assertIsNotNone(Busqueda.busqueda_secuencial(todos, "aceite"))

            c_ped = ControladorPedidos(c_cli, c_prod, p_ped)
            self.assertIsNone(c_ped.agregar_pedido(("1", "21", "4")))
            self.assertEqual(len(ControladorPedidos(c_cli, c_prod, p_ped).filas), 1)
            atendido = c_ped.atender_siguiente()
            self.assertIsNotNone(atendido)
            self.assertEqual(len(ControladorPedidos(c_cli, c_prod, p_ped).filas), 0)

            c_ven = ControladorVentas(c_cli, c_prod, p_ven)
            c_ven.registrar_venta("Juan Pérez Ramírez", (("1", 2), ("21", 4)))
            self.assertEqual(c_prod.arbol.buscar_producto_por_id_global(1).stock, 43)  # type: ignore[union-attr]
            self.assertEqual(len(ControladorVentas(c_cli, c_prod, p_ven).ventas), 1)

            c_hist = ControladorHistorial(c_ven)
            self.assertEqual(len(c_hist.buscar("juan")), 1)

            c_rep = ControladorReportes(c_ven)
            self.assertEqual(c_rep.total_ventas(), 1)
            self.assertEqual(c_rep.ingresos_totales(), Decimal("49.00"))
            self.assertEqual(c_rep.cantidad_productos_vendidos(), 6)
            self.assertEqual(c_rep.productos_mas_vendidos()[0][0], "Leche")


if __name__ == "__main__":
    unittest.main()
