"""Pantalla de ventas en memoria con catálogo y clientes de demostración."""

from collections.abc import Callable
from tkinter import Misc, ttk

import customtkinter as ctk

from controlador.ventas_demo import (
    ControladorVentasDemo,
    DetalleVentaDemo,
    FilaVentaDemo,
)
from vista.tema import (
    AMARILLO,
    AZUL,
    AZUL_OSCURO,
    BLANCO,
    BORDE,
    FONDO,
    TEXTO,
    TEXTO_SECUNDARIO,
)


COLUMNAS = (
    ("cliente", "Cliente", 220),
    ("fecha", "Fecha", 160),
    ("productos", "Productos", 120),
    ("total", "Total", 120),
)


class VentasScreen(ctk.CTkFrame):
    """Historial de ventas demo y punto de registro temporal."""

    def __init__(
        self,
        master: Misc,
        controlador: ControladorVentasDemo | None = None,
    ) -> None:
        super().__init__(master, fg_color=FONDO, corner_radius=0)
        self._controlador = controlador or ControladorVentasDemo()
        self._active_dialog: ctk.CTkToplevel | None = None
        self._crear_interfaz()
        self._mostrar_ventas(self._controlador.ventas)

    def _crear_interfaz(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            self,
            text="Gestión de Ventas",
            anchor="w",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 4))
        ctk.CTkLabel(
            self,
            text="Registra ventas y consulta sus productos y totales",
            anchor="w",
            font=ctk.CTkFont(size=14),
            text_color=TEXTO_SECUNDARIO,
        ).grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 16))

        self._crear_busqueda()
        self._crear_tabla()
        self._crear_acciones()

    def _crear_busqueda(self) -> None:
        search_card = ctk.CTkFrame(
            self,
            fg_color=BLANCO,
            corner_radius=14,
            border_width=1,
            border_color=BORDE,
        )
        search_card.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        search_card.grid_columnconfigure(0, weight=1)

        self._search_entry = ctk.CTkEntry(
            search_card,
            height=42,
            placeholder_text="Buscar por cliente, fecha o producto",
            corner_radius=9,
            border_color="#CBD5E1",
        )
        self._search_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(16, 8),
            pady=(14, 8),
        )
        self._search_entry.bind("<KeyRelease>", self._buscar)
        ctk.CTkButton(
            search_card,
            text="Limpiar",
            width=100,
            height=42,
            corner_radius=9,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self._limpiar_busqueda,
        ).grid(row=0, column=1, padx=(0, 16), pady=(14, 8))

        badge = ctk.CTkFrame(search_card, fg_color="#E8F5E9", corner_radius=7)
        badge.grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 14))
        ctk.CTkLabel(
            badge,
            text="PUNTO DE VENTA ACTIVO · Descuenta stock y guarda en recursos/ventas.txt",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#18794E",
        ).pack(padx=10, pady=6)

    def _crear_tabla(self) -> None:
        table_card = ctk.CTkFrame(
            self,
            fg_color=BLANCO,
            corner_radius=14,
            border_width=1,
            border_color=BORDE,
        )
        table_card.grid(row=3, column=0, sticky="nsew")
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            table_card,
            text="Ventas registradas",
            anchor="w",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 8))

        table_frame = ctk.CTkFrame(table_card, fg_color=BLANCO, corner_radius=8)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        style.configure(
            "TiendaMass.Ventas.Treeview",
            background=BLANCO,
            fieldbackground=BLANCO,
            foreground=TEXTO,
            rowheight=36,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "TiendaMass.Ventas.Treeview.Heading",
            background="#EAF2FF",
            foreground=AZUL_OSCURO,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map(
            "TiendaMass.Ventas.Treeview",
            background=[("selected", AZUL)],
            foreground=[("selected", BLANCO)],
        )

        self._tree = ttk.Treeview(
            table_frame,
            columns=tuple(column[0] for column in COLUMNAS),
            show="headings",
            selectmode="browse",
            style="TiendaMass.Ventas.Treeview",
        )
        for key, title, width in COLUMNAS:
            self._tree.heading(key, text=title, anchor="w")
            self._tree.column(
                key,
                width=width,
                minwidth=80,
                stretch=key in {"cliente"},
                anchor="w",
            )
        self._tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self._tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._tree.configure(yscrollcommand=scrollbar.set)
        self._tree.bind("<Double-1>", lambda _event: self._ver_detalle())

        self._empty_message = ctk.CTkLabel(
            table_card,
            text="No hay ventas que coincidan con la búsqueda.",
            font=ctk.CTkFont(size=13),
            text_color=TEXTO_SECUNDARIO,
        )
        self._empty_message.grid(row=2, column=0, pady=(0, 12))

    def _crear_acciones(self) -> None:
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", pady=(14, 2))
        actions.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            actions,
            text="+  Nueva venta",
            height=42,
            corner_radius=10,
            fg_color=AZUL,
            hover_color="#0052A3",
            text_color=BLANCO,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._nueva_venta,
        ).grid(row=0, column=0, sticky="w")

        self._details_button = self._action_button(
            actions,
            "Ver detalle",
            self._ver_detalle,
        )
        self._details_button.grid(row=0, column=1, sticky="e")
        self._status = ctk.CTkLabel(
            self,
            text="",
            anchor="w",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        )
        self._status.grid(row=5, column=0, sticky="ew", padx=4, pady=(4, 0))

    @staticmethod
    def _action_button(
        master: Misc,
        text: str,
        command: Callable[[], None],
    ) -> ctk.CTkButton:
        return ctk.CTkButton(
            master,
            text=text,
            width=128,
            height=42,
            corner_radius=10,
            fg_color=BLANCO,
            hover_color="#EAF2FF",
            border_width=1,
            border_color=BORDE,
            text_color=AZUL_OSCURO,
            command=command,
        )

    def _buscar(self, _event: object | None = None) -> None:
        ventas = self._controlador.buscar(self._search_entry.get())
        self._mostrar_ventas(ventas)
        self._status.configure(
            text=f"Coincidencias: {len(ventas)}",
            text_color=TEXTO_SECUNDARIO,
        )

    def _limpiar_busqueda(self) -> None:
        self._search_entry.delete(0, "end")
        self._mostrar_ventas(self._controlador.ventas)
        self._status.configure(text="", text_color=TEXTO_SECUNDARIO)

    def _mostrar_ventas(self, ventas: tuple[FilaVentaDemo, ...]) -> None:
        todas_las_ventas = self._controlador.ventas
        for item in self._tree.get_children():
            self._tree.delete(item)
        for venta in ventas:
            index = next(
                index
                for index, registrada in enumerate(todas_las_ventas)
                if registrada is venta
            )
            self._tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    venta[0],
                    venta[1],
                    sum(detalle[3] for detalle in venta[2]),
                    f"S/ {self._controlador.calcular_total(venta):.2f}",
                ),
            )
        if ventas:
            self._empty_message.grid_remove()
        else:
            self._empty_message.grid()

    def _venta_seleccionada(self) -> FilaVentaDemo | None:
        seleccion = self._tree.selection()
        if not seleccion:
            self._status.configure(
                text="Selecciona una venta de la lista para continuar.",
                text_color="#A12B2B",
            )
            return None
        index = int(seleccion[0])
        ventas = self._controlador.ventas
        if 0 <= index < len(ventas):
            return ventas[index]
        self._status.configure(
            text="No se pudieron leer los datos seleccionados.",
            text_color="#A12B2B",
        )
        return None

    def _dialogo_abierto(self) -> bool:
        if self._active_dialog is not None and self._active_dialog.winfo_exists():
            self._active_dialog.lift()
            self._active_dialog.focus_force()
            return True
        return False

    def _nueva_venta(self) -> None:
        if not self._dialogo_abierto():
            self._active_dialog = NuevaVentaDialog(
                self,
                controlador=self._controlador,
                on_registered=self._venta_registrada,
            )

    def _ver_detalle(self) -> None:
        if self._dialogo_abierto():
            return
        venta = self._venta_seleccionada()
        if venta is not None:
            self._active_dialog = DetalleVentaDialog(
                self,
                venta,
                self._controlador,
            )

    def _venta_registrada(self, venta: FilaVentaDemo) -> None:
        self._search_entry.delete(0, "end")
        self._mostrar_ventas(self._controlador.ventas)
        for item in self._tree.get_children():
            if self._tree.item(item, "values")[0] == venta[0] and int(item) == len(
                self._controlador.ventas
            ) - 1:
                self._tree.selection_set(item)
                break
        self._status.configure(
            text="Venta registrada solo en memoria; no se modificaron archivos.",
            text_color="#18794E",
        )


