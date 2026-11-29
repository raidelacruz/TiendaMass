import tkinter as tk
from tkinter import messagebox
from src.tiendamass.controlador.controlador_login import ControladorLogin
from src.tiendamass.modelo.arbol_categorias import ArbolCategorias
from src.tiendamass.modelo.cola_pedidos import ColaPedidos
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.modelo.pila_ventas import PilaVentas
from src.tiendamass.modelo.registro_ventas import RegistroVentas
from src.tiendamass.vista.estilos import (
    AMARILLO_HOVER,
    AMARILLO_MASS,
    AZUL_MASS,
    BLANCO,
    cargar_logo,
    centrar_ventana,
)
from src.tiendamass.vista.ventana_principal import VentanaPrincipal


class VentanaLogin(tk.Tk):
    """
    Punto de entrada gráfico del sistema TiendaMass.
    Replica el diseño corporativo con tarjeta blanca de bordes redondeados,
    validación MVC mediante ControladorLogin y carga sincronizada de estructuras.
    """

    def __init__(self) -> None:
        super().__init__()
        self.controlador = ControladorLogin("src/recursos/usuarios.txt")

        self.title("TiendaMass - Login")
        centrar_ventana(self, 440, 500)
        self.resizable(False, False)
        self.configure(bg=AZUL_MASS)

        # Lienzo para dibujar el panel redondeado (equivalente a RoundedPanel en Swing)
        self.lienzo = tk.Canvas(
            self, width=440, height=500, bg=AZUL_MASS, highlightthickness=0
        )
        self.lienzo.pack(fill=tk.BOTH, expand=True)
        self._dibujar_rectangulo_redondeado(
            40, 35, 400, 455, radio=24, fill=BLANCO, outline=AMARILLO_MASS, width=3
        )

        # Contenedor interno sobre la tarjeta blanca
        panel = tk.Frame(self.lienzo, bg=BLANCO)
        self.lienzo.create_window(220, 245, window=panel, width=310, height=375)

        logo = cargar_logo(escala_reduccion=2)
        if logo is not None:
            lbl_logo = tk.Label(panel, image=logo, bg=BLANCO)
            lbl_logo.image = logo  # type: ignore[attr-defined]
            lbl_logo.pack(pady=(8, 18))
        else:
            tk.Label(
                panel,
                text="TIENDA MASS",
                font=("Segoe UI", 22, "bold"),
                fg=AZUL_MASS,
                bg=BLANCO,
            ).pack(pady=(12, 18))

        tk.Label(
            panel,
            text="Usuario",
            font=("Segoe UI", 11, "bold"),
            bg=BLANCO,
            anchor="w",
        ).pack(fill=tk.X, padx=14)
        self.txt_usuario = tk.Entry(
            panel, font=("Segoe UI", 11), relief=tk.SOLID, bd=1
        )
        self.txt_usuario.pack(fill=tk.X, padx=14, pady=(4, 16), ipady=5)

        tk.Label(
            panel,
            text="Contraseña",
            font=("Segoe UI", 11, "bold"),
            bg=BLANCO,
            anchor="w",
        ).pack(fill=tk.X, padx=14)
        self.txt_clave = tk.Entry(
            panel, font=("Segoe UI", 11), show="•", relief=tk.SOLID, bd=1
        )
        self.txt_clave.pack(fill=tk.X, padx=14, pady=(4, 24), ipady=5)

        self.btn_ingresar = tk.Button(
            panel,
            text="INGRESAR",
            font=("Segoe UI", 12, "bold"),
            bg=AMARILLO_MASS,
            fg=AZUL_MASS,
            activebackground=AMARILLO_HOVER,
            activeforeground=AZUL_MASS,
            relief=tk.FLAT,
            width=16,
            height=2,
            cursor="hand2",
            command=self.validar_login,
        )
        self.btn_ingresar.pack()
        self.btn_ingresar.bind(
            "<Enter>", lambda _e: self.btn_ingresar.configure(bg=AMARILLO_HOVER)
        )
        self.btn_ingresar.bind(
            "<Leave>", lambda _e: self.btn_ingresar.configure(bg=AMARILLO_MASS)
        )

        self.bind("<Return>", lambda _e: self.validar_login())
        self.txt_usuario.focus_set()

    def _dibujar_rectangulo_redondeado(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        radio: int = 20,
        **kwargs: object,
    ) -> int:
        puntos = [
            x1 + radio, y1,
            x2 - radio, y1,
            x2, y1,
            x2, y1 + radio,
            x2, y2 - radio,
            x2, y2,
            x2 - radio, y2,
            x1 + radio, y2,
            x1, y2,
            x1, y2 - radio,
            x1, y1 + radio,
            x1, y1,
        ]
        return self.lienzo.create_polygon(puntos, smooth=True, **kwargs)

    def validar_login(self) -> None:
        usuario = self.txt_usuario.get().strip()
        clave = self.txt_clave.get().strip()

        if self.controlador.autenticar(usuario, clave):
            lista_clientes = ListaClientes(cargar_inicial=True)
            lista_productos = ListaProductos(cargar_inicial=True)

            arbol_categorias = ArbolCategorias()
            arbol_categorias.cargar_desde_archivo("src/recursos/productos.txt")

            cola_pedidos = ColaPedidos()
            cola_pedidos.cargar_desde_archivo("src/recursos/pedidos.txt")

            registro_ventas = RegistroVentas()
            registro_ventas.cargar_ventas_desde_archivo("src/recursos/ventas.txt")

            historial_ventas = PilaVentas()
            for venta_previa in registro_ventas.obtener_ventas():
                historial_ventas.apilar(venta_previa)

            self.withdraw()
            VentanaPrincipal(
                master=self,
                usuario_activo=usuario,
                lista_clientes=lista_clientes,
                lista_productos=lista_productos,
                arbol_categorias=arbol_categorias,
                cola_pedidos=cola_pedidos,
                historial_ventas=historial_ventas,
                registro_ventas=registro_ventas,
                al_cerrar_sesion=self._restaurar_login,
            )
        else:
            messagebox.showerror(
                "Error", "Usuario o contraseña incorrectos", parent=self
            )

    def _restaurar_login(self) -> None:
        self.txt_usuario.delete(0, tk.END)
        self.txt_clave.delete(0, tk.END)
        self.deiconify()
        self.txt_usuario.focus_set()
