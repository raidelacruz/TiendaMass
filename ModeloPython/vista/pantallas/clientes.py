"""Interfaz de gestión de clientes, sin persistencia ni modelo de dominio."""

from collections.abc import Callable
from tkinter import Misc
from tkinter import ttk

import customtkinter as ctk

from controlador.clientes_demo import (
    ControladorClientesDemo,
    FilaClienteDemo,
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
    ("id", "ID", 90),
    ("dni", "DNI", 100),
    ("nombres", "Nombres", 150),
    ("apellidos", "Apellidos", 160),
    ("telefono", "Teléfono", 120),
    ("correo", "Correo", 220),
)


class ClientesScreen(ctk.CTkFrame):
    """Pantalla de clientes integrada en el área de contenido del dashboard."""

    def __init__(
        self,
        master: Misc,
        controlador: ControladorClientesDemo | None = None,
    ) -> None:
        super().__init__(master, fg_color=FONDO, corner_radius=0)
        self._controlador = controlador or ControladorClientesDemo()
        self._crear_interfaz()
        self._mostrar_filas(self._controlador.filas)

    def _crear_interfaz(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self._active_dialog: ctk.CTkToplevel | None = None

        ctk.CTkLabel(
            self,
            text="Gestión de Clientes",
            anchor="w",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 4))
        ctk.CTkLabel(
            self,
            text="Administra la información de tus clientes",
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
            placeholder_text="Buscar por nombre o DNI",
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
        self._clear_button = ctk.CTkButton(
            search_card,
            text="Limpiar",
            width=100,
            height=42,
            corner_radius=9,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self._limpiar_busqueda,
        )
        self._clear_button.grid(row=0, column=1, padx=(0, 16), pady=(14, 8))

        demo_badge = ctk.CTkFrame(
            search_card,
            fg_color="#FFF4C2",
            corner_radius=7,
        )
        demo_badge.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="w",
            padx=16,
            pady=(0, 14),
        )
        ctk.CTkLabel(
            demo_badge,
            text="DATOS DE DEMOSTRACIÓN · No son personas reales y no se guardan",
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
            text="Clientes",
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
            "TiendaMass.Clientes.Treeview",
            background=BLANCO,
            fieldbackground=BLANCO,
            foreground=TEXTO,
            rowheight=36,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "TiendaMass.Clientes.Treeview.Heading",
            background="#EAF2FF",
            foreground=AZUL_OSCURO,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )
        style.map(
            "TiendaMass.Clientes.Treeview",
            background=[("selected", AZUL)],
            foreground=[("selected", BLANCO)],
        )

        self._tree = ttk.Treeview(
            table_frame,
            columns=tuple(column[0] for column in COLUMNAS),
            show="headings",
            selectmode="browse",
            style="TiendaMass.Clientes.Treeview",
        )
        for key, title, width in COLUMNAS:
            self._tree.heading(key, text=title, anchor="w")
            self._tree.column(
                key,
                width=width,
                minwidth=75,
                stretch=key in {"nombres", "apellidos", "correo"},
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
        self._tree.bind("<Double-1>", lambda _event: self._ver_detalles())

        self._empty_message = ctk.CTkLabel(
            table_card,
            text="No hay coincidencias para la búsqueda.",
            font=ctk.CTkFont(size=13),
            text_color=TEXTO_SECUNDARIO,
        )
        self._empty_message.grid(row=2, column=0, pady=(0, 12))

    def _crear_acciones(self) -> None:
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=4, column=0, sticky="ew", pady=(14, 2))
        actions.grid_columnconfigure(0, weight=1)

        self._new_button = ctk.CTkButton(
            actions,
            text="+  Nuevo cliente",
            height=42,
            corner_radius=10,
            fg_color=AZUL,
            hover_color="#0052A3",
            text_color=BLANCO,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._nuevo_cliente,
        )
        self._new_button.grid(row=0, column=0, sticky="w")

        action_group = ctk.CTkFrame(actions, fg_color="transparent")
        action_group.grid(row=0, column=1, sticky="e")
        self._detail_button = self._action_button(
            action_group,
            "Ver detalles",
            self._ver_detalles,
        )
        self._edit_button = self._action_button(
            action_group,
            "Editar",
            self._editar_cliente,
        )
        self._delete_button = self._action_button(
            action_group,
            "Eliminar",
            self._eliminar_cliente,
            danger=True,
        )
        for index, button in enumerate(
            (self._detail_button, self._edit_button, self._delete_button)
        ):
            button.grid(row=0, column=index, padx=(8, 0))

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
    ) -> ctk.CTkButton:
        return ctk.CTkButton(
            master,
            text=text,
            width=116,
            height=42,
            corner_radius=10,
            fg_color="#FDECEC" if danger else BLANCO,
            hover_color="#F8DADA" if danger else "#EAF2FF",
            border_width=1,
            border_color="#F1C7C7" if danger else BORDE,
            text_color="#A12B2B" if danger else AZUL_OSCURO,
            command=command,
        )

    def _buscar(self, _event: object | None = None) -> None:
        filas = self._controlador.buscar(self._search_entry.get())
        self._mostrar_filas(filas)
        self._status.configure(
            text=f"Coincidencias: {len(filas)}",
            text_color=TEXTO_SECUNDARIO,
        )

    def _limpiar_busqueda(self) -> None:
        self._search_entry.delete(0, "end")
        self._mostrar_filas(self._controlador.filas)
        self._status.configure(text="", text_color=TEXTO_SECUNDARIO)

    def _mostrar_filas(self, filas: tuple[FilaClienteDemo, ...]) -> None:
        for item in self._tree.get_children():
            self._tree.delete(item)
        for fila in filas:
            self._tree.insert("", "end", iid=fila[0], values=fila)
        if filas:
            self._empty_message.grid_remove()
        else:
            self._empty_message.grid()

    def _fila_seleccionada(self) -> FilaClienteDemo | None:
        seleccion = self._tree.selection()
        if not seleccion:
            self._status.configure(
                text="Selecciona un cliente de demostración para continuar.",
                text_color="#A12B2B",
            )
            return None
        values = tuple(str(value) for value in self._tree.item(seleccion[0], "values"))
        if len(values) != 6:
            self._status.configure(
                text="No se pudieron leer los datos seleccionados.",
                text_color="#A12B2B",
            )
            return None
        return (
            values[0],
            values[1],
            values[2],
            values[3],
            values[4],
            values[5],
        )

    def _nuevo_cliente(self) -> None:
        if self._enfocar_dialogo_existente():
            return
        self._active_dialog = ClienteFormDialog(
            self,
            titulo="Nuevo cliente",
            controlador=self._controlador,
            on_saved=self._al_guardar_cliente,
        )

    def _editar_cliente(self) -> None:
        if self._enfocar_dialogo_existente():
            return
        fila = self._fila_seleccionada()
        if fila is not None:
            self._active_dialog = ClienteFormDialog(
                self,
                titulo="Editar cliente",
                fila=fila,
                controlador=self._controlador,
                on_saved=self._al_guardar_cliente,
            )

    def _al_guardar_cliente(self, mensaje: str) -> None:
        self._mostrar_filas(self._controlador.buscar(self._search_entry.get()))
        self._status.configure(text=mensaje, text_color="#18794E")

    def _ver_detalles(self) -> None:
        if self._enfocar_dialogo_existente():
            return
        fila = self._fila_seleccionada()
        if fila is not None:
            self._active_dialog = ClienteDetailsDialog(self, fila)

    def _enfocar_dialogo_existente(self) -> bool:
        if self._active_dialog is not None and self._active_dialog.winfo_exists():
            self._active_dialog.lift()
            self._active_dialog.focus_force()
            return True
        return False

    def _eliminar_cliente(self) -> None:
        fila = self._fila_seleccionada()
        if fila is None:
            return
        if hasattr(self._controlador, "eliminar_cliente"):
            if self._controlador.eliminar_cliente(fila[0]):
                self._mostrar_filas(self._controlador.buscar(self._search_entry.get()))
                self._status.configure(
                    text=f"Cliente '{fila[2]} {fila[3]}' eliminado y guardado en clientes.txt.",
                    text_color="#18794E",
                )
            else:
                self._status.configure(
                    text="No se encontró el cliente seleccionado.",
                    text_color="#A12B2B",
                )
        else:
            self._status.configure(
                text="La eliminación requiere el controlador real.",
                text_color=AZUL_OSCURO,
            )


