from src.tiendamass.modelo.archivo_util import ArchivoUtil
from src.tiendamass.modelo.usuario import Usuario


class ListaUsuarios:
    """
    Gestiona los usuarios registrados usando un arreglo dinámico (list[Usuario]),
    eliminando el límite fijo Usuario[100] de la versión Java.
    """

    def __init__(self) -> None:
        self.usuarios: list[Usuario] = []

    def agregar_usuario(self, usuario: Usuario) -> None:
        self.usuarios.append(usuario)

    def validar(self, nombre: str, clave: str) -> bool:
        return any(u.validar(nombre, clave) for u in self.usuarios)

    def cargar_desde_archivo(self, ruta: str = "src/recursos/usuarios.txt") -> None:
        self.usuarios.clear()
        for linea in ArchivoUtil.leer_archivo(ruta):
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split(",")
            if len(partes) == 2:
                self.agregar_usuario(Usuario(partes[0].strip(), partes[1].strip()))
