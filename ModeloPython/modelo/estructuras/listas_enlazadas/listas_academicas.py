"""Listas enlazadas académicas con nodos manuales (aporte de Alessandra Condeso)."""

from modelo.entidades.cliente import Cliente
from modelo.entidades.producto import Producto
from util.archivo_util import ArchivoUtil


class NodoCliente:
    def __init__(self, cliente: Cliente) -> None:
        self.cliente = cliente
        self.siguiente: NodoCliente | None = None

    def get_cliente(self) -> Cliente:
        return self.cliente

    def set_cliente(self, cliente: Cliente) -> None:
        self.cliente = cliente

    def get_siguiente(self) -> "NodoCliente | None":
        return self.siguiente

    def set_siguiente(self, siguiente: "NodoCliente | None") -> None:
        self.siguiente = siguiente


class ListaClientesEnlazada:
    """Lista enlazada simple de clientes implementada con nodos manuales."""

    def __init__(self) -> None:
        self.cabeza: NodoCliente | None = None

    def agregar_cliente(self, cliente: Cliente) -> bool:
        if self.buscar_cliente_por_id(cliente.get_id()) is not None:
            return False
        nuevo = NodoCliente(cliente)
        nuevo.set_siguiente(self.cabeza)
        self.cabeza = nuevo
        return True

    def buscar_cliente_por_id(self, id_cliente: int | str) -> Cliente | None:
        actual = self.cabeza
        while actual is not None:
            if str(actual.get_cliente().get_id()) == str(id_cliente):
                return actual.get_cliente()
            actual = actual.get_siguiente()
        return None

    def eliminar_cliente_por_id(self, id_cliente: int | str) -> bool:
        if self.cabeza is None:
            return False
        if str(self.cabeza.get_cliente().get_id()) == str(id_cliente):
            self.cabeza = self.cabeza.get_siguiente()
            return True
        anterior = self.cabeza
        actual = self.cabeza.get_siguiente()
        while actual is not None:
            if str(actual.get_cliente().get_id()) == str(id_cliente):
                anterior.set_siguiente(actual.get_siguiente())
                return True
            anterior = actual
            actual = actual.get_siguiente()
        return False

    def contar_clientes(self) -> int:
        contador = 0
        actual = self.cabeza
        while actual is not None:
            contador += 1
            actual = actual.get_siguiente()
        return contador

    def guardar_en_archivo(self, ruta: str) -> None:
        lineas: list[str] = []
        actual = self.cabeza
        while actual is not None:
            lineas.append(actual.get_cliente().to_csv())
            actual = actual.get_siguiente()
        ArchivoUtil.escribir_archivo(ruta, lineas)


class NodoProducto:
    def __init__(self, producto: Producto) -> None:
        self.producto = producto
        self.siguiente: NodoProducto | None = None

    def get_producto(self) -> Producto:
        return self.producto

    def set_producto(self, producto: Producto) -> None:
        self.producto = producto

    def get_siguiente(self) -> "NodoProducto | None":
        return self.siguiente

    def set_siguiente(self, siguiente: "NodoProducto | None") -> None:
        self.siguiente = siguiente


class ListaProductosEnlazada:
    """Lista enlazada simple de productos implementada con nodos manuales."""

    def __init__(self) -> None:
        self.cabeza: NodoProducto | None = None

    def agregar_producto(self, producto: Producto) -> None:
        nuevo = NodoProducto(producto)
        if self.cabeza is None:
            self.cabeza = nuevo
            return
        actual = self.cabeza
        while actual.get_siguiente() is not None:
            actual = actual.get_siguiente()
        actual.set_siguiente(nuevo)

    def buscar_producto_por_id(self, id_prod: int | str) -> Producto | None:
        actual = self.cabeza
        while actual is not None:
            if str(actual.get_producto().get_id()) == str(id_prod):
                return actual.get_producto()
            actual = actual.get_siguiente()
        return None

    def eliminar_producto_por_id(self, id_prod: int | str) -> bool:
        if self.cabeza is None:
            return False
        if str(self.cabeza.get_producto().get_id()) == str(id_prod):
            self.cabeza = self.cabeza.get_siguiente()
            return True
        anterior = self.cabeza
        actual = self.cabeza.get_siguiente()
        while actual is not None:
            if str(actual.get_producto().get_id()) == str(id_prod):
                anterior.set_siguiente(actual.get_siguiente())
                return True
            anterior = actual
            actual = actual.get_siguiente()
        return False

    def contar_productos(self) -> int:
        contador = 0
        actual = self.cabeza
        while actual is not None:
            contador += 1
            actual = actual.get_siguiente()
        return contador

    def guardar_en_archivo(self, ruta: str) -> None:
        lineas: list[str] = []
        actual = self.cabeza
        while actual is not None:
            lineas.append(actual.get_producto().to_csv())
            actual = actual.get_siguiente()
        ArchivoUtil.escribir_archivo(ruta, lineas)
