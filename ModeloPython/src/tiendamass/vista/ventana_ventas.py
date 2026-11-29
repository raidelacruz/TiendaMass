from datetime import datetime
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from src.tiendamass.modelo.arbol_categorias import ArbolCategorias
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.modelo.pila_ventas import PilaVentas
from src.tiendamass.modelo.registro_ventas import RegistroVentas
from src.tiendamass.modelo.venta import Venta
from src.tiendamass.vista.estilos import (
    AMARILLO_MASS,
    BLANCO,
    centrar_ventana,
    crear_encabezado,
    estilizar_boton_mass,
)


class VentanaVentas(tk.Toplevel):
    """
    Ventana para registrar ventas con selectores de clientes y categorías registradas.
    El stock se descuenta únicamente al confirmar la venta (Registrar Venta).
    """

    def __init__(
        self,
        master: tk.Misc,
        arbol: ArbolCategorias,
        registro: RegistroVentas,
        pila_ventas: PilaVentas,
        lista_clientes: ListaClientes | None = None,
    ) -> None:
        super().__init__(master)
        self.arbol = arbol
        self.registro = registro
        self.pila_ventas = pila_ventas
        self.lista_clientes = lista_clientes
        self.venta_actual: Venta | None = None

        self.title("Registro de Ventas - TiendaMass")
        centrar_ventana(self, 820, 560)
        self.configure(bg=BLANCO)

        crear_encabezado(self, "Registro de Ventas", alto=85)

        cuerpo = tk.Frame(self, bg=BLANCO, padx=16, pady=12)
        cuerpo.pack(fill=tk.BOTH, expand=True)

        panel_form = tk.LabelFrame(
            cuerpo,
            text="Datos de la Venta",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=12,
        )
        panel_form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))

        nombres_clientes = (
            [c.nombre_completo for c in self.lista_clientes.obtener_clientes_ordenados_por_nombre()]
            if self.lista_clientes is not None
            else []
        )
        tk.Label(panel_form, text="Cliente:", bg=BLANCO, font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", pady=6, padx=(0, 8)
        )
        self.cmb_cliente = ttk.Combobox(
            panel_form, font=("Segoe UI", 10), width=22, values=nombres_clientes
        )
        self.cmb_cliente.grid(row=0, column=1, sticky="ew", pady=6)

        tk.Label(panel_form, text="Categoría:", bg=BLANCO, font=("Segoe UI", 10)).grid(
            row=1, column=0, sticky="w", pady=6, padx=(0, 8)
        )
        self.cmb_categoria = ttk.Combobox(
            panel_form,
            font=("Segoe UI", 10),
            width=22,
            values=self.arbol.obtener_categorias_in_orden(),
        )
        self.cmb_categoria.grid(row=1, column=1, sticky="ew", pady=6)

        self.txt_id_producto = self._crear_campo(panel_form, "ID Producto:", 2)
        self.txt_cantidad = self._crear_campo(panel_form, "Cantidad:", 3)

        btn_agregar = tk.Button(
            panel_form,
            text="Agregar Producto",
            font=("Segoe UI", 10, "bold"),
            width=16,
            height=2,
            command=self.agregar_producto_a_venta,
        )
        estilizar_boton_mass(btn_agregar)
        btn_agregar.grid(row=4, column=0, padx=4, pady=(16, 4), sticky="ew")

        btn_registrar = tk.Button(
            panel_form,
            text="Registrar Venta",
            font=("Segoe UI", 10, "bold"),
            width=16,
            height=2,
            command=self.registrar_venta,
        )
        estilizar_boton_mass(btn_registrar)
        btn_registrar.grid(row=4, column=1, padx=4, pady=(16, 4), sticky="ew")

        btn_cancelar = tk.Button(
            panel_form,
            text="Cancelar Venta Actual",
            font=("Segoe UI", 9, "bold"),
            command=self.cancelar_venta_actual,
        )
        estilizar_boton_mass(btn_cancelar, bg_normal="#FDE2E2", bg_hover="#F8B4B4", fg="#7F1D1D")
        btn_cancelar.grid(row=5, column=0, columnspan=2, padx=4, pady=(6, 0), sticky="ew")

        panel_det = tk.LabelFrame(
            cuerpo,
            text="Detalle de Venta / Historial",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=6,
        )
        panel_det.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.area_salida = ScrolledText(
            panel_det, font=("Consolas", 10), padx=10, pady=10, state=tk.DISABLED
        )
        self.area_salida.pack(fill=tk.BOTH, expand=True)

        panel_sur = tk.Frame(self, bg=BLANCO)
        panel_sur.pack(fill=tk.X, side=tk.BOTTOM)

        panel_hist = tk.Frame(panel_sur, bg=BLANCO, pady=8)
        panel_hist.pack()

        btn_ver_hist = tk.Button(
            panel_hist,
            text="Ver Historial",
            font=("Segoe UI", 10, "bold"),
            width=18,
            command=self.mostrar_historial,
        )
        estilizar_boton_mass(btn_ver_hist)
        btn_ver_hist.pack(side=tk.LEFT, padx=10)

        btn_ver_pila = tk.Button(
            panel_hist,
            text="Ver Últimas Ventas",
            font=("Segoe UI", 10, "bold"),
            width=18,
            command=self.mostrar_historial_pila,
        )
        estilizar_boton_mass(btn_ver_pila)
        btn_ver_pila.pack(side=tk.LEFT, padx=10)

        tk.Frame(panel_sur, bg=AMARILLO_MASS, height=5).pack(fill=tk.X, side=tk.BOTTOM)

    def _crear_campo(self, padre: tk.Widget, etiqueta: str, fila: int) -> tk.Entry:
        tk.Label(padre, text=etiqueta, bg=BLANCO, font=("Segoe UI", 10)).grid(
            row=fila, column=0, sticky="w", pady=6, padx=(0, 8)
        )
        entrada = tk.Entry(padre, font=("Segoe UI", 10), width=22)
        entrada.grid(row=fila, column=1, sticky="ew", pady=6)
        return entrada

    def _escribir_salida(self, texto: str) -> None:
        self.area_salida.configure(state=tk.NORMAL)
        self.area_salida.delete("1.0", tk.END)
        self.area_salida.insert(tk.END, texto)
        self.area_salida.configure(state=tk.DISABLED)

    def _cantidad_reservada_en_carrito(self, id_producto: int) -> int:
        if self.venta_actual is None:
            return 0
        return sum(
            item.cantidad
            for item in self.venta_actual.productos_vendidos
            if item.producto.id == id_producto
        )

    def agregar_producto_a_venta(self) -> None:
        cliente = self.cmb_cliente.get().strip()
        categoria = self.cmb_categoria.get().strip()
        id_txt = self.txt_id_producto.get().strip()
        cant_txt = self.txt_cantidad.get().strip()

        if not cliente or not id_txt or not cant_txt:
            self._escribir_salida("Completa Cliente, ID Producto y Cantidad.")
            return

        try:
            id_prod = int(id_txt)
            cantidad = int(cant_txt)
        except ValueError:
            self._escribir_salida("ID o cantidad inválida.")
            return

        if cantidad <= 0:
            self._escribir_salida("La cantidad debe ser mayor que cero.")
            return

        if categoria:
            nodo = self.arbol.buscar_categoria(categoria)
            if nodo is None:
                self._escribir_salida(f"Categoría '{categoria}' no encontrada.")
                return
            encontrado = nodo.productos.buscar_producto_por_id(id_prod)
            if encontrado is None:
                self._escribir_salida(
                    f"Producto con ID {id_prod} no encontrado en la categoría '{nodo.categoria}'."
                )
                return
        else:
            encontrado = self.arbol.buscar_producto_por_id_global(id_prod)
            if encontrado is None:
                self._escribir_salida(f"Producto con ID {id_prod} no encontrado.")
                return
            self.cmb_categoria.set(encontrado.categoria)

        ya_en_carrito = self._cantidad_reservada_en_carrito(encontrado.id)
        if encontrado.stock > 0 and (ya_en_carrito + cantidad) > encontrado.stock:
            disponible = max(encontrado.stock - ya_en_carrito, 0)
            self._escribir_salida(
                f"Stock insuficiente para '{encontrado.nombre}'. "
                f"Disponible restante: {disponible} (Stock total: {encontrado.stock})."
            )
            return

        if self.venta_actual is None:
            fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
            self.venta_actual = Venta(cliente, fecha)

        self.venta_actual.agregar_producto(encontrado, cantidad)
        self._escribir_salida(
            f"Producto agregado al carrito (pendiente de confirmar):\n"
            f"{encontrado.nombre} x{cantidad}\n\n"
            f"Resumen parcial:\n{self.venta_actual}"
        )
        self.txt_id_producto.delete(0, tk.END)
        self.txt_cantidad.delete(0, tk.END)

    def cancelar_venta_actual(self) -> None:
        self.venta_actual = None
        self.txt_id_producto.delete(0, tk.END)
        self.txt_cantidad.delete(0, tk.END)
        self._escribir_salida("Venta actual cancelada. El stock no ha sido modificado.")

    def registrar_venta(self) -> None:
        if self.venta_actual is None or self.venta_actual.productos_vendidos.esta_vacia():
            self._escribir_salida("No hay productos en la venta actual.")
            return

        # Descuenta el stock solo al confirmar la venta
        for item in self.venta_actual.productos_vendidos:
            if item.producto.stock >= item.cantidad:
                item.producto.stock -= item.cantidad

        self.registro.registrar_venta(self.venta_actual)
        self.pila_ventas.apilar(self.venta_actual)
        self.registro.guardar_ventas_estructuradas("src/recursos/ventas.txt")
        self.arbol.guardar_todos_los_productos_en_archivo("src/recursos/productos.txt")

        self._escribir_salida(f"Venta registrada con éxito:\n\n{self.venta_actual}")
        self.venta_actual = None
        self.cmb_cliente.set("")
        self.cmb_categoria.set("")
        self.txt_id_producto.delete(0, tk.END)
        self.txt_cantidad.delete(0, tk.END)

    def mostrar_historial(self) -> None:
        if self.registro.esta_vacio():
            self._escribir_salida("No hay ventas registradas.")
        else:
            self._escribir_salida(
                f"Historial de Ventas (orden cronológico):\n\n{self.registro.mostrar_ventas()}"
            )

    def mostrar_historial_pila(self) -> None:
        if self.pila_ventas.esta_vacia():
            self._escribir_salida("No hay ventas en la pila.")
        else:
            self._escribir_salida(
                f"Últimas Ventas (Pila LIFO - orden inverso):\n\n{self.pila_ventas.mostrar_historial()}"
            )
