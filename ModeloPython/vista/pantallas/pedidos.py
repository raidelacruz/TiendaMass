"""Interfaz de pedidos pendientes de demostración, sin persistencia."""

from collections.abc import Callable
from tkinter import Misc, ttk

import customtkinter as ctk

from controlador.pedidos_demo import (
    ESTADO_PENDIENTE,
    ControladorPedidosDemo,
    FilaPedidoDemo,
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
    ("id", "ID del pedido", 115),
    ("cliente", "Cliente", 220),
    ("fecha", "Fecha", 155),
    ("cantidad", "Cantidad de productos", 155),
    ("total", "Total", 110),
    ("estado", "Estado", 110),
)
TODOS_LOS_ESTADOS = "Todos los estados"


class PedidosScreen(ctk.CTkFrame):
    """Pantalla de la cola pendiente integrada al dashboard."""

    def __init__(
        self,
        master: Misc,
        controlador: ControladorPedidosDemo | None = None,
    ) -> None:
        super().__init__(master, fg_color=FONDO, corner_radius=0)
        self._controlador = controlador or ControladorPedidosDemo()
        self._active_dialog: ctk.CTkToplevel | None = None
        self._crear_interfaz()
        self._mostrar_filas(self._controlador.filas)

    def _crear_interfaz(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            self,
            text="Gestión de Pedidos",
            anchor="w",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 4))
        ctk.CTkLabel(
            self,
            text="Administra y consulta los pedidos registrados",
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
            placeholder_text="Buscar por ID del pedido o cliente",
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

        self._state_filter = ctk.CTkComboBox(
            filter_card,
            values=(TODOS_LOS_ESTADOS, ESTADO_PENDIENTE),
            width=200,
            height=42,
            corner_radius=9,
            state="readonly",
            command=lambda _value: self._filtrar(),
        )
        self._state_filter.set(TODOS_LOS_ESTADOS)
        self._state_filter.grid(row=0, column=1, padx=8, pady=(14, 8))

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

        badge = ctk.CTkFrame(filter_card, fg_color="#FFF4C2", corner_radius=7)
        badge.grid(row=1, column=0, columnspan=3, sticky="w", padx=16, pady=(0, 14))
        ctk.CTkLabel(
            badge,
            text=(
                "DATOS DE DEMOSTRACIÓN · Solo pedidos pendientes; "
                "atenderlos no modifica archivos"
            ),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#765A00",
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
            text="Pedidos pendientes",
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
            "TiendaMass.Pedidos.Treeview",
            background=BLANCO,
            fieldbackground=BLANCO,
            foreground=TEXTO,
            rowheight=36,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "TiendaMass.Pedidos.Treeview.Heading",
            background="#EAF2FF",
            foreground=AZUL_OSCURO,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map(
            "TiendaMass.Pedidos.Treeview",
            background=[("selected", AZUL)],
            foreground=[("selected", BLANCO)],
        )

        self._tree = ttk.Treeview(
            table_frame,
            columns=tuple(column[0] for column in COLUMNAS),
            show="headings",
            selectmode="browse",
            style="TiendaMass.Pedidos.Treeview",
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
        self._tree.tag_configure(
            "pendiente",
            foreground="#765A00",
            background="#FFF8DF",
        )
        self._tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self._tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._tree.configure(yscrollcommand=scrollbar.set)
        self._tree.bind("<Double-1>", lambda _event: self._ver_detalles())

        self._empty_message = ctk.CTkLabel(
            table_card,
            text="No hay pedidos que coincidan con los filtros.",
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
            text="+  Nuevo pedido",
            height=42,
            corner_radius=10,
            fg_color=AZUL,
            hover_color="#0052A3",
            text_color=BLANCO,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._nuevo_pedido,
        ).grid(row=0, column=0, sticky="w")

        group = ctk.CTkFrame(actions, fg_color="transparent")
        group.grid(row=0, column=1, sticky="e")
        self._details_button = self._action_button(
            group,
            "Ver detalles",
            self._ver_detalles,
        )
        self._attend_button = self._action_button(
            group,
            "Atender pedido",
            self._atender_pedido,
            highlight=True,
        )
        self._details_button.grid(row=0, column=0, padx=(6, 0))
        self._attend_button.grid(row=0, column=1, padx=(6, 0))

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
        highlight: bool = False,
    ) -> ctk.CTkButton:
        return ctk.CTkButton(
            master,
            text=text,
            width=136,
            height=42,
            corner_radius=10,
            fg_color=AMARILLO if highlight else BLANCO,
            hover_color="#F2C400" if highlight else "#EAF2FF",
            border_width=0 if highlight else 1,
            border_color=BORDE,
            text_color=AZUL_OSCURO,
            font=ctk.CTkFont(size=12, weight="bold" if highlight else "normal"),
            command=command,
        )

    def _filtrar(self, _event: object | None = None) -> None:
        state = self._state_filter.get()
        if state == TODOS_LOS_ESTADOS:
            state = ""
        filas = self._controlador.buscar(self._search_entry.get(), state)
        self._mostrar_filas(filas)
        self._status.configure(
            text=f"Coincidencias: {len(filas)}",
            text_color=TEXTO_SECUNDARIO,
        )

    def _limpiar_filtros(self) -> None:
        self._search_entry.delete(0, "end")
        self._state_filter.set(TODOS_LOS_ESTADOS)
        self._mostrar_filas(self._controlador.filas)
        self._status.configure(text="", text_color=TEXTO_SECUNDARIO)

    def _mostrar_filas(self, filas: tuple[FilaPedidoDemo, ...]) -> None:
        for item in self._tree.get_children():
            self._tree.delete(item)
        for fila in filas:
            self._tree.insert(
                "",
                "end",
                iid=fila[0],
                values=(
                    fila[0],
                    fila[1],
                    fila[2],
                    self._controlador.cantidad_productos(fila),
                    f"S/ {self._controlador.calcular_total(fila):.2f}",
                    ESTADO_PENDIENTE,
                ),
                tags=("pendiente",),
            )
        if filas:
            self._empty_message.grid_remove()
        else:
            self._empty_message.grid()

    def _fila_seleccionada(self) -> FilaPedidoDemo | None:
        selection = self._tree.selection()
        if not selection:
            self._status.configure(
                text="Selecciona un pedido de demostración para continuar.",
                text_color="#A12B2B",
            )
            return None
        pedido_id = selection[0]
        for fila in self._controlador.filas:
            if fila[0] == pedido_id:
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

    def _nuevo_pedido(self) -> None:
        if not self._dialogo_abierto():
            self._active_dialog = PedidoFormDialog(
                self,
                controlador=self._controlador,
                on_saved=self._al_guardar_pedido,
            )

    def _al_guardar_pedido(self) -> None:
        self._limpiar_filtros()
        self._status.configure(
            text="Pedido encolado correctamente y guardado en pedidos.txt.",
            text_color="#18794E",
        )

    def _ver_detalles(self) -> None:
        if self._dialogo_abierto():
            return
        fila = self._fila_seleccionada()
        if fila is not None:
            self._active_dialog = PedidoDetailsDialog(
                self,
                fila,
                self._controlador,
            )

    def _atender_pedido(self) -> None:
        if self._dialogo_abierto():
            return
        fila = self._controlador.atender_siguiente()
        if fila is None:
            self._status.configure(
                text="No hay pedidos pendientes para atender.",
                text_color=TEXTO_SECUNDARIO,
            )
            return
        self._limpiar_filtros()
        self._status.configure(
            text=f"{fila[0]} atendido en orden FIFO y actualizado en pedidos.txt.",
            text_color="#18794E",
        )
        self._active_dialog = PedidoDetailsDialog(
            self,
            fila,
            self._controlador,
            atendido=True,
        )


class PedidoFormDialog(ctk.CTkToplevel):
    """Formulario para encolar un nuevo pedido real en ColaPedidos."""

    CAMPOS = ("ID del cliente", "ID del producto", "Cantidad")

    def __init__(
        self,
        master: Misc,
        controlador: object | None = None,
        on_saved: object | None = None,
    ) -> None:
        super().__init__(master)
        self.title("Nuevo pedido")
        self.geometry("460x440")
        self.minsize(420, 400)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()
        self._controlador = controlador
        self._on_saved = on_saved
        self._fields: dict[str, ctk.CTkEntry] = {}
        self._crear_formulario()

    def _crear_formulario(self) -> None:
        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(
            card,
            text="Nuevo pedido",
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(22, 4))
        ctk.CTkLabel(
            card,
            text="Ingresa los IDs de cliente y producto y la cantidad. Se guarda en pedidos.txt.",
            anchor="w",
            justify="left",
            wraplength=360,
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        ).pack(fill="x", padx=24, pady=(0, 10))

        for label in self.CAMPOS:
            ctk.CTkLabel(
                card,
                text=label,
                anchor="w",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=AZUL_OSCURO,
            ).pack(fill="x", padx=24, pady=(8, 4))
            entry = ctk.CTkEntry(card, height=40, corner_radius=9)
            entry.pack(fill="x", padx=24)
            self._fields[label] = entry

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
            text="Guardar pedido",
            height=40,
            fg_color=AZUL,
            hover_color="#0052A3",
            command=self._validar,
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))
        ctk.CTkButton(
            buttons,
            text="Cerrar",
            height=40,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self.destroy,
        ).pack(side="left", expand=True, fill="x", padx=(6, 0))

    def _validar(self) -> None:
        valores = tuple(self._fields[label].get() for label in self.CAMPOS)
        if self._controlador is not None and hasattr(self._controlador, "agregar_pedido"):
            error = self._controlador.agregar_pedido(valores)  # type: ignore[attr-defined]
            if error:
                self._message.configure(text=error, text_color="#A12B2B")
                return
            if callable(self._on_saved):
                self._on_saved()
            self.destroy()
            return
        error = ControladorPedidosDemo.validar_formulario(valores)
        if error:
            self._message.configure(text=error, text_color="#A12B2B")
            return
        self._message.configure(text="Formato válido.", text_color="#18794E")


