"""Interfaz del catálogo de demostración, sin persistencia ni entidad de dominio."""

from collections.abc import Callable
from tkinter import Misc, ttk

import customtkinter as ctk

from controlador.productos_demo import (
    CATEGORIAS_DEMO,
    ControladorProductosDemo,
    FilaProductoDemo,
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
    ("id", "ID", 120),
    ("nombre", "Nombre", 220),
    ("precio", "Precio", 100),
    ("categoria", "Categoría", 160),
    ("stock", "Stock", 85),
    ("estado", "Estado", 110),
)
TODAS_LAS_CATEGORIAS = "Todas las categorías"


class ProductosScreen(ctk.CTkFrame):
    """Pantalla de productos integrada al área principal del dashboard."""

    def __init__(
        self,
        master: Misc,
        controlador: ControladorProductosDemo | None = None,
    ) -> None:
        super().__init__(master, fg_color=FONDO, corner_radius=0)
        self._controlador = controlador or ControladorProductosDemo()
        self._active_dialog: ctk.CTkToplevel | None = None
        self._crear_interfaz()
        self._mostrar_filas(self._controlador.filas)

    def _crear_interfaz(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            self,
            text="Gestión de Productos",
            anchor="w",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 4))
        ctk.CTkLabel(
            self,
            text="Administra el catálogo y el stock de productos",
            anchor="w",
            font=ctk.CTkFont(size=14),
            text_color=TEXTO_SECUNDARIO,
        ).grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 16))

        self._crear_filtros()
        self._crear_tabla()
        self._crear_acciones()

    def _crear_filtros(self) -> None:
        filter_card = ctk.CTkFrame(
            self,
            fg_color=BLANCO,
            corner_radius=14,
            border_width=1,
            border_color=BORDE,
        )
        filter_card.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        filter_card.grid_columnconfigure(0, weight=1)

        self._search_entry = ctk.CTkEntry(
            filter_card,
            height=42,
            placeholder_text="Buscar por nombre o ID",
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
        self._search_entry.bind("<KeyRelease>", self._filtrar)

        self._category_filter = ctk.CTkComboBox(
            filter_card,
            values=(TODAS_LAS_CATEGORIAS, *self._controlador.categorias),
            width=220,
            height=42,
            corner_radius=9,
            state="readonly",
            command=lambda _value: self._filtrar(),
        )
        self._category_filter.set(TODAS_LAS_CATEGORIAS)
        self._category_filter.grid(
            row=0,
            column=1,
            padx=8,
            pady=(14, 8),
        )

        ctk.CTkButton(
            filter_card,
            text="Limpiar filtros",
            width=120,
            height=42,
            corner_radius=9,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self._limpiar_filtros,
        ).grid(row=0, column=2, padx=(8, 16), pady=(14, 8))

        badge = ctk.CTkFrame(filter_card, fg_color="#E8F5E9", corner_radius=7)
        badge.grid(row=1, column=0, columnspan=3, sticky="w", padx=16, pady=(0, 14))
        ctk.CTkLabel(
            badge,
            text="ÁRBOL BINARIO DE CATEGORÍAS · Guardado automático en recursos/productos.txt",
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
            text="Catálogo de productos",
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
            "TiendaMass.Productos.Treeview",
            background=BLANCO,
            fieldbackground=BLANCO,
            foreground=TEXTO,
            rowheight=36,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "TiendaMass.Productos.Treeview.Heading",
            background="#EAF2FF",
            foreground=AZUL_OSCURO,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map(
            "TiendaMass.Productos.Treeview",
            background=[("selected", AZUL)],
            foreground=[("selected", BLANCO)],
        )

        self._tree = ttk.Treeview(
            table_frame,
            columns=tuple(column[0] for column in COLUMNAS),
            show="headings",
            selectmode="browse",
            style="TiendaMass.Productos.Treeview",
        )
        for key, title, width in COLUMNAS:
            self._tree.heading(key, text=title, anchor="w")
            self._tree.column(
                key,
                width=width,
                minwidth=70,
                stretch=key in {"nombre", "categoria"},
                anchor="w",
            )
        self._tree.tag_configure("disponible", foreground="#18794E")
        self._tree.tag_configure("agotado", foreground="#A12B2B")
        self._tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self._tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._tree.configure(yscrollcommand=scrollbar.set)
        self._tree.bind("<Double-1>", lambda _event: self._ver_detalles())

        self._empty_message = ctk.CTkLabel(
            table_card,
            text="No hay productos que coincidan con los filtros.",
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
            text="+  Nuevo producto",
            height=42,
            corner_radius=10,
            fg_color=AZUL,
            hover_color="#0052A3",
            text_color=BLANCO,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._nuevo_producto,
        ).grid(row=0, column=0, sticky="w")

        group = ctk.CTkFrame(actions, fg_color="transparent")
        group.grid(row=0, column=1, sticky="e")
        buttons = (
            self._action_button(group, "Ver detalles", self._ver_detalles),
            self._action_button(group, "Editar", self._editar_producto),
            self._action_button(group, "Eliminar", self._eliminar_producto, danger=True),
            self._action_button(group, "+ Stock", self._aumentar_stock, highlight=True),
            self._action_button(group, "− Stock", self._disminuir_stock),
        )
        for index, button in enumerate(buttons):
            button.grid(row=0, column=index, padx=(6, 0))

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
        *,
        danger: bool = False,
        highlight: bool = False,
    ) -> ctk.CTkButton:
        return ctk.CTkButton(
            master,
            text=text,
            width=112,
            height=42,
            corner_radius=10,
            fg_color=(
                "#FDECEC"
                if danger
                else AMARILLO
                if highlight
                else BLANCO
            ),
            hover_color=(
                "#F8DADA"
                if danger
                else "#F2C400"
                if highlight
                else "#EAF2FF"
            ),
            border_width=0 if highlight else 1,
            border_color="#F1C7C7" if danger else BORDE,
            text_color="#A12B2B" if danger else AZUL_OSCURO,
            font=ctk.CTkFont(size=12, weight="bold" if highlight else "normal"),
            command=command,
        )

    def _filtrar(self, _event: object | None = None) -> None:
        category = self._category_filter.get()
        if category == TODAS_LAS_CATEGORIAS:
            category = ""
        filas = self._controlador.buscar(self._search_entry.get(), category)
        self._mostrar_filas(filas)
        self._status.configure(
            text=f"Coincidencias: {len(filas)}",
            text_color=TEXTO_SECUNDARIO,
        )

    def _limpiar_filtros(self) -> None:
        self._search_entry.delete(0, "end")
        self._category_filter.set(TODAS_LAS_CATEGORIAS)
        self._mostrar_filas(self._controlador.filas)
        self._status.configure(text="", text_color=TEXTO_SECUNDARIO)

    def _mostrar_filas(self, filas: tuple[FilaProductoDemo, ...]) -> None:
        for item in self._tree.get_children():
            self._tree.delete(item)
        for product_id, name, price, category, stock in filas:
            state = "Disponible" if stock > 0 else "Agotado"
            tag = "disponible" if stock > 0 else "agotado"
            self._tree.insert(
                "",
                "end",
                iid=product_id,
                values=(
                    product_id,
                    name,
                    f"S/ {price:.2f}",
                    category,
                    stock,
                    state,
                ),
                tags=(tag,),
            )
        if filas:
            self._empty_message.grid_remove()
        else:
            self._empty_message.grid()

    def _fila_seleccionada(self) -> FilaProductoDemo | None:
        selection = self._tree.selection()
        if not selection:
            self._status.configure(
                text="Selecciona un producto de la lista para continuar.",
                text_color="#A12B2B",
            )
            return None
        product_id = selection[0]
        for fila in self._controlador.filas:
            if fila[0] == product_id:
                return fila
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

    def _nuevo_producto(self) -> None:
        if not self._dialogo_abierto():
            self._active_dialog = ProductoFormDialog(
                self,
                titulo="Nuevo producto",
                categorias=self._controlador.categorias,
                controlador=self._controlador,
                on_saved=self._al_guardar_producto,
            )

    def _editar_producto(self) -> None:
        if self._dialogo_abierto():
            return
        fila = self._fila_seleccionada()
        if fila is not None:
            self._active_dialog = ProductoFormDialog(
                self,
                titulo="Editar producto",
                fila=fila,
                categorias=self._controlador.categorias,
                controlador=self._controlador,
                on_saved=self._al_guardar_producto,
            )

    def _al_guardar_producto(self, mensaje: str) -> None:
        self._category_filter.configure(
            values=(TODAS_LAS_CATEGORIAS, *self._controlador.categorias)
        )
        self._filtrar()
        self._status.configure(text=mensaje, text_color="#18794E")

    def _ver_detalles(self) -> None:
        if self._dialogo_abierto():
            return
        fila = self._fila_seleccionada()
        if fila is not None:
            self._active_dialog = ProductoDetailsDialog(self, fila)

    def _eliminar_producto(self) -> None:
        fila = self._fila_seleccionada()
        if fila is None:
            return
        if hasattr(self._controlador, "eliminar_producto"):
            if self._controlador.eliminar_producto(fila[0]):
                self._category_filter.configure(
                    values=(TODAS_LAS_CATEGORIAS, *self._controlador.categorias)
                )
                self._filtrar()
                self._status.configure(
                    text=f"Producto '{fila[1]}' eliminado y guardado en productos.txt.",
                    text_color="#18794E",
                )
            else:
                self._status.configure(
                    text="No se encontró el producto seleccionado.",
                    text_color="#A12B2B",
                )
        else:
            self._status.configure(
                text="La eliminación requiere el controlador real.",
                text_color=AZUL_OSCURO,
            )

    def _aumentar_stock(self) -> None:
        self._abrir_dialogo_stock(aumentar=True)

    def _disminuir_stock(self) -> None:
        self._abrir_dialogo_stock(aumentar=False)

    def _abrir_dialogo_stock(self, *, aumentar: bool) -> None:
        if self._dialogo_abierto():
            return
        fila = self._fila_seleccionada()
        if fila is not None:
            self._active_dialog = StockDialog(
                self,
                fila,
                aumentar=aumentar,
                controlador=self._controlador,
                on_updated=lambda: self._actualizar_stock(fila[0]),
            )

    def _actualizar_stock(self, product_id: str) -> None:
        self._mostrar_filas(
            self._controlador.buscar(
                self._search_entry.get(),
                ""
                if self._category_filter.get() == TODAS_LAS_CATEGORIAS
                else self._category_filter.get(),
            )
        )
        self._tree.selection_set(product_id)
        self._status.configure(
            text="Stock actualizado y guardado en productos.txt.",
            text_color="#18794E",
        )


class ProductoFormDialog(ctk.CTkToplevel):
    """Formulario de captura y guardado real de productos."""

    CAMPOS = ("Nombre", "Precio", "Categoría", "Stock")

    def __init__(
        self,
        master: Misc,
        titulo: str,
        *,
        fila: FilaProductoDemo | None = None,
        categorias: tuple[str, ...] = CATEGORIAS_DEMO,
        controlador: object | None = None,
        on_saved: object | None = None,
    ) -> None:
        super().__init__(master)
        self.title(titulo)
        self.geometry("470x550")
        self.minsize(430, 510)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()
        self._fila_original = fila
        self._controlador = controlador
        self._on_saved = on_saved
        self._fields: dict[str, ctk.CTkEntry | ctk.CTkComboBox] = {}
        self._crear_formulario(fila, categorias)

    def _crear_formulario(
        self,
        fila: FilaProductoDemo | None,
        categorias: tuple[str, ...],
    ) -> None:
        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(
            card,
            text=self.title(),
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(22, 4))
        ctk.CTkLabel(
            card,
            text="Completa los datos del producto. Los cambios se guardan en productos.txt.",
            anchor="w",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        ).pack(fill="x", padx=24, pady=(0, 10))

        values = (
            (fila[1], f"{fila[2]:.2f}", fila[3], str(fila[4]))
            if fila
            else ("", "", "", "")
        )
        for label, value in zip(self.CAMPOS, values):
            ctk.CTkLabel(
                card,
                text=label,
                anchor="w",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=AZUL_OSCURO,
            ).pack(fill="x", padx=24, pady=(8, 4))
            if label == "Categoría":
                field: ctk.CTkEntry | ctk.CTkComboBox = ctk.CTkComboBox(
                    card,
                    values=categorias,
                    height=40,
                    corner_radius=9,
                    state="normal",
                )
                if value:
                    field.set(value)
            else:
                field = ctk.CTkEntry(card, height=40, corner_radius=9)
                field.insert(0, value)
            field.pack(fill="x", padx=24)
            self._fields[label] = field

        self._message = ctk.CTkLabel(
            card,
            text="",
            anchor="w",
            justify="left",
            wraplength=360,
            font=ctk.CTkFont(size=12),
            text_color="#A12B2B",
        )
        self._message.pack(fill="x", padx=24, pady=(10, 2))
        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.pack(fill="x", padx=24, pady=(8, 18))
        ctk.CTkButton(
            buttons,
            text="Guardar producto",
            height=40,
            fg_color=AZUL,
            hover_color="#0052A3",
            command=self._validar,
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(
            buttons,
            text="Cancelar",
            height=40,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self.destroy,
        ).pack(side="left", expand=True, fill="x", padx=(6, 0))

    def _validar(self) -> None:
        values = tuple(self._fields[label].get() for label in self.CAMPOS)
        if self._controlador is not None and hasattr(self._controlador, "agregar_producto"):
            if self._fila_original is None:
                error = self._controlador.agregar_producto(values)  # type: ignore[attr-defined]
                msg = "Producto agregado y guardado en productos.txt."
            else:
                error = self._controlador.editar_producto(self._fila_original[0], values)  # type: ignore[attr-defined]
                msg = "Producto actualizado y guardado en productos.txt."
            if error:
                self._message.configure(text=error, text_color="#A12B2B")
                return
            if callable(self._on_saved):
                self._on_saved(msg)
            self.destroy()
            return
        error = ControladorProductosDemo.validar_formulario(values)
        if error:
            self._message.configure(text=error, text_color="#A12B2B")
            return
        self._message.configure(text="Datos válidos.", text_color="#18794E")


class ProductoDetailsDialog(ctk.CTkToplevel):
    """Vista de solo lectura para una fila de demostración."""

    def __init__(self, master: Misc, fila: FilaProductoDemo) -> None:
        super().__init__(master)
        self.title("Detalles del producto")
        self.geometry("440x420")
        self.minsize(400, 380)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()

        product_id, name, price, category, stock = fila
        values = (
            product_id,
            name,
            f"S/ {price:.2f}",
            category,
            str(stock),
            "Disponible" if stock > 0 else "Agotado",
        )
        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(
            card,
            text="Detalles del producto",
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(24, 14))
        for (_, label, _), value in zip(COLUMNAS, values):
            line = ctk.CTkFrame(card, fg_color="transparent")
            line.pack(fill="x", padx=24, pady=5)
            ctk.CTkLabel(
                line,
                text=label,
                width=92,
                anchor="w",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=TEXTO_SECUNDARIO,
            ).pack(side="left")
            ctk.CTkLabel(
                line,
                text=value,
                anchor="w",
                font=ctk.CTkFont(size=13),
                text_color=TEXTO,
            ).pack(side="left", fill="x", expand=True)
        ctk.CTkButton(
            card,
            text="Cerrar",
            height=40,
            fg_color=AZUL,
            hover_color="#0052A3",
            command=self.destroy,
        ).pack(fill="x", padx=24, pady=(18, 22))


class StockDialog(ctk.CTkToplevel):
    """Diálogo para ajustar stock únicamente en los datos temporales."""

    def __init__(
        self,
        master: Misc,
        fila: FilaProductoDemo,
        *,
        aumentar: bool,
        controlador: ControladorProductosDemo,
        on_updated: Callable[[], None],
    ) -> None:
        super().__init__(master)
        self.title("Aumentar stock" if aumentar else "Disminuir stock")
        self.geometry("420x330")
        self.minsize(390, 310)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()
        self._product_id = fila[0]
        self._aumentar = aumentar
        self._controlador = controlador
        self._on_updated = on_updated
        self._crear_interfaz(fila)

    def _crear_interfaz(self, fila: FilaProductoDemo) -> None:
        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        action = "Aumentar" if self._aumentar else "Disminuir"
        ctk.CTkLabel(
            card,
            text=f"{action} stock",
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(22, 4))
        ctk.CTkLabel(
            card,
            text=f"{fila[1]} · stock actual: {fila[4]}",
            anchor="w",
            font=ctk.CTkFont(size=13),
            text_color=TEXTO_SECUNDARIO,
        ).pack(fill="x", padx=24, pady=(0, 14))
        ctk.CTkLabel(
            card,
            text="Cantidad entera",
            anchor="w",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(4, 4))
        self._quantity = ctk.CTkEntry(card, height=40, corner_radius=9)
        self._quantity.pack(fill="x", padx=24)
        self._message = ctk.CTkLabel(
            card,
            text="",
            anchor="w",
            font=ctk.CTkFont(size=12),
            text_color="#A12B2B",
        )
        self._message.pack(fill="x", padx=24, pady=(8, 0))
        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.pack(fill="x", padx=24, pady=(8, 18))
        ctk.CTkButton(
            buttons,
            text=f"{action} en demostración",
            height=40,
            fg_color=AZUL,
            hover_color="#0052A3",
            command=self._aplicar,
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(
            buttons,
            text="Cancelar",
            height=40,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self.destroy,
        ).pack(side="left", expand=True, fill="x", padx=(6, 0))

    def _aplicar(self) -> None:
        raw_quantity = self._quantity.get().strip()
        if not raw_quantity.isdecimal():
            self._message.configure(
                text="Ingresa una cantidad entera mayor que cero.",
                text_color="#A12B2B",
            )
            return
        error = self._controlador.ajustar_stock(
            self._product_id,
            int(raw_quantity),
            aumentar=self._aumentar,
        )
        if error:
            self._message.configure(text=error, text_color="#A12B2B")
            return
        self._on_updated()
        self.destroy()
