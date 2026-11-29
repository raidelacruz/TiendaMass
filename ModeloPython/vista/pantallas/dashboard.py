"""Dashboard principal con navegación a secciones existentes o en desarrollo."""

from collections.abc import Callable

from vista.componentes.iconos import cargar_icono
import customtkinter as ctk
from PIL import Image

from controlador.clientes import ControladorClientes
from controlador.dashboard import ControladorDashboard, SeccionDashboard
from controlador.historial import ControladorHistorial
from controlador.pedidos import ControladorPedidos
from controlador.productos import ControladorProductos
from controlador.reportes import ControladorReportes
from controlador.ventas import ControladorVentas
from util.rutas import ruta_recurso
from vista.pantallas.clientes import ClientesScreen
from vista.pantallas.historial import HistorialScreen
from vista.pantallas.pedidos import PedidosScreen
from vista.pantallas.productos import ProductosScreen
from vista.pantallas.reportes import ReportesScreen
from vista.pantallas.ventas import VentasScreen
from vista.tema import (
    AMARILLO,
    AZUL,
    AZUL_OSCURO,
    BLANCO,
    BORDE,
    FONDO,
    TEXTO_SECUNDARIO,
)


class DashboardScreen(ctk.CTkFrame):
    """Interfaz principal; no contiene operaciones CRUD ni datos inventados."""

    def __init__(
        self,
        master: ctk.CTk,
        usuario: str,
        controlador: ControladorDashboard,
        on_logout: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=FONDO)
        self._usuario = usuario
        self._controlador = controlador
        self._on_logout = on_logout
        self._controlador_clientes = ControladorClientes()
        self._controlador_productos = ControladorProductos()
        self._controlador_pedidos = ControladorPedidos(
            self._controlador_clientes,
            self._controlador_productos,
        )
        self._controlador_ventas = ControladorVentas(
            self._controlador_clientes,
            self._controlador_productos,
        )
        self._controlador_historial = ControladorHistorial(
            self._controlador_ventas
        )
        self._controlador_reportes = ControladorReportes(
            self._controlador_ventas
        )
        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._nav_icons: dict[str, tuple[ctk.CTkImage, ctk.CTkImage]] = {}
        self._logo = ctk.CTkImage(
            light_image=Image.open(ruta_recurso("logo_tiendamass.png")),
            size=(176, 70),
        )

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._crear_menu_lateral()
        self._crear_area_principal()
        self._mostrar_seccion(self._controlador.seccion_actual)

    def _crear_menu_lateral(self) -> None:
        sidebar = ctk.CTkFrame(
            self,
            width=244,
            corner_radius=0,
            fg_color=AZUL_OSCURO,
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(2, weight=1)

        logo_panel = ctk.CTkFrame(
            sidebar,
            fg_color=AMARILLO,
            corner_radius=14,
            height=82,
        )
        logo_panel.grid(row=0, column=0, padx=20, pady=(24, 28), sticky="ew")
        logo_panel.grid_propagate(False)
        ctk.CTkLabel(logo_panel, image=self._logo, text="").pack(expand=True)

        ctk.CTkLabel(
            sidebar,
            text="MENÚ PRINCIPAL",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#B9D2F2",
            anchor="w",
        ).grid(row=1, column=0, padx=24, pady=(0, 10), sticky="ew")

        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.grid(row=2, column=0, padx=12, sticky="new")

        for section in self._controlador.secciones:
            ico_inactivo = cargar_icono(section.icono, "#F4F8FF", 20)
            ico_activo = cargar_icono(section.icono, AZUL_OSCURO, 20)
            self._nav_icons[section.clave] = (ico_inactivo, ico_activo)

            button = ctk.CTkButton(
                nav_frame,
                text=f"  {section.titulo}",
                anchor="w",
                height=44,
                corner_radius=10,
                border_spacing=12,
                image=ico_inactivo,
                compound="left",
                fg_color="transparent",
                hover_color="#174B7F",
                text_color="#F4F8FF",
                font=ctk.CTkFont(size=14, weight="bold" if section.clave == "inicio" else "normal"),
                command=lambda key=section.clave: self._seleccionar_seccion(key),
            )
            button.pack(fill="x", pady=3)
            self._nav_buttons[section.clave] = button

        user_panel = ctk.CTkFrame(
            sidebar,
            fg_color="#0A2B4C",
            corner_radius=12,
        )
        user_panel.grid(row=3, column=0, padx=16, pady=(12, 12), sticky="ew")
        ctk.CTkLabel(
            user_panel,
            text="SESIÓN ACTIVA",
            anchor="w",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#B9D2F2",
        ).pack(fill="x", padx=12, pady=(10, 2))
        ctk.CTkLabel(
            user_panel,
            text=self._usuario,
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=BLANCO,
        ).pack(fill="x", padx=12, pady=(0, 10))

        self._logout_button = ctk.CTkButton(
            sidebar,
            text="↪    Cerrar sesión",
            anchor="w",
            height=44,
            corner_radius=10,
            border_spacing=12,
            fg_color="#174B7F",
            hover_color="#245E96",
            text_color=BLANCO,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._on_logout,
        )
        self._logout_button.grid(row=4, column=0, padx=16, pady=(0, 20), sticky="ew")

    def _crear_area_principal(self) -> None:
        self._main_area = ctk.CTkFrame(self, fg_color=FONDO, corner_radius=0)
        self._main_area.grid(row=0, column=1, sticky="nsew")
        self._main_area.grid_columnconfigure(0, weight=1)
        self._main_area.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(
            self._main_area,
            fg_color=BLANCO,
            corner_radius=0,
            height=76,
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)

        self._page_title = ctk.CTkLabel(
            header,
            text="Panel principal",
            anchor="w",
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color=AZUL_OSCURO,
        )
        self._page_title.grid(row=0, column=0, padx=30, sticky="w")
        ctk.CTkLabel(
            header,
            text=f"Hola, {self._usuario}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=TEXTO_SECUNDARIO,
        ).grid(row=0, column=1, padx=(10, 30), sticky="e")
        ctk.CTkFrame(
            self._main_area,
            fg_color=AMARILLO,
            height=4,
            corner_radius=0,
        ).grid(row=0, column=0, sticky="new", pady=(75, 0))

        self._page = ctk.CTkScrollableFrame(
            self._main_area,
            fg_color=FONDO,
            corner_radius=0,
        )
        self._page.grid(row=1, column=0, sticky="nsew", padx=28, pady=24)
        self._page.grid_columnconfigure((0, 1, 2), weight=1, uniform="dashboard_cards")

    def _seleccionar_seccion(self, clave: str) -> None:
        section = self._controlador.seleccionar(clave)
        self._mostrar_seccion(section)

    def _mostrar_seccion(self, section: SeccionDashboard) -> None:
        for key, button in self._nav_buttons.items():
            active = key == section.clave
            button.configure(
                fg_color=AMARILLO if active else "transparent",
                text_color=AZUL_OSCURO if active else "#F4F8FF",
                image=self._nav_icons[key][1 if active else 0],
                font=ctk.CTkFont(size=14, weight="bold" if active else "normal"),
            )

        self._page_title.configure(
            text="Panel principal" if section.clave == "inicio" else section.titulo
        )
        for child in self._page.winfo_children():
            child.destroy()

        if section.clave == "inicio":
            self._mostrar_inicio()
        elif section.clave == "clientes":
            ClientesScreen(
                self._page,
                controlador=self._controlador_clientes,
            ).grid(row=0, column=0, columnspan=3, sticky="nsew")
        elif section.clave == "productos":
            ProductosScreen(
                self._page,
                controlador=self._controlador_productos,
            ).grid(row=0, column=0, columnspan=3, sticky="nsew")
        elif section.clave == "pedidos":
            PedidosScreen(
                self._page,
                controlador=self._controlador_pedidos,
            ).grid(row=0, column=0, columnspan=3, sticky="nsew")
        elif section.clave == "ventas":
            VentasScreen(
                self._page,
                controlador=self._controlador_ventas,
            ).grid(row=0, column=0, columnspan=3, sticky="nsew")
        elif section.clave == "historial":
            HistorialScreen(
                self._page,
                controlador=self._controlador_historial,
            ).grid(row=0, column=0, columnspan=3, sticky="nsew")
        elif section.clave == "reportes":
            ReportesScreen(
                self._page,
                controlador=self._controlador_reportes,
            ).grid(row=0, column=0, columnspan=3, sticky="nsew")
        else:
            self._mostrar_modulo_en_desarrollo(section)

    def _mostrar_inicio(self) -> None:
        welcome = ctk.CTkFrame(
            self._page,
            fg_color=AZUL_OSCURO,
            corner_radius=18,
        )
        welcome.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 24))
        welcome.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            welcome,
            text=f"¡Bienvenido, {self._usuario}!",
            anchor="w",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=BLANCO,
        ).grid(row=0, column=0, padx=24, pady=(22, 6), sticky="w")
        ctk.CTkLabel(
            welcome,
            text="Selecciona una sección para comenzar a trabajar.",
            anchor="w",
            font=ctk.CTkFont(size=14),
            text_color="#D7E7F7",
        ).grid(row=1, column=0, padx=24, pady=(0, 22), sticky="w")
        ctk.CTkFrame(
            welcome,
            width=8,
            fg_color=AMARILLO,
            corner_radius=4,
        ).grid(row=0, column=1, rowspan=2, sticky="ns", padx=(0, 20), pady=18)

        modules = self._controlador.secciones[1:]
        for index, section in enumerate(modules):
            self._crear_tarjeta(section).grid(
                row=1 + index // 3,
                column=index % 3,
                sticky="nsew",
                padx=8,
                pady=8,
            )

        self._page.grid_rowconfigure((1, 2), weight=1)

    def _crear_tarjeta(self, section: SeccionDashboard) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            self._page,
            fg_color=BLANCO,
            corner_radius=16,
            border_width=1,
            border_color=BORDE,
        )
        card.grid_columnconfigure(0, weight=1)

        icon = ctk.CTkLabel(
            card,
            text="",
            image=cargar_icono(section.icono, AZUL_OSCURO, 26),
            width=48,
            height=48,
            corner_radius=14,
            fg_color="#FFF4C2",
        )
        icon.grid(row=0, column=0, padx=18, pady=(18, 12), sticky="w")

        ctk.CTkLabel(
            card,
            text=section.titulo,
            anchor="w",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=1, column=0, padx=18, sticky="ew")
        ctk.CTkLabel(
            card,
            text=section.descripcion,
            anchor="w",
            justify="left",
            wraplength=190,
            font=ctk.CTkFont(size=13),
            text_color=TEXTO_SECUNDARIO,
        ).grid(row=2, column=0, padx=18, pady=(5, 14), sticky="new")
        ctk.CTkButton(
            card,
            text="Abrir sección",
            height=34,
            corner_radius=9,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda key=section.clave: self._seleccionar_seccion(key),
        ).grid(row=3, column=0, padx=18, pady=(0, 18), sticky="ew")
        return card

    def _mostrar_modulo_en_desarrollo(self, section: SeccionDashboard) -> None:
        placeholder = ctk.CTkFrame(
            self._page,
            fg_color=BLANCO,
            corner_radius=18,
            border_width=1,
            border_color=BORDE,
        )
        placeholder.grid(row=0, column=0, columnspan=3, sticky="nsew", pady=12)
        placeholder.grid_columnconfigure(0, weight=1)
        placeholder.grid_rowconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkLabel(
            placeholder,
            text=section.icono,
            width=72,
            height=72,
            corner_radius=22,
            fg_color="#FFF4C2",
            text_color=AZUL_OSCURO,
            font=ctk.CTkFont(size=34, weight="bold"),
        ).grid(row=0, column=0, pady=(52, 16))
        ctk.CTkLabel(
            placeholder,
            text=section.titulo,
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=1, column=0, pady=(0, 8))
        ctk.CTkLabel(
            placeholder,
            text="Módulo en desarrollo",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color=AZUL,
        ).grid(row=2, column=0, pady=(0, 18))
        ctk.CTkButton(
            placeholder,
            text="Volver al inicio",
            width=180,
            height=42,
            corner_radius=10,
            fg_color=AZUL,
            hover_color="#0052A3",
            text_color=BLANCO,
            command=lambda: self._seleccionar_seccion("inicio"),
        ).grid(row=3, column=0, pady=(0, 52))
