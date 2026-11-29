"""Persistencia en archivos de texto plano UTF-8 (base de Alessandra + rutas seguras)."""

from pathlib import Path

from util.rutas import ruta_recurso


class ArchivoUtil:
    """Lectura y escritura de archivos TXT en UTF-8 sobre listas dinámicas."""

    @staticmethod
    def _resolver(ruta: str | Path) -> Path:
        p = Path(ruta)
        if p.is_absolute():
            return p
        en_recursos = ruta_recurso(p.name)
        if en_recursos.exists() or p.parent.name == "recursos":
            return en_recursos
        return p

    @staticmethod
    def leer_archivo(ruta: str | Path) -> list[str]:
        ruta_resuelta = ArchivoUtil._resolver(ruta)
        if not ruta_resuelta.exists():
            return []
        try:
            with ruta_resuelta.open("r", encoding="utf-8") as archivo:
                return [linea.rstrip("\r\n") for linea in archivo]
        except OSError as exc:
            print(f"Error al leer archivo {ruta_resuelta}: {exc}")
            return []

    @staticmethod
    def escribir_archivo(ruta: str | Path, lineas: list[str]) -> None:
        ruta_resuelta = ArchivoUtil._resolver(ruta)
        ruta_resuelta.parent.mkdir(parents=True, exist_ok=True)
        try:
            with ruta_resuelta.open("w", encoding="utf-8") as archivo:
                for linea in lineas:
                    archivo.write(f"{linea}\n")
        except OSError as exc:
            print(f"Error al escribir archivo {ruta_resuelta}: {exc}")
