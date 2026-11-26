"""Ventana raíz mínima; las pantallas se añadirán en etapas posteriores."""

import customtkinter as ctk


class TiendaMassApp(ctk.CTk):
    """Contenedor principal de la futura interfaz de TiendaMass."""

    def __init__(self) -> None:
        super().__init__()
        self.title("TiendaMass")
        self.geometry("1200x760")
        self.minsize(960, 640)

        ctk.CTkLabel(
            self,
            text="TiendaMass\nBase de interfaz preparada para las siguientes etapas",
            font=ctk.CTkFont(size=22, weight="bold"),
            justify="center",
        ).pack(expand=True)
