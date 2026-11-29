import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from src.tiendamass.modelo.cola_pedidos import ColaPedidos
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.vista.estilos import (
    AMARILLO_BOTON,
    AMARILLO_MASS,
    AZUL_MASS,
    BLANCO,
    VERDE_ATENDER,
    centrar_ventana,
)
from src.tiendamass.vista.ventana_agregar_pedido import VentanaAgregarPedido


class VentanaPedidos(tk.Toplevel):
    """Ventana para visualizar, agregar y atender pedidos pendientes en cola FIFO."""

    def __init__(
        self,
        master: tk.Misc,
        cola_pedidos: ColaPedidos,
        lista_clientes: ListaClientes | None = None,
        lista_productos: ListaProductos | None = None,
    ) -> None:
        super().__init__(master)
        self.cola = cola_pedidos
        self.lista_clientes = lista_clientes
        self.lista_productos = lista_productos

        self.title("Pedidos Pendientes - TiendaMass")
        centrar_ventana(self, 780, 550)
        self.configure(bg=BLANCO)

        panel_titulo = tk.Frame(self, bg=BLANCO, pady=10)
        panel_titulo.pack(fill=tk.X)

        tk.Label(
            panel_titulo,
            text="Pedidos en Cola",
            font=("Segoe UI", 18, "bold"),
            bg=BLANCO,
        ).pack()

        self.lbl_contador = tk.Label(
            panel_titulo,
            text="Pedidos pendientes: 0",
            font=("Segoe UI", 11),
            bg=BLANCO,
        )
        self.lbl_contador.pack(pady=(4, 0))

        marco_lista = tk.LabelFrame(
            self,
            text="Lista de Pedidos Pendientes",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=6,
        )
        marco_lista.pack(fill=tk.BOTH, expand=True, padx=20, pady=6)

        self.area_pedidos = ScrolledText(
            marco_lista, font=("Consolas", 10), padx=10, pady=10, state=tk.DISABLED
        )
        self.area_pedidos.pack(fill=tk.BOTH, expand=True)

        panel_botones = tk.Frame(self, bg=BLANCO, pady=10)
        panel_botones.pack(fill=tk.X)

        contenedor_centro = tk.Frame(panel_botones, bg=BLANCO)
        contenedor_centro.pack()

        if self.lista_clientes is not None and self.lista_productos is not None:
            btn_nuevo = tk.Button(
                contenedor_centro,
                text="Nuevo Pedido",
                font=("Segoe UI", 11, "bold"),
                bg=AMARILLO_MASS,
                fg=AZUL_MASS,
                width=16,
                height=2,
                cursor="hand2",
                command=self._abrir_nuevo_pedido,
            )
            btn_nuevo.pack(side=tk.LEFT, padx=8)

        btn_actualizar = tk.Button(
            contenedor_centro,
            text="Actualizar Lista",
            font=("Segoe UI", 11, "bold"),
            bg=AMARILLO_BOTON,
            width=16,
            height=2,
            cursor="hand2",
            command=self.mostrar_pedidos,
        )
        btn_actualizar.pack(side=tk.LEFT, padx=8)

        btn_atender = tk.Button(
            contenedor_centro,
            text="Atender Pedido",
            font=("Segoe UI", 11, "bold"),
            bg=VERDE_ATENDER,
            width=16,
            height=2,
            cursor="hand2",
            command=self.atender_pedido,
        )
        btn_atender.pack(side=tk.LEFT, padx=8)

        self.mostrar_pedidos()

    def _abrir_nuevo_pedido(self) -> None:
        if self.lista_clientes is not None and self.lista_productos is not None:
            ventana = VentanaAgregarPedido(
                self, self.lista_clientes, self.lista_productos, self.cola
            )
            ventana.bind("<Destroy>", lambda _e: self.mostrar_pedidos())

    def _escribir_area(self, texto: str) -> None:
        self.area_pedidos.configure(state=tk.NORMAL)
        self.area_pedidos.delete("1.0", tk.END)
        self.area_pedidos.insert(tk.END, texto)
        self.area_pedidos.configure(state=tk.DISABLED)

    def atender_pedido(self) -> None:
        if self.cola.esta_vacia():
            self._escribir_area("No hay pedidos para atender.")
            self.lbl_contador.configure(text="Pedidos pendientes: 0")
            return

        factura = self.cola.desencolar()
        self.cola.guardar_en_archivo("src/recursos/pedidos.txt")
        if factura is None:
            return

        nombre_cli = factura.cliente.nombre_completo if factura.cliente else "Sin cliente"
        lineas = [
            "Pedido atendido (desencolado en orden FIFO):",
            f"Cliente: {nombre_cli}",
            f"Fecha: {factura.fecha}",
        ]
        for det in factura.detalles:
            lineas.append(f"   • Producto: {det.producto.nombre}")
            lineas.append(f"     Cantidad: {det.cantidad}")
            lineas.append(f"     Subtotal: S/ {det.subtotal:.2f}")
        lineas.append(f"Total del pedido: S/ {factura.total:.2f}")
        lineas.append("────────────────────────────────────")
        self._escribir_area("\n".join(lineas))
        self.lbl_contador.configure(
            text=f"Pedidos pendientes: {self.cola.contar_pedidos()}"
        )

    def mostrar_pedidos(self) -> None:
        pedidos = self.cola.obtener_pedidos()
        self.lbl_contador.configure(text=f"Pedidos pendientes: {len(pedidos)}")
        if not pedidos:
            self._escribir_area("No hay pedidos pendientes.")
            return

        lineas: list[str] = []
        for idx, factura in enumerate(pedidos, start=1):
            nombre_cli = factura.cliente.nombre_completo if factura.cliente else "Sin cliente"
            lineas.append(f"Pedido #{idx}")
            lineas.append(f"Cliente: {nombre_cli}")
            lineas.append(f"Fecha: {factura.fecha}")
            for det in factura.detalles:
                lineas.append(f"   • Producto: {det.producto.nombre}")
                lineas.append(f"     Cantidad: {det.cantidad}")
                lineas.append(f"     Subtotal: S/ {det.subtotal:.2f}")
            lineas.append(f"Total del pedido: S/ {factura.total:.2f}")
            lineas.append("────────────────────────────────────")
        self._escribir_area("\n".join(lineas))
