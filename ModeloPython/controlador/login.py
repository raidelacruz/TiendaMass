"""Autenticación contra el archivo de usuarios de recursos."""

from pathlib import Path

from util.rutas import ruta_recurso


class ControladorLogin:
    """Valida las credenciales almacenadas en ``usuarios.txt``."""

    def __init__(self, archivo_usuarios: Path | None = None) -> None:
        self._archivo_usuarios = archivo_usuarios or ruta_recurso("usuarios.txt")

    def autenticar(self, usuario: str, clave: str) -> bool:
        """Devuelve si las credenciales coinciden con un registro del archivo.

        Los espacios periféricos se eliminan, igual que en el flujo de login
        Java. Se valida el archivo completo para no ocultar registros inválidos.
        """
        usuario = usuario.strip()
        clave = clave.strip()
        if not usuario or not clave:
            return False

        credenciales_validas = False
        with self._archivo_usuarios.open(encoding="utf-8") as archivo:
            for numero_linea, linea in enumerate(archivo, start=1):
                linea = linea.rstrip("\r\n")
                if not linea.strip():
                    continue

                partes = linea.split(",")
                if len(partes) != 2:
                    raise ValueError(
                        f"Formato inválido en usuarios.txt, línea {numero_linea}."
                    )

                usuario_archivo, clave_archivo = (parte.strip() for parte in partes)
                if usuario == usuario_archivo and clave == clave_archivo:
                    credenciales_validas = True

        return credenciales_validas
