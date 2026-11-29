"""Entidad Cliente (base de Alessandra integrada con campos extendidos para la UI)."""


class Cliente:
    """Representa a un cliente registrado en TiendaMass."""

    def __init__(
        self,
        id: int | str,
        nombre: str,
        ap_paterno: str,
        ap_materno: str = "",
        dni: str = "",
        telefono: str = "",
        correo: str = "",
    ) -> None:
        try:
            self.id: int | str = int(id)
        except (TypeError, ValueError):
            self.id = str(id).strip()
        self.nombre = nombre.strip()
        self.ap_paterno = ap_paterno.strip()
        self.ap_materno = ap_materno.strip()
        self.dni = dni.strip()
        self.telefono = telefono.strip()
        self.correo = correo.strip()

    def get_id(self) -> int | str:
        return self.id

    def get_nombre(self) -> str:
        return self.nombre

    def get_ap_paterno(self) -> str:
        return self.ap_paterno

    def get_ap_materno(self) -> str:
        return self.ap_materno

    @property
    def apellidos(self) -> str:
        return " ".join(p for p in (self.ap_paterno, self.ap_materno) if p)

    @property
    def nombre_completo(self) -> str:
        partes = [p for p in (self.nombre, self.ap_paterno, self.ap_materno) if p]
        return " ".join(partes)

    def get_nombre_completo(self) -> str:
        return self.nombre_completo

    def to_csv(self) -> str:
        base = f"{self.id},{self.nombre},{self.ap_paterno},{self.ap_materno}"
        if self.dni or self.telefono or self.correo:
            return f"{base},{self.dni},{self.telefono},{self.correo}"
        return base

    def __str__(self) -> str:
        return f"{self.id} - {self.nombre} - {self.ap_paterno} - {self.ap_materno}"
