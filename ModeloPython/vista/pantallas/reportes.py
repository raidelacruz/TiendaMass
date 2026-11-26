"""Panel visual de reportes sobre ventas de demostración."""

from tkinter import Misc, ttk

import customtkinter as ctk

from controlador.reportes_demo import (
    ControladorReportesDemo,
    ProductoMasVendidoDemo,
    ResumenFechaDemo,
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


COLUMNAS_FECHA = (
    ("fecha", "Fecha", 110),
    ("ventas", "Ventas", 70),
    ("unidades", "Unidades", 85),
    ("ingresos", "Ingresos", 110),
)


class ReportesScreen(ctk.CTkFrame):
    """Métricas y resúmenes filtrables que se actualizan desde Ventas."""

    def __init__(
        self,
        master: Misc,
        controlador: ControladorReportesDemo | None = None,
    ) -> None:
        super().__init__(master, fg_color=FONDO, corner_radius=0)
        self._controlador = controlador or ControladorReportesDemo()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        self._crear_encabezado()
        self._crear_filtro()
        self._crear_indicadores()
        self._crear_paneles()
        self._generar_reporte()

    def _crear_encabezado(self) -> None:
        ctk.CTkLabel(
            self,
            text="Reportes y estadísticas",
            anchor="w",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=(0, 4))
        ctk.CTkLabel(
            self,
            text="Consulta indicadores calculados a partir de las ventas de la sesión",
            anchor="w",
            font=ctk.CTkFont(size=14),
            text_color=TEXTO_SECUNDARIO,
        ).grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 16))

    def _crear_filtro(self) -> None:
        filter_card = ctk.CTkFrame(
            self,
            fg_color=BLANCO,
            corner_radius=14,
            border_width=1,
            border_color=BORDE,
        )
        filter_card.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        filter_card.grid_columnconfigure(0, weight=1)

        self._date_entry = ctk.CTkEntry(
            filter_card,
            height=42,
            placeholder_text="Filtrar por fecha (dd/MM/yyyy)",
            corner_radius=9,
            border_color="#CBD5E1",
        )
        self._date_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(16, 8),
            pady=(14, 8),
        )
        self._date_entry.bind("<Return>", self._generar_reporte)

        ctk.CTkButton(
            filter_card,
            text="Aplicar filtro",
            width=120,
            height=42,
            corner_radius=9,
            fg_color=AZUL,
            hover_color="#0052A3",
            text_color=BLANCO,
            command=self._generar_reporte,
        ).grid(row=0, column=1, padx=8, pady=(14, 8))
        ctk.CTkButton(
            filter_card,
            text="Limpiar",
            width=100,
            height=42,
            corner_radius=9,
            fg_color="#EAF2FF",
            hover_color="#D7E7FF",
            text_color=AZUL_OSCURO,
            command=self._limpiar_filtro,
        ).grid(row=0, column=2, padx=(8, 16), pady=(14, 8))

        badge = ctk.CTkFrame(filter_card, fg_color="#FFF4C2", corner_radius=7)
        badge.grid(row=1, column=0, columnspan=3, sticky="w", padx=16, pady=(0, 14))
        ctk.CTkLabel(
            badge,
            text="DATOS DE DEMOSTRACIÓN · Solo se conservan en memoria durante esta sesión",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#765A00",
        ).pack(padx=10, pady=6)

    def _crear_indicadores(self) -> None:
        metrics = ctk.CTkFrame(self, fg_color="transparent")
        metrics.grid(row=3, column=0, sticky="ew", pady=(0, 14))
        metrics.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="report_metrics")

        self._total_label = self._crear_tarjeta_indicador(
            metrics,
            0,
            "VENTAS REGISTRADAS",
        )
        self._income_label = self._crear_tarjeta_indicador(
            metrics,
            1,
            "INGRESOS ACUMULADOS",
        )
        self._quantity_label = self._crear_tarjeta_indicador(
            metrics,
            2,
            "PRODUCTOS VENDIDOS",
        )
        self._average_label = self._crear_tarjeta_indicador(
            metrics,
            3,
            "PROMEDIO POR VENTA",
        )

    @staticmethod
    def _crear_tarjeta_indicador(
        master: ctk.CTkFrame,
        column: int,
        title: str,
    ) -> ctk.CTkLabel:
        card = ctk.CTkFrame(
            master,
            fg_color=BLANCO,
            corner_radius=14,
            border_width=1,
            border_color=BORDE,
        )
        card.grid(row=0, column=column, sticky="nsew", padx=5)
        ctk.CTkFrame(
            card,
            fg_color=AMARILLO,
            width=5,
            corner_radius=3,
        ).pack(side="left", fill="y", padx=(14, 10), pady=14)
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=14)
        ctk.CTkLabel(
            content,
            text=title,
            anchor="w",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=TEXTO_SECUNDARIO,
        ).pack(fill="x")
        value = ctk.CTkLabel(
            content,
            text="—",
            anchor="w",
            font=ctk.CTkFont(size=21, weight="bold"),
            text_color=AZUL_OSCURO,
        )
        value.pack(fill="x", pady=(6, 0))
        return value

    def _crear_paneles(self) -> None:
        panels = ctk.CTkFrame(self, fg_color="transparent")
        panels.grid(row=4, column=0, sticky="nsew")
        panels.grid_columnconfigure((0, 1), weight=1, uniform="report_panels")
        panels.grid_rowconfigure(0, weight=1)

        self._crear_panel_productos(panels)
        self._crear_panel_fechas(panels)

        self._status = ctk.CTkLabel(
            self,
            text="",
            anchor="w",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        )
        self._status.grid(row=5, column=0, sticky="ew", padx=4, pady=(8, 0))

    def _crear_panel_productos(self, master: ctk.CTkFrame) -> None:
        card = ctk.CTkFrame(
            master,
            fg_color=BLANCO,
            corner_radius=14,
            border_width=1,
            border_color=BORDE,
        )
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            card,
            text="Productos más vendidos",
            anchor="w",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 6))
        self._products_chart = ctk.CTkScrollableFrame(
            card,
            fg_color="transparent",
            corner_radius=8,
        )
        self._products_chart.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=10,
            pady=(0, 12),
        )
        self._products_chart.grid_columnconfigure(0, weight=1)

    def _crear_panel_fechas(self, master: ctk.CTkFrame) -> None:
        card = ctk.CTkFrame(
            master,
            fg_color=BLANCO,
            corner_radius=14,
            border_width=1,
            border_color=BORDE,
        )
        card.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            card,
            text="Resumen por fecha",
            anchor="w",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=AZUL_OSCURO,
        ).grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 6))
        table_frame = ctk.CTkFrame(card, fg_color=BLANCO, corner_radius=8)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        style.configure(
            "TiendaMass.Reportes.Treeview",
            background=BLANCO,
            fieldbackground=BLANCO,
            foreground=TEXTO,
            rowheight=34,
            font=("Segoe UI", 9),
            borderwidth=0,
        )
        style.configure(
            "TiendaMass.Reportes.Treeview.Heading",
            background="#EAF2FF",
            foreground=AZUL_OSCURO,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map(
            "TiendaMass.Reportes.Treeview",
            background=[("selected", AZUL)],
            foreground=[("selected", BLANCO)],
        )

        self._dates_tree = ttk.Treeview(
            table_frame,
            columns=tuple(column[0] for column in COLUMNAS_FECHA),
            show="headings",
            selectmode="browse",
            style="TiendaMass.Reportes.Treeview",
        )
        for key, title, width in COLUMNAS_FECHA:
            self._dates_tree.heading(key, text=title, anchor="w")
            self._dates_tree.column(
                key,
                width=width,
                minwidth=55,
                stretch=key in {"fecha", "ingresos"},
                anchor="w",
            )
        self._dates_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self._dates_tree.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._dates_tree.configure(yscrollcommand=scrollbar.set)
        self._empty_dates = ctk.CTkLabel(
            card,
            text="No hay ventas para mostrar.",
            font=ctk.CTkFont(size=12),
            text_color=TEXTO_SECUNDARIO,
        )
        self._empty_dates.grid(row=2, column=0, pady=(0, 12))

    def _generar_reporte(self, _event: object | None = None) -> None:
        fecha = self._date_entry.get().strip()
        ventas = self._controlador.total_ventas(fecha)
        ingresos = self._controlador.ingresos_totales(fecha)
        productos = self._controlador.cantidad_productos_vendidos(fecha)
        promedio = self._controlador.promedio_por_venta(fecha)

        self._total_label.configure(text=str(ventas))
        self._income_label.configure(text=f"S/ {ingresos:.2f}")
        self._quantity_label.configure(text=str(productos))
        self._average_label.configure(text=f"S/ {promedio:.2f}")
        self._mostrar_productos(self._controlador.productos_mas_vendidos(fecha))
        self._mostrar_fechas(self._controlador.resumen_por_fecha(fecha))

        if ventas:
            alcance = f"Filtro aplicado: {fecha}" if fecha else "Todas las fechas"
            self._status.configure(
                text=f"{alcance} · {ventas} venta(s) de demostración.",
                text_color=TEXTO_SECUNDARIO,
            )
        else:
            self._status.configure(
                text="No hay ventas registradas para la fecha seleccionada.",
                text_color=TEXTO_SECUNDARIO,
            )

    def _mostrar_productos(
        self,
        productos: tuple[ProductoMasVendidoDemo, ...],
    ) -> None:
        for child in self._products_chart.winfo_children():
            child.destroy()
        if not productos:
            ctk.CTkLabel(
                self._products_chart,
                text="No hay productos vendidos para mostrar.",
                font=ctk.CTkFont(size=12),
                text_color=TEXTO_SECUNDARIO,
            ).grid(row=0, column=0, sticky="w", padx=8, pady=12)
            return

        max_cantidad = max(cantidad for _, cantidad in productos)
        for index, (nombre, cantidad) in enumerate(productos):
            row = ctk.CTkFrame(
                self._products_chart,
                fg_color="transparent",
            )
            row.grid(row=index, column=0, sticky="ew", padx=4, pady=6)
            row.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(
                row,
                text=nombre,
                width=135,
                anchor="w",
                wraplength=130,
                font=ctk.CTkFont(size=11),
                text_color=TEXTO,
            ).grid(row=0, column=0, sticky="w", padx=(4, 8))
            bar = ctk.CTkProgressBar(
                row,
                height=12,
                corner_radius=6,
                fg_color="#EAF2FF",
                progress_color=AZUL,
            )
            bar.grid(row=0, column=1, sticky="ew", padx=4)
            bar.set(cantidad / max_cantidad)
            ctk.CTkLabel(
                row,
                text=str(cantidad),
                width=32,
                anchor="e",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=AZUL_OSCURO,
            ).grid(row=0, column=2, sticky="e", padx=(6, 4))

    def _mostrar_fechas(
        self,
        resumen: tuple[ResumenFechaDemo, ...],
    ) -> None:
        for item in self._dates_tree.get_children():
            self._dates_tree.delete(item)
        for fecha, cantidad_ventas, unidades, ingresos in resumen:
            self._dates_tree.insert(
                "",
                "end",
                values=(
                    fecha,
                    cantidad_ventas,
                    unidades,
                    f"S/ {ingresos:.2f}",
                ),
            )
        if resumen:
            self._empty_dates.grid_remove()
        else:
            self._empty_dates.grid()

    def _limpiar_filtro(self) -> None:
        self._date_entry.delete(0, "end")
        self._generar_reporte()
