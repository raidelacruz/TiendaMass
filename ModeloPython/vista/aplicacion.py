"""Ventana raíz que coordina el login, dashboard y cierre de sesión."""

import customtkinter as ctk

from controlador.dashboard import ControladorDashboard
from controlador.login import ControladorLogin
from vista.pantallas import DashboardScreen, LoginScreen
from vista.tema import FONDO_LOGIN


class TiendaMassApp(ctk.CTk):
    """Ventana principal de TiendaMass."""

    def __init__(self, controlador_login: ControladorLogin) -> None:
        super().__init__()
        ctk.set_appearance_mode("light")
        self.title("TiendaMass - Inicio de sesión")
        self.geometry("600x700")
        self.minsize(560, 690)
        self.configure(fg_color=FONDO_LOGIN)
        self._centrar_ventana()
        self._controlador_login = controlador_login
        self._controlador_dashboard = ControladorDashboard()
        self._usuario_actual: str | None = None
        self._dashboard_screen: DashboardScreen | None = None

        self._mostrar_login()

    def _centrar_ventana(self) -> None:
        self.update_idletasks()
        ancho = self.winfo_width()
        alto = self.winfo_height()
        x = (self.winfo_screenwidth() - ancho) // 2
        y = (self.winfo_screenheight() - alto) // 2
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _mostrar_dashboard(self, usuario: str) -> None:
        self._usuario_actual = usuario
        self._login_screen.destroy()
        self.geometry("1200x780")
        self.minsize(960, 640)
        self._centrar_ventana()
        self.title("TiendaMass - Sistema de Gestión")
        self._dashboard_screen = DashboardScreen(
            self,
            usuario=usuario,
            controlador=self._controlador_dashboard,
            on_logout=self._cerrar_sesion,
        )
        self._dashboard_screen.pack(fill="both", expand=True)

    def _cerrar_sesion(self) -> None:
        if self._dashboard_screen is not None:
            self._dashboard_screen.destroy()
            self._dashboard_screen = None
        self._usuario_actual = None
        self._controlador_dashboard.reiniciar()
        self.geometry("600x700")
        self.minsize(560, 690)
        self._centrar_ventana()
        self.title("TiendaMass - Inicio de sesión")
        self._mostrar_login()

    def _mostrar_login(self) -> None:
        self._login_screen = LoginScreen(
            self,
            controlador=self._controlador_login,
            on_authenticated=self._mostrar_dashboard,
        )
        self._login_screen.pack(fill="both", expand=True)