class NuevaVentaDialog(ctk.CTkToplevel):
    """Formulario para armar varias líneas y registrar la venta solo en memoria."""

    def __init__(
        self,
        master: Misc,
        *,
        controlador: ControladorVentasDemo,
        on_registered: Callable[[FilaVentaDemo], None],
    ) -> None:
        super().__init__(master)
        self.title("Nueva venta")
        self.geometry("760x700")
        self.minsize(680, 640)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()
        self._controlador = controlador
        self._on_registered = on_registered
        self._draft_client = ""
        self._draft_items: tuple[tuple[str, int], ...] = ()
        self._product_ids: dict[str, str] = {}
        self._crear_interfaz()

    def _crear_interfaz(self) -> None:
        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=20, pady=20)
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(4, weight=1)

        ctk.CTkLabel(
            card,
            text="Registrar venta",
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 2))
        ctk.CTkLabel(
            card,
            text="Selecciona un cliente y agrega uno o más productos de demostración.",
            anchor="w",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        ).grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 10))

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.grid(row=2, column=0, sticky="ew", padx=24)
        form.grid_columnconfigure((0, 1), weight=1, uniform="sale_fields")

        self._cliente_combo = self._crear_combo(
            form,
            "Cliente",
            self._controlador.clientes,
            row=0,
            column=0,
        )
        self._categoria_combo = self._crear_combo(
            form,
            "Categoría",
            self._controlador.categorias,
            row=0,
            column=1,
            command=self._actualizar_productos,
        )
        self._producto_combo = self._crear_combo(
            form,
            "Producto",
            (),
            row=2,
            column=0,
            command=self._actualizar_precio,
        )
        self._precio_label = ctk.CTkLabel(
            form,
            text="Precio unitario: selecciona un producto",
            anchor="w",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=AZUL_OSCURO,
        )
        self._precio_label.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(8, 0),
            pady=(0, 8),
        )

        quantity_panel = ctk.CTkFrame(form, fg_color="transparent")
        quantity_panel.grid(row=4, column=0, columnspan=2, sticky="ew")
        quantity_panel.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            quantity_panel,
            text="Cantidad",
            anchor="w",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", pady=(0, 4))
        self._cantidad_entry = ctk.CTkEntry(
            quantity_panel,
            height=40,
            corner_radius=9,
            placeholder_text="Cantidad entera mayor que cero",
        )
        self._cantidad_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(
            quantity_panel,
            text="Agregar producto",
            height=40,
            fg_color=AMARILLO,
            hover_color="#F2C400",
            text_color=AZUL_OSCURO,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._agregar_producto,
        ).grid(row=1, column=1, sticky="e")

        self._categoria_combo.set(
            self._controlador.categorias[0] if self._controlador.categorias else ""
        )
        self._actualizar_productos(self._categoria_combo.get())

        ctk.CTkLabel(
            card,
            text="Detalle de la venta",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=3, column=0, sticky="ew", padx=24, pady=(12, 6))
        self._crear_tabla_detalle(card)

        self._total_label = ctk.CTkLabel(
            card,
            text="Total: S/ 0.00",
            anchor="e",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=AZUL_OSCURO,
        )
        self._total_label.grid(row=5, column=0, sticky="ew", padx=24, pady=(8, 4))
        self._message = ctk.CTkLabel(
            card,
            text="",
            anchor="w",
            font=ctk.CTkFont(size=12),
            text_color="#A12B2B",
        )
        self._message.grid(row=6, column=0, sticky="ew", padx=24, pady=(0, 4))
        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.grid(row=7, column=0, sticky="ew", padx=24, pady=(6, 18))
        actions.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(
            actions,
            text="Registrar venta demo",
            height=42,
            fg_color=AZUL,
            hover_color="#0052A3",
            command=self._registrar_venta,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ctk.CTkButton(
            actions,
            text="Cancelar",
            height=42,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self.destroy,
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

    @staticmethod
    def _crear_combo(
        master: Misc,
        label: str,
        values: tuple[str, ...],
        *,
        row: int,
        column: int,
        command: Callable[[str], None] | None = None,
    ) -> ctk.CTkComboBox:
        ctk.CTkLabel(
            master,
            text=label,
            anchor="w",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(
            row=row,
            column=column,
            sticky="ew",
            padx=(0, 8) if column == 0 else (8, 0),
            pady=(0, 4),
        )
        combo = ctk.CTkComboBox(
            master,
            values=values,
            height=40,
            corner_radius=9,
            state="readonly",
            command=command,
        )
        combo.grid(
            row=row + 1,
            column=column,
            sticky="ew",
            padx=(0, 8) if column == 0 else (8, 0),
            pady=(0, 8),
        )
        return combo

    def _actualizar_productos(self, categoria: str) -> None:
        productos = self._controlador.productos_por_categoria(categoria)
        self._product_ids = {
            f"{producto[0]} | {producto[1]}": producto[0]
            for producto in productos
        }
        self._producto_combo.configure(values=tuple(self._product_ids))
        self._producto_combo.set("")
        self._precio_label.configure(text="Precio unitario: selecciona un producto")

    def _actualizar_precio(self, etiqueta: str) -> None:
        product_id = self._product_ids.get(etiqueta, "")
        producto = self._controlador.producto_por_id(product_id)
        if producto is None:
            self._precio_label.configure(text="Precio unitario: selecciona un producto")
            return
        self._precio_label.configure(text=f"Precio unitario: S/ {producto[2]:.2f}")

    def _crear_tabla_detalle(self, master: Misc) -> None:
        frame = ctk.CTkFrame(master, fg_color=BLANCO, corner_radius=8)
        frame.grid(row=4, column=0, sticky="nsew", padx=24)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)
        style = ttk.Style()
        style.configure(
            "TiendaMass.VentaDetalle.Treeview",
            background=BLANCO,
            fieldbackground=BLANCO,
            foreground=TEXTO,
            rowheight=30,
            font=("Segoe UI", 9),
            borderwidth=0,
        )
        style.configure(
            "TiendaMass.VentaDetalle.Treeview.Heading",
            background="#EAF2FF",
            foreground=AZUL_OSCURO,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        self._detail_tree = ttk.Treeview(
            frame,
            columns=("producto", "cantidad", "precio", "subtotal"),
            show="headings",
            height=6,
            style="TiendaMass.VentaDetalle.Treeview",
        )
        for key, title, width in (
            ("producto", "Producto", 300),
            ("cantidad", "Cantidad", 90),
            ("precio", "Precio unitario", 125),
            ("subtotal", "Subtotal", 125),
        ):
            self._detail_tree.heading(key, text=title, anchor="w")
            self._detail_tree.column(key, width=width, minwidth=70, anchor="w")
        self._detail_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=self._detail_tree.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._detail_tree.configure(yscrollcommand=scrollbar.set)

    def _agregar_producto(self) -> None:
        cliente = self._cliente_combo.get().strip()
        product_id = self._product_ids.get(self._producto_combo.get(), "")
        cantidad_texto = self._cantidad_entry.get()
        error = self._controlador.validar_linea_venta(
            cliente,
            product_id,
            cantidad_texto,
        )
        if error:
            self._mostrar_mensaje(error, error=True)
            return
        if self._draft_client and cliente != self._draft_client:
            self._mostrar_mensaje(
                "Una venta debe conservar el mismo cliente para todos sus productos.",
                error=True,
            )
            return
        self._draft_client = cliente
        self._draft_items += ((product_id, int(cantidad_texto.strip())),)
        self._actualizar_detalle()
        self._cantidad_entry.delete(0, "end")
        self._mostrar_mensaje("Producto agregado al detalle temporal.", error=False)

    def _actualizar_detalle(self) -> None:
        for item in self._detail_tree.get_children():
            self._detail_tree.delete(item)
        total = Decimal("0.00")
        for index, (product_id, quantity) in enumerate(self._draft_items):
            product = self._controlador.producto_por_id(product_id)
            if product is None:
                continue
            detalle: DetalleVentaDemo = (
                product[0],
                product[1],
                product[2],
                quantity,
            )
            subtotal = self._controlador.calcular_subtotal(detalle)
            total += subtotal
            self._detail_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    product[1],
                    quantity,
                    f"S/ {product[2]:.2f}",
                    f"S/ {subtotal:.2f}",
                ),
            )
        self._total_label.configure(text=f"Total: S/ {total:.2f}")

    def _registrar_venta(self) -> None:
        try:
            venta = self._controlador.registrar_venta(
                self._draft_client or self._cliente_combo.get().strip(),
                self._draft_items,
            )
        except ValueError as error:
            self._mostrar_mensaje(str(error), error=True)
            return
        self._on_registered(venta)
        self.destroy()

    def _mostrar_mensaje(self, mensaje: str, *, error: bool) -> None:
        self._message.configure(
            text=mensaje,
            text_color="#A12B2B" if error else "#18794E",
        )


class DetalleVentaDialog(ctk.CTkToplevel):
    """Ventana de solo lectura con los productos y cálculos de una venta."""

    def __init__(
        self,
        master: Misc,
        venta: FilaVentaDemo,
        controlador: ControladorVentasDemo,
    ) -> None:
        super().__init__(master)
        self.title("Detalle de venta")
        self.geometry("620x480")
        self.minsize(560, 420)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()

        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(
            card,
            text="Detalle de venta de demostración",
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(22, 8))
        self._dato(card, "Cliente", venta[0])
        self._dato(card, "Fecha", venta[1])

        ctk.CTkLabel(
            card,
            text="Productos",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(12, 5))
        for detalle in venta[2]:
            subtotal = controlador.calcular_subtotal(detalle)
            ctk.CTkLabel(
                card,
                text=(
                    f"{detalle[0]} · {detalle[1]}  |  {detalle[3]} × "
                    f"S/ {detalle[2]:.2f} = S/ {subtotal:.2f}"
                ),
                anchor="w",
                wraplength=500,
                font=ctk.CTkFont(size=12),
                text_color=TEXTO,
            ).pack(fill="x", padx=24, pady=3)
        ctk.CTkLabel(
            card,
            text=f"Total: S/ {controlador.calcular_total(venta):.2f}",
            anchor="e",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(14, 8))
        ctk.CTkLabel(
            card,
            text="Los datos de demostración no se guardan en archivos.",
            anchor="w",
            font=ctk.CTkFont(size=11),
            text_color=TEXTO_SECUNDARIO,
        ).pack(fill="x", padx=24, pady=(0, 6))
        ctk.CTkButton(
            card,
            text="Cerrar",
            height=40,
            fg_color=AZUL,
            hover_color="#0052A3",
            command=self.destroy,
        ).pack(fill="x", padx=24, pady=(8, 18))

    @staticmethod
    def _dato(master: Misc, etiqueta: str, valor: str) -> None:
        line = ctk.CTkFrame(master, fg_color="transparent")
        line.pack(fill="x", padx=24, pady=3)
        ctk.CTkLabel(
            line,
            text=etiqueta,
            width=90,
            anchor="w",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=TEXTO_SECUNDARIO,
        ).pack(side="left")
        ctk.CTkLabel(
            line,
            text=valor,
            anchor="w",
            font=ctk.CTkFont(size=13),
            text_color=TEXTO,
        ).pack(side="left", fill="x", expand=True)