class ClienteFormDialog(ctk.CTkToplevel):
    """Formulario de captura y guardado real de clientes."""

    CAMPOS = ("DNI", "Nombres", "Apellidos", "Teléfono", "Correo")

    def __init__(
        self,
        master: Misc,
        titulo: str,
        fila: FilaClienteDemo | None = None,
        controlador: object | None = None,
        on_saved: object | None = None,
    ) -> None:
        super().__init__(master)
        self.title(titulo)
        self.geometry("460x580")
        self.minsize(420, 540)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()
        self._fila_original = fila
        self._controlador = controlador
        self._on_saved = on_saved
        self._campos: dict[str, ctk.CTkEntry] = {}
        self._crear_formulario(fila)

    def _crear_formulario(self, fila: FilaClienteDemo | None) -> None:
        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(
            card,
            text=self.title(),
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(24, 4))
        ctk.CTkLabel(
            card,
            text="Completa los datos del cliente. Los cambios se guardan en clientes.txt.",
            anchor="w",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        ).pack(fill="x", padx=24, pady=(0, 16))

        values = fila[1:] if fila else ("", "", "", "", "")
        for label, value in zip(self.CAMPOS, values):
            ctk.CTkLabel(
                card,
                text=label,
                anchor="w",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=AZUL_OSCURO,
            ).pack(fill="x", padx=24, pady=(8, 4))
            entry = ctk.CTkEntry(
                card,
                height=40,
                corner_radius=9,
                border_color="#CBD5E1",
            )
            entry.pack(fill="x", padx=24)
            entry.insert(0, "" if value == "-" else value)
            self._campos[label] = entry

        self._message = ctk.CTkLabel(
            card,
            text="",
            anchor="w",
            justify="left",
            wraplength=360,
            font=ctk.CTkFont(size=12),
            text_color="#A12B2B",
        )
        self._message.pack(fill="x", padx=24, pady=(12, 4))

        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.pack(fill="x", padx=24, pady=(8, 22))
        ctk.CTkButton(
            buttons,
            text="Guardar cliente",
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
        values = tuple(entry.get() for entry in self._campos.values())
        if self._controlador is not None and hasattr(self._controlador, "agregar_cliente"):
            if self._fila_original is None:
                error = self._controlador.agregar_cliente(values)  # type: ignore[attr-defined]
                msg = "Cliente registrado y guardado en clientes.txt."
            else:
                error = self._controlador.editar_cliente(self._fila_original[0], values)  # type: ignore[attr-defined]
                msg = "Cliente actualizado y guardado en clientes.txt."
            if error:
                self._message.configure(text=error, text_color="#A12B2B")
                return
            if callable(self._on_saved):
                self._on_saved(msg)
            self.destroy()
            return
        error = ControladorClientesDemo.validar_formulario(values)
        if error:
            self._message.configure(text=error, text_color="#A12B2B")
            return
        self._message.configure(text="Datos válidos.", text_color="#18794E")


class ClienteDetailsDialog(ctk.CTkToplevel):
    """Vista de solo lectura para una fila de demostración."""

    def __init__(self, master: Misc, fila: FilaClienteDemo) -> None:
        super().__init__(master)
        self.title("Detalles del cliente")
        self.geometry("440x420")
        self.minsize(400, 380)
        self.configure(fg_color=FONDO)
        self.transient(master.winfo_toplevel())
        self.grab_set()

        card = ctk.CTkFrame(self, fg_color=BLANCO, corner_radius=18)
        card.pack(fill="both", expand=True, padx=22, pady=22)
        ctk.CTkLabel(
            card,
            text="Detalles del cliente",
            anchor="w",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", padx=24, pady=(24, 14))
        for (_, label, _), value in zip(COLUMNAS, fila):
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
