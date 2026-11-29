from collections import deque
from src.tiendamass.modelo.archivo_util import ArchivoUtil
from src.tiendamass.modelo.cliente import Cliente
from src.tiendamass.modelo.factura import Factura
from src.tiendamass.modelo.producto import Producto


class ColaPedidos:
    """
    Cola FIFO de pedidos pendientes por falta de stock.
    Implementada con collections.deque[Factura] (operaciones encolar/desencolar en O(1)),
    reemplazando la clase NodoPedido manual de Java y conservando el formato bloques PEDIDO..FIN.
    """

    def __init__(self) -> None:
        self.pedidos: deque[Factura] = deque()

    def esta_vacia(self) -> bool:
        return len(self.pedidos) == 0

    def contar_pedidos(self) -> int:
        return len(self.pedidos)

    def encolar(self, factura: Factura) -> None:
        self.pedidos.append(factura)

    def desencolar(self) -> Factura | None:
        if self.esta_vacia():
            return None
        return self.pedidos.popleft()

    def obtener_pedidos(self) -> list[Factura]:
        return list(self.pedidos)

    def mostrar_pedidos(self) -> None:
        for factura in self.pedidos:
            factura.mostrar_factura()
            print("---------------------------")

    def guardar_en_archivo(self, ruta: str = "src/recursos/pedidos.txt") -> None:
        lineas: list[str] = []
        for factura in self.pedidos:
            lineas.append("PEDIDO")
            if factura.cliente is not None:
                lineas.append(factura.cliente.to_csv())
            else:
                lineas.append("0,SinNombre,,")
            lineas.append(factura.fecha)
            for det in factura.detalles:
                p = det.producto
                lineas.append(f"{p.id},{p.nombre},{p.precio},{det.cantidad}")
            lineas.append("FIN")
        ArchivoUtil.escribir_archivo(ruta, lineas)

    def cargar_desde_archivo(self, ruta: str = "src/recursos/pedidos.txt") -> None:
        self.pedidos.clear()
        factura_actual: Factura | None = None
        contador_id = 1

        for linea in ArchivoUtil.leer_archivo(ruta):
            linea = linea.strip()
            if not linea:
                continue
            if linea == "PEDIDO":
                factura_actual = Factura(id_factura=contador_id)
                contador_id += 1
            elif factura_actual is not None and factura_actual.cliente is None:
                partes = linea.split(",")
                if len(partes) >= 4:
                    try:
                        cliente = Cliente(
                            int(partes[0].strip()),
                            partes[1].strip(),
                            partes[2].strip(),
                            partes[3].strip(),
                        )
                        factura_actual.cliente = cliente
                    except ValueError:
                        print(f"Error al cargar cliente del pedido: {linea}")
            elif factura_actual is not None and not factura_actual.fecha:
                factura_actual.fecha = linea
            elif linea == "FIN":
                if factura_actual is not None:
                    self.encolar(factura_actual)
                    factura_actual = None
            elif factura_actual is not None:
                partes = linea.split(",")
                if len(partes) >= 4:
                    try:
                        prod = Producto(
                            int(partes[0].strip()),
                            partes[1].strip(),
                            float(partes[2].strip()),
                            "",
                        )
                        factura_actual.agregar_producto(prod, int(partes[3].strip()))
                    except ValueError:
                        print(f"Error al cargar producto del pedido: {linea}")
