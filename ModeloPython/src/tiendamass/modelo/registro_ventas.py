from src.tiendamass.modelo.archivo_util import ArchivoUtil
from src.tiendamass.modelo.producto import Producto
from src.tiendamass.modelo.venta import Venta


class RegistroVentas:
    """
    Registro histórico cronológico de ventas sobre arreglo dinámico (list[Venta]).
    Reemplaza NodoVentaRegistro y mantiene compatibilidad total con el formato
    estructurado por bloques VENTA ... FIN de ventas.txt.
    """

    def __init__(self) -> None:
        self.ventas: list[Venta] = []

    def registrar_venta(self, venta: Venta) -> None:
        self.ventas.append(venta)

    def esta_vacio(self) -> bool:
        return len(self.ventas) == 0

    def contar_ventas(self) -> int:
        return len(self.ventas)

    def obtener_ventas(self) -> list[Venta]:
        return list(self.ventas)

    def generar_nuevo_id(self) -> int:
        return len(self.ventas) + 1

    def mostrar_ventas(self) -> str:
        if self.esta_vacio():
            return "No hay ventas registradas."
        return "".join(f"{v}\n---------------------------\n" for v in self.ventas)

    def guardar_ventas_estructuradas(self, ruta: str = "src/recursos/ventas.txt") -> None:
        lineas: list[str] = []
        for venta in self.ventas:
            lineas.append("VENTA")
            lineas.append(venta.cliente)
            lineas.append(venta.fecha)
            for item in venta.productos_vendidos:
                p = item.producto
                lineas.append(f"{p.id},{p.nombre},{p.precio},{item.cantidad}")
            lineas.append("FIN")
        ArchivoUtil.escribir_archivo(ruta, lineas)

    def guardar_en_archivo(self, ruta: str = "src/recursos/ventas.txt") -> None:
        """Guarda en formato estructurado para no perder la capacidad de reconstruir objetos al reabrir."""
        self.guardar_ventas_estructuradas(ruta)

    def cargar_desde_archivo_como_texto(self, ruta: str = "src/recursos/ventas.txt") -> str:
        if not self.esta_vacio():
            return self.mostrar_ventas()
        lineas = ArchivoUtil.leer_archivo(ruta)
        if not lineas:
            return "No hay ventas registradas."
        return "\n".join(lineas)

    def cargar_ventas_desde_archivo(self, ruta: str = "src/recursos/ventas.txt") -> None:
        self.ventas.clear()
        venta_actual: Venta | None = None

        for linea in ArchivoUtil.leer_archivo(ruta):
            linea = linea.strip()
            if not linea:
                continue
            if linea == "VENTA":
                venta_actual = Venta("", "")
            elif venta_actual is not None and not venta_actual.cliente:
                venta_actual.cliente = linea
            elif venta_actual is not None and not venta_actual.fecha:
                venta_actual.fecha = linea
            elif linea == "FIN":
                if venta_actual is not None:
                    self.registrar_venta(venta_actual)
                    venta_actual = None
            elif venta_actual is not None:
                partes = linea.split(",")
                if len(partes) >= 4:
                    try:
                        prod = Producto(
                            int(partes[0].strip()),
                            partes[1].strip(),
                            float(partes[2].strip()),
                            "",
                        )
                        venta_actual.agregar_producto(prod, int(partes[3].strip()))
                    except ValueError:
                        print(f"Error al cargar producto de venta: {linea}")
