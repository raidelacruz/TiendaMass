"""Controlador real de Pedidos conectado a ColaPedidos (FIFO) y recursos/pedidos.txt."""

from datetime import datetime
from decimal import Decimal
from pathlib import Path

from controlador.clientes import ControladorClientes
from controlador.productos import ControladorProductos
from modelo.entidades.venta import Factura
from modelo.estructuras.estructuras_sistema import ColaPedidos
from util.rutas import normalizar_texto


DetallePedido = tuple[str, str, Decimal, int]
FilaPedido = tuple[str, str, str, tuple[DetallePedido, ...]]

ESTADO_PENDIENTE = "Pendiente"
MAX_ENTERO_JAVA = 2_147_483_647


class ControladorPedidos:
    """Gestiona la cola FIFO real de pedidos pendientes y su persistencia en pedidos.txt."""

    def __init__(
        self,
        controlador_clientes: ControladorClientes | None = None,
        controlador_productos: ControladorProductos | None = None,
        ruta_pedidos: str | Path = "recursos/pedidos.txt",
    ) -> None:
        self._clientes = controlador_clientes or ControladorClientes()
        self._productos = controlador_productos or ControladorProductos()
        self._cola = ColaPedidos(ruta=ruta_pedidos, cargar=True)

    @staticmethod
    def _a_fila(factura: Factura) -> FilaPedido:
        cliente_txt = (
            factura.cliente.nombre_completo if factura.cliente is not None else "Sin cliente"
        )
        detalles = tuple(
            (
                str(d.producto.id),
                d.producto.nombre,
                Decimal(f"{d.producto.precio:.2f}"),
                d.cantidad,
            )
            for d in factura.detalles
        )
        return (f"PED-{factura.id_factura:03d}", cliente_txt, factura.fecha, detalles)

    @property
    def filas(self) -> tuple[FilaPedido, ...]:
        return tuple(self._a_fila(f) for f in self._cola.obtener_pedidos())

    def buscar(self, consulta: str = "", estado: str = "") -> tuple[FilaPedido, ...]:
        if estado not in {"", ESTADO_PENDIENTE}:
            raise ValueError(f"Estado de pedido no disponible: {estado}")
        obj = normalizar_texto(consulta)
        return tuple(
            fila
            for fila in self.filas
            if not obj
            or obj in normalizar_texto(fila[0])
            or obj in normalizar_texto(fila[1])
        )

    @staticmethod
    def cantidad_productos(fila: FilaPedido) -> int:
        return sum(detalle[3] for detalle in fila[3])

    @staticmethod
    def calcular_total(fila: FilaPedido) -> Decimal:
        return sum(
            (detalle[2] * detalle[3] for detalle in fila[3]),
            start=Decimal("0.00"),
        )

    @staticmethod
    def validar_formulario(valores: tuple[str, ...]) -> str | None:
        if len(valores) != 3:
            raise ValueError("El formulario debe contener tres campos.")
        if any(not valor.strip() for valor in valores):
            return "Completa todos los campos antes de continuar."
        nombres = ("ID del cliente", "ID del producto", "Cantidad")
        for nombre, valor in zip(nombres, valores):
            texto = valor.strip()
            try:
                numero = int(texto)
            except ValueError:
                return f"{nombre} debe ser un entero mayor que cero."
            if not 0 < numero <= MAX_ENTERO_JAVA:
                return f"{nombre} debe ser un entero mayor que cero."
        return None

    def agregar_pedido(self, valores: tuple[str, ...]) -> str | None:
        error = self.validar_formulario(valores)
        if error:
            return error
        id_cli, id_prod, cantidad = (int(v.strip()) for v in valores)
        cliente = self._clientes.lista.buscar_cliente_por_id(id_cli)
        if cliente is None:
            return f"No existe ningún cliente con ID {id_cli}."
        producto = self._productos.arbol.buscar_producto_por_id_global(id_prod)
        if producto is None:
            return f"No existe ningún producto con ID {id_prod}."
        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        factura = Factura(
            id_factura=self._cola.generar_nuevo_id(),
            cliente=cliente,
            fecha=fecha,
        )
        factura.agregar_detalle(producto, cantidad)
        self._cola.encolar(factura)
        self._cola.guardar_en_archivo()
        return None

    def atender_siguiente(self) -> FilaPedido | None:
        factura = self._cola.desencolar()
        if factura is None:
            return None
        self._cola.guardar_en_archivo()
        return self._a_fila(factura)
