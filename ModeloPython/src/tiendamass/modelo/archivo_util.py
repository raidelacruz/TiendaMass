from src.tiendamass.util.utilidades import resolver_ruta_recurso


class ArchivoUtil:
    """
    Utilidad de persistencia en archivos de texto plano con codificación UTF-8.
    En la migración a Python se reemplaza el arreglo fijo String[1000] de Java
    por listas dinámicas (list[str]), eliminando el límite estático de líneas.
    """

    @staticmethod
    def leer_archivo(ruta: str) -> list[str]:
        ruta_resuelta = resolver_ruta_recurso(ruta)
        if not ruta_resuelta.exists():
            return []
        try:
            with ruta_resuelta.open("r", encoding="utf-8") as archivo:
                return [linea.rstrip("\r\n") for linea in archivo]
        except OSError as exc:
            print(f"Error al leer archivo {ruta_resuelta}: {exc}")
            return []

    @staticmethod
    def escribir_archivo(ruta: str, lineas: list[str]) -> None:
        ruta_resuelta = resolver_ruta_recurso(ruta)
        ruta_resuelta.parent.mkdir(parents=True, exist_ok=True)
        try:
            with ruta_resuelta.open("w", encoding="utf-8") as archivo:
                for linea in lineas:
                    archivo.write(f"{linea}\n")
        except OSError as exc:
            print(f"Error al escribir archivo {ruta_resuelta}: {exc}")
