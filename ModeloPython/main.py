"""Punto de entrada de la aplicación TiendaMass."""

from vista.aplicacion import TiendaMassApp


def main() -> None:
    """Inicia la ventana raíz de la aplicación."""
    app = TiendaMassApp()
    app.mainloop()


if __name__ == "__main__":
    main()
