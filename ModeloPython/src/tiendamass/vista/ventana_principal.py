from collections.abc import Callable
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from src.tiendamass.modelo.arbol_categorias import ArbolCategorias
from src.tiendamass.modelo.cola_pedidos import ColaPedidos
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.modelo.pila_producto import PilaProducto
from src.tiendamass.modelo.pila_ventas import PilaVentas
from src.tiendamass.modelo.registro_ventas import RegistroVentas
from src.tiendamass.vista.estilos import (
    AMARILLO_HOVER,
    AMARILLO_MASS,
    AZUL_MASS,
    FONDO_GRIS,
    centrar_ventana,
    crear_encabezado,
    estilizar_boton_mass,
)
from src.tiendamass.vista.ventana_agregar_pedido import VentanaAgregarPedido
from src.tiendamass.vista.ventana_clientes import VentanaClientes
from src.tiendamass.vista.ventana_historial import VentanaHistorial
from src.tiendamass.vista.ventana_pedidos import VentanaPedidos
from src.tiendamass.vista.ventana_productos import VentanaProductos
from src.tiendamass.vista.ventana_reportes import VentanaReportes
from src.tiendamass.vista.ventana_ventas import VentanaVentas


class VentanaPrincipal(tk.Toplevel):
    """
    Ventana coordinadora central del sistema TiendaMass (migración de VentanaPrincipalConPestañas).
    Integra barra de menús, accesos directos a todos los módulos (Clientes, Productos, Ventas,
    Pedidos, Historial y Reportes) y persistencia automática al salir.
    """

    def __init__(
        self,
        master: tk.Tk,
        usuario_activo: str,
        lista_clientes: ListaClientes,
        lista_productos: ListaProductos,
        arbol_categorias: ArbolCategorias,
        cola_pedidos: ColaPedidos,
        historial_ventas: PilaVentas,
        registro_ventas: RegistroVentas,
        al_cerrar_sesion: Callable[[], None],
    ) -> None:
        super().__init__(master)
        self.master_root = master
        self.usuario_activo = usuario_activo
        self.lista_clientes = lista_clientes
        self.lista_productos = lista_productos
        self.arbol_categorias = arbol_categorias
        self.cola_pedidos = cola_pedidos
        self.historial_ventas = historial_ventas
        self.registro_ventas = registro_ventas
        self.pila_productos_eliminados = PilaProducto()
        self.al_cerrar_sesion = al_cerrar_sesion

        self.title("TiendaMass - Sistema de Gestión")
        centrar_ventana(self, 1000, 650)
        self.configure(bg=FONDO_GRIS)

        self._construir_menu()
        crear_encabezado(self, "TiendaMass - Gestión Total", alto=100)

        # Panel central con accesos rápidos 2x3 para todos los módulos
        panel_central = tk.Frame(self, bg=FONDO_GRIS, padx=90, pady=45)
        panel_central.pack(fill=tk.BOTH, expand=True)

        accesos = [
            ("Clientes Registrados", self.abrir_clientes),
            ("Gestión de Productos", self.abrir_productos),
            ("Venta Rápida", self.abrir_ventas),
            ("Pedidos en Cola", self.abrir_pedidos),
            ("Historial de Ventas", self.abrir_historial),
            ("Reportes y Estadísticas", self.abrir_reportes),
        ]
        for idx, (texto, accion) in enumerate(accesos):
            fila, col = divmod(idx, 3)
            btn = tk.Button(
                panel_central,
                text=texto,
                font=("Segoe UI", 13, "bold"),
                command=accion,
            )
            estilizar_boton_mass(
                btn,
                bg_normal=AMARILLO_MASS,
                bg_hover=AMARILLO_HOVER,
                fg=AZUL_MASS,
            )
            btn.configure(bd=2)
            btn.grid(row=fila, column=col, padx=18, pady=20, sticky="nsew")

        for c in range(3):
            panel_central.columnconfigure(c, weight=1)
        for f in range(2):
            panel_central.rowconfigure(f, weight=1)

        # Barra de estado inferior
        panel_info = tk.Frame(self, bg="#E9ECEF", pady=8, padx=20)
        panel_info.pack(fill=tk.X, side=tk.BOTTOM)

        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        tk.Label(
            panel_info,
            text=f"Usuario: {self.usuario_activo}",
            font=("Segoe UI", 10, "bold"),
            bg="#E9ECEF",
            fg=AZUL_MASS,
        ).pack(side=tk.LEFT, padx=(0, 25))
        tk.Label(
            panel_info,
            text=f"Fecha: {fecha_actual}",
            font=("Segoe UI", 10),
            bg="#E9ECEF",
        ).pack(side=tk.LEFT)

        self.protocol("WM_DELETE_WINDOW", self._cerrar_aplicacion)

    def _construir_menu(self) -> None:
        barra = tk.Menu(self)

        menu_usuario = tk.Menu(barra, tearoff=0)
        menu_usuario.add_command(label="Cerrar sesión", command=self._cerrar_sesion)
        menu_usuario.add_separator()
        menu_usuario.add_command(label="Ayuda", command=self._mostrar_ayuda)
        barra.add_cascade(label="Usuario", menu=menu_usuario)

        menu_clientes = tk.Menu(barra, tearoff=0)
        menu_clientes.add_command(label="Ver Clientes", command=self.abrir_clientes)
        barra.add_cascade(label="Clientes", menu=menu_clientes)

        menu_productos = tk.Menu(barra, tearoff=0)
        menu_productos.add_command(label="Ver Productos", command=self.abrir_productos)
        barra.add_cascade(label="Productos", menu=menu_productos)

        menu_pedidos = tk.Menu(barra, tearoff=0)
        menu_pedidos.add_command(label="Ver Pedidos", command=self.abrir_pedidos)
        menu_pedidos.add_command(
            label="Agregar Pedido", command=self.abrir_agregar_pedido
        )
        barra.add_cascade(label="Pedidos", menu=menu_pedidos)

        menu_ventas = tk.Menu(barra, tearoff=0)
        menu_ventas.add_command(label="Realizar Venta", command=self.abrir_ventas)
        barra.add_cascade(label="Ventas", menu=menu_ventas)

        menu_historial = tk.Menu(barra, tearoff=0)
        menu_historial.add_command(label="Ver Historial", command=self.abrir_historial)
        barra.add_cascade(label="Historial", menu=menu_historial)

        menu_reportes = tk.Menu(barra, tearoff=0)
        menu_reportes.add_command(label="Ver Reportes", command=self.abrir_reportes)
        menu_reportes.add_command(
            label="Resumen Rápido", command=self.mostrar_estadisticas
        )
        barra.add_cascade(label="Reportes", menu=menu_reportes)

        self.configure(menu=barra)

    def abrir_clientes(self) -> None:
        VentanaClientes(self, self.lista_clientes)

    def abrir_productos(self) -> None:
        VentanaProductos(
            self,
            self.arbol_categorias,
            self.lista_productos,
            self.pila_productos_eliminados,
        )

    def abrir_pedidos(self) -> None:
        self.lista_productos.cargar_desde_archivo("src/recursos/productos.txt")
        VentanaPedidos(
            self,
            self.cola_pedidos,
            lista_clientes=self.lista_clientes,
            lista_productos=self.lista_productos,
        )

    def abrir_agregar_pedido(self) -> None:
        self.lista_productos.cargar_desde_archivo("src/recursos/productos.txt")
        VentanaAgregarPedido(
            self, self.lista_clientes, self.lista_productos, self.cola_pedidos
        )

    def abrir_ventas(self) -> None:
        VentanaVentas(
            self,
            self.arbol_categorias,
            self.registro_ventas,
            self.historial_ventas,
            lista_clientes=self.lista_clientes,
        )

    def abrir_historial(self) -> None:
        VentanaHistorial(self, self.historial_ventas)

    def abrir_reportes(self) -> None:
        self.lista_productos.cargar_desde_archivo("src/recursos/productos.txt")
        VentanaReportes(
            self,
            self.lista_clientes,
            self.arbol_categorias,
            self.lista_productos,
            self.cola_pedidos,
            self.historial_ventas,
            self.registro_ventas,
        )

    def mostrar_estadisticas(self) -> None:
        total_clientes = self.lista_clientes.contar_clientes()
        total_productos = self.arbol_categorias.contar_total_productos()
        total_ventas = self.registro_ventas.contar_ventas()

        mensaje = (
            "Estadísticas del sistema:\n\n"
            f"Clientes registrados: {total_clientes}\n"
            f"Productos disponibles: {total_productos}\n"
            f"Ventas registradas: {total_ventas}"
        )
        messagebox.showinfo("Estadísticas", mensaje, parent=self)

    def _mostrar_ayuda(self) -> None:
        messagebox.showinfo(
            "Acerca de",
            "Sistema TiendaMass (Edición Python 3.12)\n"
            "Migrado por el equipo de Lenguajes de Programación - UTP.",
            parent=self,
        )

    def _cerrar_sesion(self) -> None:
        self.registro_ventas.guardar_ventas_estructuradas("src/recursos/ventas.txt")
        self.destroy()
        self.al_cerrar_sesion()

    def _cerrar_aplicacion(self) -> None:
        self.registro_ventas.guardar_ventas_estructuradas("src/recursos/ventas.txt")
        self.master_root.destroy()
