"""Entidad Usuario (base de Alessandra)."""


class Usuario:
    """Representa un usuario con credenciales de acceso."""

    def __init__(self, nombre: str, clave: str) -> None:
        self.nombre = nombre.strip()
        self.clave = clave.strip()

    def get_nombre(self) -> str:
        return self.nombre

    def get_clave(self) -> str:
        return self.clave

    def validar(self, nombre: str, clave: str) -> bool:
        return self.nombre == nombre.strip() and self.clave == clave.strip()

    def to_csv(self) -> str:
        return f"{self.nombre},{self.clave}"
