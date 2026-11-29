import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from src.tiendamass.modelo.arbol_categorias import ArbolCategorias
from src.tiendamass.modelo.cola_pedidos import ColaPedidos
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.modelo.pila_ventas import PilaVentas
from src.tiendamass.modelo.registro_ventas import RegistroVentas
from src.tiendamass.vista.estilos import AMARILLO_BOTON, BLANCO, centrar_ventana


class VentanaReportes(tk.Toplevel):
    """Módulo funcional para mostrar estadísticas consolidadas y reportes del sistema."""

    def __init__(
        self,
        master: tk.Misc,
        lista_clientes: ListaClientes,
        arbol_categorias: ArbolCategorias,
        lista_productos: ListaProductos,
        cola_pedidos: ColaPedidos,
        historial_ventas: PilaVentas,
        registro_ventas: RegistroVentas,
    ) -> None:
        super().__init__(master)
        self.lista_clientes = lista_clientes
        self.arbol_categorias = arbol_categorias
        self.lista_productos = lista_productos
        self.cola_pedidos = cola_pedidos
        self.historial_ventas = historial_ventas
        self.registro_ventas = registro_ventas

        self.title("Reportes del Sistema - TiendaMass")
        centrar_ventana(self, 750, 550)
        self.configure(bg=BLANCO)

        tk.Label(
            self,
            text="Reportes y Estadísticas",
            font=("Segoe UI", 18, "bold"),
            bg=BLANCO,
            pady=12,
        ).pack()

        marco_res = tk.LabelFrame(
            self,
            text="Resultados del Sistema",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=6,
        )
        marco_res.pack(fill=tk.BOTH, expand=True, padx=20, pady=6)

        self.area_reportes = ScrolledText(
            marco_res, font=("Consolas", 11), padx=12, pady=12, state=tk.DISABLED
        )
        self.area_reportes.pack(fill=tk.BOTH, expand=True)

        btn_generar = tk.Button(
            self,
            text="Generar Reporte",
            font=("Segoe UI", 11, "bold"),
            bg=AMARILLO_BOTON,
            width=18,
            height=2,
            cursor="hand2",
            command=self.generar_reporte,
        )
        btn_generar.pack(pady=10)

        self.generar_reporte()

    def generar_reporte(self) -> None:
        mayor_precio = self.lista_productos.seleccionar_mayor_precio()
        mayor_stock = self.lista_productos.seleccionar_mayor_stock()

        txt_mayor_precio = (
            f"{mayor_precio.nombre} (S/ {mayor_precio.precio:.2f})"
            if mayor_precio
            else "Ninguno"
        )
        txt_mayor_stock = (
            f"{mayor_stock.nombre} ({mayor_stock.stock} unidades)"
            if mayor_stock
            else "Ninguno"
        )

        lineas = [
            "======================================================",
            "        REPORTE GENERAL DE GESTIÓN - TIENDAMASS       ",
            "======================================================",
            f"Clientes registrados      : {self.lista_clientes.contar_clientes()}",
            f"Productos disponibles     : {self.arbol_categorias.contar_total_productos()}",
            f"Categorías registradas    : {self.arbol_categorias.contar_categorias()}",
            f"Pedidos pendientes (Cola) : {self.cola_pedidos.contar_pedidos()}",
            f"Ventas registradas        : {self.historial_ventas.contar_ventas()}",
            "------------------------------------------------------",
            f"Cliente con más compras   : {self.historial_ventas.cliente_mas_frecuente()}",
            f"Producto más vendido      : {self.historial_ventas.producto_mas_vendido()}",
            f"Producto de mayor precio  : {txt_mayor_precio}",
            f"Producto con mayor stock  : {txt_mayor_stock}",
            "------------------------------------------------------",
            f"Total vendido acumulado   : S/ {self.historial_ventas.total_vendido():.2f}",
            "======================================================",
        ]

        self.area_reportes.configure(state=tk.NORMAL)
        self.area_reportes.delete("1.0", tk.END)
        self.area_reportes.insert(tk.END, "\n".join(lineas))
        self.area_reportes.configure(state=tk.DISABLED)
