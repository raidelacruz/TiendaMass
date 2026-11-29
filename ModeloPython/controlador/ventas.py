"""Controlador real de Ventas conectado a ArbolCategorias, RegistroVentas, PilaVentas y ventas.txt."""

from datetime import datetime
from decimal import Decimal
from pathlib import Path

from controlador.clientes import ControladorClientes
from controlador.productos import ControladorProductos, FilaProducto
from modelo.entidades.venta import Venta
from modelo.estructuras.estructuras_sistema import PilaVentas, RegistroVentas
from util.rutas import normalizar_texto


DetalleVenta = tuple[str, str, Decimal, int]
FilaVenta = tuple[str, str, tuple[DetalleVenta, ...]]
LineaVenta = tuple[str, int]
MAX_ENTERO_JAVA = 2_147_483_647


class ControladorVentas:
    """Registra ventas reales, descuenta stock en productos.txt y persiste en ventas.txt."""

    def __init__(
        self,
        controlador_clientes: ControladorClientes | None = None,
        controlador_productos: ControladorProductos | None = None,
        ruta_ventas: str | Path = "recursos/ventas.txt",
    ) -> None:
        self._ctrl_clientes = controlador_clientes or ControladorClientes()
        self._ctrl_productos = controlador_productos or ControladorProductos()
        self._registro = RegistroVentas(ruta=ruta_ventas, cargar=True)
        self._pila = PilaVentas()
        for venta in self._registro.obtener_ventas():
            self._pila.apilar(venta)

    @property
    def pila(self) -> PilaVentas:
        return self._pila

    @staticmethod
    def _a_fila(venta: Venta) -> FilaVenta:
        detalles = tuple(
            (
                str(item.producto.id),
                item.producto.nombre,
                Decimal(f"{item.producto.precio:.2f}"),
                item.cantidad,
            )
            for item in venta.productos_vendidos
        )
        return (venta.cliente, venta.fecha, detalles)

    @property
    def ventas(self) -> tuple[FilaVenta, ...]:
        return tuple(self._a_fila(v) for v in self._registro.obtener_ventas())

    @property
    def clientes(self) -> tuple[str, ...]:
        return self._ctrl_clientes.nombres_completos

    @property
    def categorias(self) -> tuple[str, ...]:
        return self._ctrl_productos.categorias

    def productos_por_categoria(self, categoria: str) -> tuple[FilaProducto, ...]:
        return self._ctrl_productos.buscar(categoria=categoria)

    def producto_por_id(self, product_id: str) -> FilaProducto | None:
        prod = self._ctrl_productos.arbol.buscar_producto_por_id_global(product_id)
        if prod is None:
            return None
        return self._ctrl_productos._a_fila(prod)

    def buscar(self, consulta: str = "") -> tuple[FilaVenta, ...]:
        obj = normalizar_texto(consulta)
        if not obj:
            return self.ventas
        return tuple(
            venta
            for venta in self.ventas
            if obj in normalizar_texto(venta[0])
            or obj in normalizar_texto(venta[1])
            or obj in f"{self.calcular_total(venta):.2f}"
            or any(
                obj in normalizar_texto(d[0])
                or obj in normalizar_texto(d[1])
                or obj in str(d[2])
                or obj in str(d[3])
                for d in venta[2]
            )
        )

    @staticmethod
    def calcular_subtotal(detalle: DetalleVenta) -> Decimal:
        return detalle[2] * detalle[3]

    @classmethod
    def calcular_total(cls, venta: FilaVenta) -> Decimal:
        return sum(
            (cls.calcular_subtotal(detalle) for detalle in venta[2]),
            start=Decimal("0.00"),
        )

    def validar_linea_venta(
        self, cliente: str, product_id: str, cantidad_texto: str
    ) -> str | None:
        if not cliente.strip():
            return "Selecciona un cliente."
        if not product_id:
            return "Selecciona un producto."
        prod = self._ctrl_productos.arbol.buscar_producto_por_id_global(product_id)
        if prod is None:
            return "Selecciona un producto válido."
        if prod.precio <= 0:
            return "El precio del producto debe ser mayor que cero."
        cantidad_texto = cantidad_texto.strip()
        if not cantidad_texto.isdecimal():
            return "La cantidad debe ser un entero mayor que cero."
        cantidad = int(cantidad_texto)
        if not 0 < cantidad <= MAX_ENTERO_JAVA:
            return "La cantidad debe ser un entero mayor que cero."
        if prod.stock > 0 and cantidad > prod.stock:
            return f"Stock insuficiente para '{prod.nombre}' (disponible: {prod.stock})."
        return None

    def registrar_venta(
        self, cliente: str, lineas: tuple[LineaVenta, ...]
    ) -> FilaVenta:
        if not cliente.strip():
            raise ValueError("Selecciona un cliente.")
        if not lineas:
            raise ValueError("Agrega al menos un producto a la venta.")

        acumulado_por_prod: dict[str, int] = {}
        for prod_id, cant in lineas:
            error = self.validar_linea_venta(cliente, prod_id, str(cant))
            if error:
                raise ValueError(error)
            acumulado_por_prod[prod_id] = acumulado_por_prod.get(prod_id, 0) + cant
            prod = self._ctrl_productos.arbol.buscar_producto_por_id_global(prod_id)
            if prod is not None and prod.stock > 0 and acumulado_por_prod[prod_id] > prod.stock:
                raise ValueError(
                    f"Stock insuficiente para '{prod.nombre}' (disponible: {prod.stock})."
                )

        venta = Venta(cliente.strip(), datetime.now().strftime("%d/%m/%Y %H:%M"))
        for prod_id, cant in lineas:
            prod = self._ctrl_productos.arbol.buscar_producto_por_id_global(prod_id)
            if prod is None:
                raise ValueError(f"Producto no encontrado: {prod_id}")
            if prod.stock >= cant:
                prod.stock -= cant
            venta.agregar_producto(prod, cant)

        self._registro.registrar_venta(venta)
        self._pila.apilar(venta)
        self._registro.guardar_ventas_estructuradas()
        self._ctrl_productos.arbol.guardar_en_archivo()
        return self._a_fila(venta)
