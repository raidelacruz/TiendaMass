import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from src.tiendamass.modelo.pila_ventas import PilaVentas
from src.tiendamass.modelo.venta import Venta
from src.tiendamass.vista.estilos import (
    AMARILLO_MASS,
    AZUL_MASS,
    BLANCO,
    centrar_ventana,
    estilizar_boton_mass,
)


class VentanaHistorial(tk.Toplevel):
    """Ventana para consultar y filtrar el historial de ventas por cliente o fecha."""

    def __init__(self, master: tk.Misc, historial_ventas: PilaVentas) -> None:
        super().__init__(master)
        self.historial = historial_ventas

        self.title("Historial de Ventas - TiendaMass")
        centrar_ventana(self, 800, 600)
        self.configure(bg=BLANCO)

        encabezado = tk.Frame(self, bg=AZUL_MASS, height=60)
        encabezado.pack(fill=tk.X)
        encabezado.pack_propagate(False)
        tk.Label(
            encabezado,
            text="Historial de Ventas",
            font=("Segoe UI", 20, "bold"),
            fg=BLANCO,
            bg=AZUL_MASS,
        ).pack(expand=True)

        panel_filtros = tk.LabelFrame(
            self,
            text="Filtros de Búsqueda",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=8,
        )
        panel_filtros.pack(fill=tk.X, padx=20, pady=10)

        tk.Label(panel_filtros, text="Cliente:", bg=BLANCO, font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", padx=6, pady=4
        )
        self.txt_cliente = tk.Entry(panel_filtros, font=("Segoe UI", 10), width=32)
        self.txt_cliente.grid(row=0, column=1, sticky="ew", padx=6, pady=4)

        btn_cli = tk.Button(
            panel_filtros,
            text="Filtrar por Cliente",
            font=("Segoe UI", 9, "bold"),
            width=18,
            command=self.filtrar_por_cliente,
        )
        estilizar_boton_mass(btn_cli, bg_normal=AMARILLO_MASS)
        btn_cli.grid(row=0, column=2, padx=6, pady=4)

        tk.Label(
            panel_filtros, text="Fecha (dd/MM/yyyy):", bg=BLANCO, font=("Segoe UI", 10)
        ).grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.txt_fecha = tk.Entry(panel_filtros, font=("Segoe UI", 10), width=32)
        self.txt_fecha.grid(row=1, column=1, sticky="ew", padx=6, pady=4)

        btn_fec = tk.Button(
            panel_filtros,
            text="Filtrar por Fecha",
            font=("Segoe UI", 9, "bold"),
            width=18,
            command=self.filtrar_por_fecha,
        )
        estilizar_boton_mass(btn_fec, bg_normal=AMARILLO_MASS)
        btn_fec.grid(row=1, column=2, padx=6, pady=4)
        panel_filtros.columnconfigure(1, weight=1)

        marco_ventas = tk.LabelFrame(
            self,
            text="Ventas Registradas",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=6,
        )
        marco_ventas.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 8))

        self.area_historial = ScrolledText(
            marco_ventas, font=("Consolas", 10), padx=10, pady=10, state=tk.DISABLED
        )
        self.area_historial.pack(fill=tk.BOTH, expand=True)

        panel_inf = tk.Frame(self, bg=BLANCO)
        panel_inf.pack(fill=tk.X, side=tk.BOTTOM)

        btn_todo = tk.Button(
            panel_inf,
            text="Ver Todo",
            font=("Segoe UI", 10, "bold"),
            width=16,
            command=self.mostrar_historial,
        )
        estilizar_boton_mass(btn_todo, bg_normal=AMARILLO_MASS)
        btn_todo.pack(pady=8)

        tk.Frame(panel_inf, bg=AMARILLO_MASS, height=5).pack(fill=tk.X, side=tk.BOTTOM)
        self.mostrar_historial()

    def _escribir_area(self, texto: str) -> None:
        self.area_historial.configure(state=tk.NORMAL)
        self.area_historial.delete("1.0", tk.END)
        self.area_historial.insert(tk.END, texto)
        self.area_historial.configure(state=tk.DISABLED)

    def _formatear_ventas(
        self, ventas: list[Venta], etiqueta_total: str
    ) -> str:
        lineas: list[str] = []
        acumulado = 0.0
        for idx, venta in enumerate(ventas, start=1):
            lineas.append(f"Venta #{idx}")
            lineas.append(f"Cliente: {venta.cliente}")
            lineas.append(f"Fecha: {venta.fecha}")
            lineas.append("Productos:")
            for item in venta.productos_vendidos:
                lineas.append(
                    f"   • {item.producto.nombre:<20} x{item.cantidad:<3} = S/ {item.subtotal:.2f}"
                )
            lineas.append(f"Total: S/ {venta.total:.2f}")
            lineas.append("────────────────────────────────────────────")
            acumulado += venta.total
        lineas.append(f"\n{etiqueta_total}: S/ {acumulado:.2f}")
        return "\n".join(lineas)

    def mostrar_historial(self) -> None:
        ventas = self.historial.obtener_ventas_lifo()
        if not ventas:
            self._escribir_area("No hay ventas registradas.")
            return
        self._escribir_area(
            self._formatear_ventas(ventas, "Total acumulado de ventas")
        )

    def filtrar_por_cliente(self) -> None:
        criterio = self.txt_cliente.get().strip().lower()
        if not criterio:
            self._escribir_area("Ingresa un nombre de cliente para filtrar.")
            return
        coincidencias = [
            v
            for v in self.historial.obtener_ventas_lifo()
            if criterio in v.cliente.lower()
        ]
        if not coincidencias:
            self._escribir_area("No se encontraron ventas para el cliente ingresado.")
        else:
            self._escribir_area(
                self._formatear_ventas(coincidencias, "Total de ventas del cliente")
            )

    def filtrar_por_fecha(self) -> None:
        fecha = self.txt_fecha.get().strip()
        if not fecha:
            self._escribir_area("Ingresa una fecha en formato dd/MM/yyyy.")
            return
        coincidencias = [
            v
            for v in self.historial.obtener_ventas_lifo()
            if v.fecha.startswith(fecha)
        ]
        if not coincidencias:
            self._escribir_area("No se encontraron ventas para la fecha ingresada.")
        else:
            self._escribir_area(
                self._formatear_ventas(coincidencias, "Total de ventas en esa fecha")
            )
