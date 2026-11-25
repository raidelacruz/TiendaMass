from datetime import datetime
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from src.tiendamass.modelo.cola_pedidos import ColaPedidos
from src.tiendamass.modelo.factura import Factura
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.vista.estilos import AMARILLO_BOTON, BLANCO, centrar_ventana


class VentanaAgregarPedido(tk.Toplevel):
    """Ventana para registrar un pedido pendiente con selectores de clientes y productos."""

    _contador_facturas: int = 1

    def __init__(
        self,
        master: tk.Misc,
        clientes: ListaClientes,
        productos: ListaProductos,
        cola: ColaPedidos,
    ) -> None:
        super().__init__(master)
        self.lista_clientes = clientes
        self.lista_productos = productos
        self.cola_pedidos = cola

        self.title("Agregar Pedido a la Cola - TiendaMass")
        centrar_ventana(self, 580, 440)
        self.configure(bg=BLANCO)

        panel_entrada = tk.LabelFrame(
            self,
            text="Datos del Pedido (selecciona o escribe el ID)",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=10,
        )
        panel_entrada.pack(fill=tk.X, padx=18, pady=(14, 6))

        opciones_clientes = self.lista_clientes.obtener_clientes_como_arreglo()
        opciones_productos = [
            f"{p.id} - {p.nombre} (S/ {p.precio:.2f})"
            for p in self.lista_productos.obtener_todos()
        ]

        tk.Label(panel_entrada, text="Cliente (ID):", bg=BLANCO, font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", pady=4, padx=(0, 10)
        )
        self.cmb_cliente = ttk.Combobox(
            panel_entrada, font=("Segoe UI", 10), values=opciones_clientes
        )
        self.cmb_cliente.grid(row=0, column=1, sticky="ew", pady=4)

        tk.Label(panel_entrada, text="Producto (ID):", bg=BLANCO, font=("Segoe UI", 10)).grid(
            row=1, column=0, sticky="w", pady=4, padx=(0, 10)
        )
        self.cmb_producto = ttk.Combobox(
            panel_entrada, font=("Segoe UI", 10), values=opciones_productos
        )
        self.cmb_producto.grid(row=1, column=1, sticky="ew", pady=4)

        tk.Label(panel_entrada, text="Cantidad:", bg=BLANCO, font=("Segoe UI", 10)).grid(
            row=2, column=0, sticky="w", pady=4, padx=(0, 10)
        )
        self.txt_cantidad = tk.Entry(panel_entrada, font=("Segoe UI", 10))
        self.txt_cantidad.grid(row=2, column=1, sticky="ew", pady=4)
        panel_entrada.columnconfigure(1, weight=1)

        panel_boton = tk.Frame(self, bg=BLANCO)
        panel_boton.pack(pady=6)

        btn_agregar = tk.Button(
            panel_boton,
            text="Agregar Pedido",
            font=("Segoe UI", 10, "bold"),
            bg=AMARILLO_BOTON,
            width=18,
            height=2,
            cursor="hand2",
            command=self.agregar_pedido,
        )
        btn_agregar.pack()

        marco_res = tk.LabelFrame(
            self,
            text="Resultado",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=6,
        )
        marco_res.pack(fill=tk.BOTH, expand=True, padx=18, pady=(4, 14))

        self.area_salida = ScrolledText(
            marco_res, font=("Consolas", 10), padx=10, pady=10, state=tk.DISABLED
        )
        self.area_salida.pack(fill=tk.BOTH, expand=True)

    @staticmethod
    def _extraer_id(valor: str) -> int:
        parte_id = valor.split("-", 1)[0].strip()
        return int(parte_id)

    def _escribir_salida(self, texto: str) -> None:
        self.area_salida.configure(state=tk.NORMAL)
        self.area_salida.delete("1.0", tk.END)
        self.area_salida.insert(tk.END, texto)
        self.area_salida.configure(state=tk.DISABLED)

    def agregar_pedido(self) -> None:
        cli_txt = self.cmb_cliente.get().strip()
        prod_txt = self.cmb_producto.get().strip()
        cant_txt = self.txt_cantidad.get().strip()

        if not cli_txt or not prod_txt or not cant_txt:
            self._escribir_salida("Completa todos los campos.")
            return

        try:
            id_cliente = self._extraer_id(cli_txt)
            id_producto = self._extraer_id(prod_txt)
            cantidad = int(cant_txt)
        except ValueError:
            self._escribir_salida("ID o cantidad inválida.")
            return

        if cantidad <= 0:
            self._escribir_salida("La cantidad debe ser mayor que cero.")
            return

        cliente = self.lista_clientes.buscar_cliente_por_id(id_cliente)
        producto = self.lista_productos.buscar_producto_por_id(id_producto)

        if cliente is None or producto is None:
            self._escribir_salida("Cliente o producto no encontrado.")
            return

        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        factura = Factura(VentanaAgregarPedido._contador_facturas, cliente, fecha)
        VentanaAgregarPedido._contador_facturas += 1
        factura.agregar_detalle(producto, cantidad)

        self.cola_pedidos.encolar(factura)
        self.cola_pedidos.guardar_en_archivo("src/recursos/pedidos.txt")

        self._escribir_salida(
            f"Pedido agregado correctamente a la cola.\n\n"
            f"Cliente: {cliente.nombre_completo}\n"
            f"Producto: {producto.nombre} x{cantidad}\n"
            f"Total estimado: S/ {factura.total:.2f}"
        )
        self.cmb_cliente.set("")
        self.cmb_producto.set("")
        self.txt_cantidad.delete(0, tk.END)
