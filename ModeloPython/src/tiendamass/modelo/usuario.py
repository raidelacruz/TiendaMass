class Usuario:
    """Representa un usuario del sistema TiendaMass con credenciales de acceso."""

    def __init__(self, nombre: str, clave: str) -> None:
        self.nombre = nombre.strip()
        self.clave = clave.strip()

    def validar(self, nombre: str, clave: str) -> bool:
        return self.nombre == nombre.strip() and self.clave == clave.strip()

    def to_csv(self) -> str:
        return f"{self.nombre},{self.clave}"
