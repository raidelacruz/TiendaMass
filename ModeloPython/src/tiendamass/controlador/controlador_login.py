from src.tiendamass.modelo.lista_usuarios import ListaUsuarios


class ControladorLogin:
    """Controlador MVC encargado de la autenticación de credenciales."""

    def __init__(self, ruta_usuarios: str = "src/recursos/usuarios.txt") -> None:
        self.ruta_usuarios = ruta_usuarios
        self.lista_usuarios = ListaUsuarios()
        self.lista_usuarios.cargar_desde_archivo(ruta_usuarios)

    def autenticar(self, usuario: str, clave: str) -> bool:
        self.lista_usuarios.cargar_desde_archivo(self.ruta_usuarios)
        return self.lista_usuarios.validar(usuario, clave)
