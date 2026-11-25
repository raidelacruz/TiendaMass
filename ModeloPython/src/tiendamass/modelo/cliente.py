class Cliente:
    """Representa a un cliente registrado en TiendaMass."""

    def __init__(self, id: int, nombre: str, ap_paterno: str, ap_materno: str) -> None:
        self.id = int(id)
        self.nombre = nombre.strip()
        self.ap_paterno = ap_paterno.strip()
        self.ap_materno = ap_materno.strip()

    @property
    def nombre_completo(self) -> str:
        partes = [p for p in (self.nombre, self.ap_paterno, self.ap_materno) if p]
        return " ".join(partes)

    def get_nombre_completo(self) -> str:
        return self.nombre_completo

    def to_csv(self) -> str:
        return f"{self.id},{self.nombre},{self.ap_paterno},{self.ap_materno}"

    def __str__(self) -> str:
        return f"{self.id} - {self.nombre} - {self.ap_paterno} - {self.ap_materno}"
