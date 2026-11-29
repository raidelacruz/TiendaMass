"""Pantalla de consulta del historial de ventas de demostración."""

from tkinter import Misc, ttk

import customtkinter as ctk

from controlador.historial_demo import ControladorHistorialDemo
from controlador.ventas_demo import FilaVentaDemo
from vista.pantallas.ventas import DetalleVentaDialog
from vista.tema import (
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


class HistorialScreen(ctk.CTkFrame):
    """Consulta de ventas demo compartidas con el módulo Ventas."""

    def __init__(
        self,
        master: Misc,
        controlador: ControladorHistorialDemo | None = None,
    ) -> None:
        super().__init__(master, fg_color=FONDO, corner_radius=0)
        self._controlador = controlador or ControladorHistorialDemo()
        self._active_dialog: ctk.CTkToplevel | None = None
        self._crear_interfaz()
        self._mostrar_ventas(self._controlador.ventas)

    def _crear_interfaz(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            self,
            text="Historial de Ventas",
            anchor="w",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 4))
        ctk.CTkLabel(
            self,
            text="Consulta las ventas registradas en esta sesión",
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
        filter_card.grid_columnconfigure(0, weight=3)
        filter_card.grid_columnconfigure(1, weight=2)

        self._search_entry = ctk.CTkEntry(
            filter_card,
            height=42,
            placeholder_text="Buscar por cliente o producto",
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

        self._date_entry = ctk.CTkEntry(
            filter_card,
            width=180,
            height=42,
            placeholder_text="Fecha (dd/MM/yyyy)",
            corner_radius=9,
            border_color="#CBD5E1",
        )
        self._date_entry.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=8,
            pady=(14, 8),
        )
        self._date_entry.bind("<KeyRelease>", self._buscar)

        ctk.CTkButton(
            filter_card,
            text="Limpiar",
            width=100,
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
            text="PILA DE VENTAS (LIFO) · Historial persistido en recursos/ventas.txt",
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
            text="Ventas más recientes primero",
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
            "TiendaMass.Historial.Treeview",
            background=BLANCO,
            fieldbackground=BLANCO,
            foreground=TEXTO,
            rowheight=36,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "TiendaMass.Historial.Treeview.Heading",
            background="#EAF2FF",
            foreground=AZUL_OSCURO,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map(
            "TiendaMass.Historial.Treeview",
            background=[("selected", AZUL)],
            foreground=[("selected", BLANCO)],
        )

        self._tree = ttk.Treeview(
            table_frame,
            columns=tuple(column[0] for column in COLUMNAS),
            show="headings",
            selectmode="browse",
            style="TiendaMass.Historial.Treeview",
        )
        for key, title, width in COLUMNAS:
            self._tree.heading(key, text=title, anchor="w")
            self._tree.column(
                key,
                width=width,
                minwidth=80,
                stretch=key == "cliente",
                anchor="w",
            )
        self._tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self._tree.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._tree.configure(yscrollcommand=scrollbar.set)
        self._tree.bind("<Double-1>", lambda _event: self._ver_detalle())

        self._empty_message = ctk.CTkLabel(
            table_card,
            text="No se encontraron ventas con esos filtros.",
            font=ctk.CTkFont(size=13),
            text_color=TEXTO_SECUNDARIO,
        )
        self._empty_message.grid(row=2, column=0, pady=(0, 12))

    def _crear_acciones(self) -> None:
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", pady=(14, 2))
        actions.grid_columnconfigure(0, weight=1)

        self._details_button = ctk.CTkButton(
            actions,
            text="Ver detalle",
            width=128,
            height=42,
            corner_radius=10,
            fg_color=BLANCO,
            hover_color="#EAF2FF",
            border_width=1,
            border_color=BORDE,
            text_color=AZUL_OSCURO,
            command=self._ver_detalle,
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

    def _buscar(self, _event: object | None = None) -> None:
        ventas = self._controlador.buscar(
            self._search_entry.get(),
            self._date_entry.get(),
        )
        self._mostrar_ventas(ventas)
        self._status.configure(
            text=f"Coincidencias: {len(ventas)}",
            text_color=TEXTO_SECUNDARIO,
        )

    def _limpiar_filtros(self) -> None:
        self._search_entry.delete(0, "end")
        self._date_entry.delete(0, "end")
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
                    self._controlador.cantidad_productos(venta),
                    f"S/ {self._controlador.calcular_total(venta):.2f}",
                ),
            )
        if ventas:
            self._empty_message.grid_remove()
        else:
            self._empty_message.grid()

    def _dialogo_abierto(self) -> bool:
        if self._active_dialog is not None and self._active_dialog.winfo_exists():
            self._active_dialog.lift()
            self._active_dialog.focus_force()
            return True
        return False

    def _ver_detalle(self) -> None:
        if self._dialogo_abierto():
            return
        seleccion = self._tree.selection()
        if not seleccion:
            self._status.configure(
                text="Selecciona una venta del historial para consultar el detalle.",
                text_color="#A12B2B",
            )
            return
        try:
            venta = self._controlador.detalle_venta(int(seleccion[0]))
        except (IndexError, ValueError):
            self._status.configure(
                text="No se pudieron leer los datos seleccionados.",
                text_color="#A12B2B",
            )
            return
        self._active_dialog = DetalleVentaDialog(
            self,
            venta,
            self._controlador.controlador_ventas,
        )
