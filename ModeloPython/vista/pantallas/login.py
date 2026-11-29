"""Pantalla de inicio de sesión de TiendaMass."""

from collections.abc import Callable

import customtkinter as ctk
from PIL import Image

from controlador.login import ControladorLogin
from util.rutas import ruta_recurso
from vista.tema import (
    AZUL,
    AZUL_OSCURO,
    BLANCO,
    ERROR,
    FONDO_LOGIN,
    TEXTO_SECUNDARIO,
)


class LoginScreen(ctk.CTkFrame):
    """Formulario de acceso; delega la autenticación al controlador."""

    def __init__(
        self,
        master: ctk.CTk,
        controlador: ControladorLogin,
        on_authenticated: Callable[[str], None],
    ) -> None:
        super().__init__(master, fg_color=FONDO_LOGIN)
        self._controlador = controlador
        self._on_authenticated = on_authenticated
        self._password_visible = False
        self._logo = ctk.CTkImage(
            light_image=Image.open(ruta_recurso("logo_tiendamass.png")),
            size=(250, 99),
        )

        card = ctk.CTkFrame(
            self,
            width=460,
            height=620,
            corner_radius=24,
            fg_color=BLANCO,
            border_width=1,
            border_color="#F1E7C5",
        )
        card.pack(expand=True, padx=32, pady=28)
        card.pack_propagate(False)

        ctk.CTkLabel(card, image=self._logo, text="").pack(pady=(34, 15))
        ctk.CTkLabel(
            card,
            text="Sistema de Gestión – Tienda Mass",
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(padx=24)
        ctk.CTkLabel(
            card,
            text="Ingresa tus credenciales para continuar",
            font=ctk.CTkFont(size=14),
            text_color=TEXTO_SECUNDARIO,
        ).pack(pady=(8, 24))

        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="x", padx=42)

        ctk.CTkLabel(
            form,
            text="Usuario",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", pady=(0, 7))
        self._username = ctk.CTkEntry(
            form,
            height=44,
            placeholder_text="Escribe tu usuario",
            corner_radius=10,
            border_color="#CBD5E1",
            fg_color="#FAFCFF",
        )
        self._username.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            form,
            text="Contraseña",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=AZUL_OSCURO,
        ).pack(fill="x", pady=(0, 7))
        password_row = ctk.CTkFrame(form, fg_color="transparent")
        password_row.pack(fill="x")
        self._password = ctk.CTkEntry(
            password_row,
            height=44,
            placeholder_text="Escribe tu contraseña",
            show="*",
            corner_radius=10,
            border_color="#CBD5E1",
            fg_color="#FAFCFF",
        )
        self._password.pack(side="left", fill="x", expand=True)
        self._toggle_button = ctk.CTkButton(
            password_row,
            text="Mostrar",
            width=78,
            height=40,
            corner_radius=9,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self._toggle_password,
        )
        self._toggle_button.pack(side="left", padx=(8, 0))

        self._message = ctk.CTkLabel(
            form,
            text="",
            anchor="w",
            justify="left",
            wraplength=360,
            font=ctk.CTkFont(size=13),
            text_color=ERROR,
        )
        self._message.pack(fill="x", pady=(10, 4))

        ctk.CTkButton(
            form,
            text="Iniciar sesión",
            height=48,
            corner_radius=11,
            fg_color=AZUL,
            hover_color="#0052A3",
            text_color=BLANCO,
            font=ctk.CTkFont(size=16, weight="bold"),
            command=self._submit,
        ).pack(fill="x", pady=(12, 12))

        ctk.CTkLabel(
            card,
            text="Acceso al sistema interno",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        ).pack(side="bottom", pady=(0, 22))

        self._username.bind("<Return>", self._submit)
        self._password.bind("<Return>", self._submit)
        self._username.focus_set()

    def _toggle_password(self) -> None:
        self._password_visible = not self._password_visible
        self._password.configure(show="" if self._password_visible else "*")
        self._toggle_button.configure(
            text="Ocultar" if self._password_visible else "Mostrar"
        )

    def _submit(self, _event: object | None = None) -> str:
        usuario = self._username.get().strip()
        clave = self._password.get().strip()

        if not usuario or not clave:
            self._message.configure(
                text="Ingresa el usuario y la contraseña.",
                text_color=ERROR,
            )
            return "break"

        try:
            autenticado = self._controlador.autenticar(usuario, clave)
        except (OSError, ValueError) as error:
            self._message.configure(
                text=f"No se pudo validar el acceso: {error}",
                text_color=ERROR,
            )
            return "break"

        if not autenticado:
            self._message.configure(
                text="Usuario o contraseña incorrectos.",
                text_color=ERROR,
            )
            self._password.delete(0, "end")
            self._password.focus_set()
            return "break"

        self._message.configure(text="")
        self._on_authenticated(usuario)
        return "break"
