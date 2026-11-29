"""Punto de entrada de la aplicación TiendaMass."""

from controlador.login import ControladorLogin
from vista.aplicacion import TiendaMassApp


def main() -> None:
    """Inicia la ventana de acceso."""
    app = TiendaMassApp(ControladorLogin())
    app.mainloop()


if __name__ == "__main__":
    main()
