import tkinter as tk
from src.tiendamass.util.utilidades import obtener_ruta_logo

AZUL_MASS = "#003366"
AMARILLO_MASS = "#FFCC00"
AMARILLO_HOVER = "#FFB400"
AMARILLO_SUAVE = "#FFE696"
AMARILLO_BOTON = "#FFEB3B"
FONDO_FORMULARIO = "#FFFFF0"
FONDO_RESULTADOS = "#FAFAF0"
FONDO_GRIS = "#F5F5F5"
VERDE_ATENDER = "#81C784"
BLANCO = "#FFFFFF"


def centrar_ventana(ventana: tk.Tk | tk.Toplevel, ancho: int, alto: int) -> None:
    ventana.update_idletasks()
    pantalla_ancho = ventana.winfo_screenwidth()
    pantalla_alto = ventana.winfo_screenheight()
    x = max((pantalla_ancho - ancho) // 2, 0)
    y = max((pantalla_alto - alto) // 2, 0)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


def cargar_logo(escala_reduccion: int = 2) -> tk.PhotoImage | None:
    ruta = obtener_ruta_logo()
    if not ruta.exists():
        return None
    try:
        imagen = tk.PhotoImage(file=str(ruta))
        if escala_reduccion > 1:
            imagen = imagen.subsample(escala_reduccion, escala_reduccion)
        return imagen
    except tk.TclError:
        return None


def crear_encabezado(
    padre: tk.Widget, titulo: str, alto: int = 95
) -> tk.Frame:
    encabezado = tk.Frame(padre, bg=AZUL_MASS, height=alto)
    encabezado.pack(fill=tk.X, side=tk.TOP)
    encabezado.pack_propagate(False)

    logo = cargar_logo(escala_reduccion=2)
    if logo is not None:
        lbl_logo = tk.Label(encabezado, image=logo, bg=AZUL_MASS)
        lbl_logo.image = logo  # type: ignore[attr-defined]
        lbl_logo.pack(side=tk.LEFT, padx=20, pady=8)

    lbl_titulo = tk.Label(
        encabezado,
        text=titulo,
        font=("Segoe UI", 22, "bold"),
        fg=BLANCO,
        bg=AZUL_MASS,
    )
    lbl_titulo.pack(side=tk.LEFT, expand=True)
    return encabezado


def estilizar_boton_mass(
    boton: tk.Button,
    bg_normal: str = AMARILLO_SUAVE,
    bg_hover: str = AMARILLO_MASS,
    fg: str = AZUL_MASS,
) -> None:
    boton.configure(
        bg=bg_normal,
        fg=fg,
        activebackground=bg_hover,
        activeforeground=fg,
        relief=tk.SOLID,
        bd=1,
        cursor="hand2",
    )
    boton.bind("<Enter>", lambda _e: boton.configure(bg=bg_hover))
    boton.bind("<Leave>", lambda _e: boton.configure(bg=bg_normal))