class PedidoDetailsDialog(ctk.CTkToplevel):
    """Detalles o comprobante de solo lectura para un pedido de demostración."""

    def __init__(
        self,
        master: Misc,
        fila: FilaPedidoDemo,
        controlador: ControladorPedidosDemo,
        *,
        atendido: bool = False,
    ) -> None:
        super().__init__(master)
        self.title("Pedido atendido" if atendido else "Detalles del pedido")
        self.geometry("560x520")
        self.minsize(500, 460)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()
        self._crear_interfaz(fila, controlador, atendido=atendido)

    def _crear_interfaz(
        self,
        fila: FilaPedidoDemo,
        controlador: ControladorPedidosDemo,
        *,
        atendido: bool,
    ) -> None:
        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(
            card,
            text="Comprobante de demostración" if atendido else "Detalles del pedido",
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(22, 10))

        self._dato(card, "ID del pedido", fila[0])
        self._dato(card, "Cliente", fila[1])
        self._dato(card, "Fecha", fila[2])
        self._dato(
            card,
            "Estado",
            "Atendido (demostración)" if atendido else ESTADO_PENDIENTE,
        )

        ctk.CTkLabel(
            card,
            text="Productos",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(12, 4))
        for product_id, name, price, quantity in fila[3]:
            subtotal = price * quantity
            ctk.CTkLabel(
                card,
                text=(
                    f"{product_id} · {name}  |  {quantity} × S/ {price:.2f} "
                    f"= S/ {subtotal:.2f}"
                ),
                anchor="w",
                wraplength=440,
                font=ctk.CTkFont(size=12),
                text_color=TEXTO,
            ).pack(fill="x", padx=24, pady=3)

        ctk.CTkLabel(
            card,
            text=(
                f"{controlador.cantidad_productos(fila)} unidades  ·  "
                f"Total: S/ {controlador.calcular_total(fila):.2f}"
            ),
            anchor="e",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(14, 6))
        if atendido:
            ctk.CTkLabel(
                card,
                text="Solo demostración: no se guardó ni se añadió al historial.",
                anchor="w",
                font=ctk.CTkFont(size=11),
                text_color=TEXTO_SECUNDARIO,
            ).pack(fill="x", padx=24, pady=(0, 4))
        ctk.CTkButton(
            card,
            text="Cerrar",
            height=40,
            fg_color=AZUL,
            hover_color="#0052A3",
            command=self.destroy,
        ).pack(fill="x", padx=24, pady=(12, 18))

    @staticmethod
    def _dato(master: Misc, etiqueta: str, valor: str) -> None:
        line = ctk.CTkFrame(master, fg_color="transparent")
        line.pack(fill="x", padx=24, pady=3)
        ctk.CTkLabel(
            line,
            text=etiqueta,
            width=120,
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
