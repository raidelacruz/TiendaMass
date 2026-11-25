import tempfile
import unittest
from pathlib import Path

from src.tiendamass.algoritmos.busqueda import Busqueda
from src.tiendamass.algoritmos.ordenamiento import Ordenamiento
from src.tiendamass.controlador.controlador_login import ControladorLogin
from src.tiendamass.modelo.arbol_categorias import ArbolCategorias
from src.tiendamass.modelo.cliente import Cliente
from src.tiendamass.modelo.cola_pedidos import ColaPedidos
from src.tiendamass.modelo.factura import Factura
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.modelo.pila_producto import PilaProducto
from src.tiendamass.modelo.pila_ventas import PilaVentas
from src.tiendamass.modelo.producto import Producto
from src.tiendamass.modelo.registro_ventas import RegistroVentas
from src.tiendamass.modelo.venta import Venta


class TestMigracionTiendaMass(unittest.TestCase):
    def test_carga_recursos_reales_utf8(self) -> None:
        ctrl = ControladorLogin("src/recursos/usuarios.txt")
        self.assertTrue(ctrl.autenticar("admin", "1234"))
        self.assertTrue(ctrl.autenticar("karen", "1234"))
        self.assertFalse(ctrl.autenticar("admin", "0000"))

        clientes = ListaClientes(cargar_inicial=True)
        self.assertEqual(clientes.contar_clientes(), 30)
        cli1 = clientes.buscar_cliente_por_id(1)
        self.assertIsNotNone(cli1)
        assert cli1 is not None
        self.assertEqual(cli1.nombre_completo, "Juan Pérez Ramírez")

        productos = ListaProductos(cargar_inicial=True)
        self.assertEqual(productos.contar_productos(), 30)

        arbol = ArbolCategorias()
        arbol.cargar_desde_archivo("src/recursos/productos.txt")
        self.assertEqual(arbol.contar_total_productos(), 30)
        self.assertEqual(arbol.contar_categorias(), 10)

        pedidos = ColaPedidos()
        pedidos.cargar_desde_archivo("src/recursos/pedidos.txt")
        self.assertEqual(pedidos.contar_pedidos(), 1)

    def test_algoritmos_ordenamiento_y_busqueda(self) -> None:
        productos = ListaProductos(cargar_inicial=True).obtener_todos()

        copia_burbuja = list(productos)
        Ordenamiento.burbuja_por_precio(copia_burbuja)
        precios = [p.precio for p in copia_burbuja]
        self.assertEqual(precios, sorted(precios))

        copia_merge = Ordenamiento.mergesort_por_precio(productos)
        self.assertEqual([p.precio for p in copia_merge], sorted(precios))

        copia_quick = list(productos)
        Ordenamiento.quicksort_por_nombre(copia_quick)
        nombres = [p.nombre.lower() for p in copia_quick]
        self.assertEqual(nombres, sorted(nombres))

        copia_id = list(productos)
        Ordenamiento.quicksort_por_id(copia_id)
        encontrado_bin = Busqueda.busqueda_binaria(copia_id, 17)
        self.assertIsNotNone(encontrado_bin)
        assert encontrado_bin is not None
        self.assertEqual(encontrado_bin.nombre, "Papel higiénico")

        encontrado_sec = Busqueda.busqueda_secuencial(productos, "azucar")
        self.assertIsNotNone(encontrado_sec)

    def test_validaciones_sin_duplicados_y_tildes(self) -> None:
        arbol = ArbolCategorias()
        arbol.cargar_desde_archivo("src/recursos/productos.txt")
        self.assertEqual(arbol.contar_categorias(), 10)

        # No permite insertar ID 1 duplicado en otra categoría
        duplicado = Producto(1, "Queso Duplicado", 15.0, "lacteos", 50)
        self.assertFalse(arbol.insertar_producto(duplicado))
        self.assertEqual(arbol.contar_total_productos(), 30)

        # Insertar en 'lacteos' (sin tilde) debe agruparse en la categoría existente 'Lácteos'
        nuevo_lacteo = Producto(99, "Kéfir", 9.5, "lacteos", 15)
        self.assertTrue(arbol.insertar_producto(nuevo_lacteo))
        self.assertEqual(arbol.contar_categorias(), 10)
        self.assertEqual(nuevo_lacteo.categoria, "Lácteos")
        self.assertIsNotNone(arbol.buscar_categoria("lacteos"))

        # Eliminar globalmente por ID sin necesidad de escribir categoría
        eliminado = arbol.eliminar_producto_por_id_global(99)
        self.assertIsNotNone(eliminado)
        self.assertEqual(arbol.contar_total_productos(), 30)

        # Búsqueda de clientes insensible a tildes y apellidos
        clientes = ListaClientes(cargar_inicial=True)
        self.assertTrue(len(clientes.buscar_por_nombre("oscar")) >= 1)
        self.assertTrue(len(clientes.buscar_por_nombre("perez")) >= 1)

    def test_estructuras_pila_cola_y_persistencia_temporal(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_ventas = str(Path(tmpdir) / "ventas_test.txt")
            ruta_pedidos = str(Path(tmpdir) / "pedidos_test.txt")

            p1 = Producto(1, "Aceite", 15.5, "Abarrotes", 40)
            p2 = Producto(9, "Café", 18.0, "Bebidas", 20)

            pila_prod = PilaProducto()
            pila_prod.apilar(p1)
            pila_prod.apilar(p2)
            self.assertEqual(pila_prod.desapilar(), p2)
            self.assertEqual(pila_prod.ver_ultimo_eliminado(), p1)

            v1 = Venta("Juan Pérez", "25/11/2026 10:00")
            v1.agregar_producto(p1, 2)
            v2 = Venta("Juan Pérez", "25/11/2026 11:00")
            v2.agregar_producto(p2, 5)

            pila_v = PilaVentas()
            pila_v.apilar(v1)
            pila_v.apilar(v2)
            self.assertEqual(pila_v.cliente_mas_frecuente(), "Juan Pérez")
            self.assertEqual(pila_v.producto_mas_vendido(), "Café")
            self.assertAlmostEqual(pila_v.total_vendido(), 15.5 * 2 + 18.0 * 5)

            reg = RegistroVentas()
            reg.registrar_venta(v1)
            reg.registrar_venta(v2)
            reg.guardar_ventas_estructuradas(ruta_ventas)

            reg_leido = RegistroVentas()
            reg_leido.cargar_ventas_desde_archivo(ruta_ventas)
            self.assertEqual(reg_leido.contar_ventas(), 2)

            cola_ped = ColaPedidos()
            fac = Factura(1, Cliente(5, "Luis", "Hernández", "Reyes"), "25/11/2026 12:00")
            fac.agregar_detalle(p1, 3)
            cola_ped.encolar(fac)
            cola_ped.guardar_en_archivo(ruta_pedidos)

            cola_leida = ColaPedidos()
            cola_leida.cargar_desde_archivo(ruta_pedidos)
            self.assertEqual(cola_leida.contar_pedidos(), 1)
            atendido = cola_leida.desencolar()
            self.assertIsNotNone(atendido)
            self.assertTrue(cola_leida.esta_vacia())

    def test_smoke_interfaces_tkinter(self) -> None:
        from src.tiendamass.vista.ventana_agregar_pedido import VentanaAgregarPedido
        from src.tiendamass.vista.ventana_clientes import VentanaClientes
        from src.tiendamass.vista.ventana_historial import VentanaHistorial
        from src.tiendamass.vista.ventana_login import VentanaLogin
        from src.tiendamass.vista.ventana_pedidos import VentanaPedidos
        from src.tiendamass.vista.ventana_principal import VentanaPrincipal
        from src.tiendamass.vista.ventana_productos import VentanaProductos
        from src.tiendamass.vista.ventana_reportes import VentanaReportes
        from src.tiendamass.vista.ventana_ventas import VentanaVentas

        app_login = VentanaLogin()
        app_login.update_idletasks()
        app_login.withdraw()

        clientes = ListaClientes(cargar_inicial=True)
        productos = ListaProductos(cargar_inicial=True)
        arbol = ArbolCategorias()
        arbol.cargar_desde_archivo("src/recursos/productos.txt")
        cola = ColaPedidos()
        cola.cargar_desde_archivo("src/recursos/pedidos.txt")
        reg = RegistroVentas()
        pila = PilaVentas()

        principal = VentanaPrincipal(
            app_login, "admin", clientes, productos, arbol, cola, pila, reg, lambda: None
        )
        ventanas = [
            principal,
            VentanaClientes(principal, clientes),
            VentanaProductos(principal, arbol, productos),
            VentanaPedidos(principal, cola),
            VentanaAgregarPedido(principal, clientes, productos, cola),
            VentanaVentas(principal, arbol, reg, pila),
            VentanaHistorial(principal, pila),
            VentanaReportes(principal, clientes, arbol, productos, cola, pila, reg),
        ]
        for v in ventanas:
            v.update_idletasks()
        app_login.destroy()


if __name__ == "__main__":
    unittest.main()
