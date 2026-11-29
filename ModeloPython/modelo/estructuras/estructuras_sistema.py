"""Estructuras de datos operativas sobre arreglos dinámicos, deque, dict y BST."""

from collections import deque
from pathlib import Path

from algoritmos.ordenamiento import Ordenamiento
from modelo.entidades.cliente import Cliente
from modelo.entidades.producto import Producto
from modelo.entidades.venta import Factura, Venta
from util.archivo_util import ArchivoUtil
from util.rutas import normalizar_texto


class ListaClientes:
    """Colección de clientes sobre arreglo dinámico (list[Cliente]) con persistencia UTF-8."""

    def __init__(self, ruta: str | Path = "recursos/clientes.txt", cargar: bool = True) -> None:
        self.ruta = ruta
        self.clientes: list[Cliente] = []
        if cargar:
            self.cargar_desde_archivo(ruta)

    def generar_nuevo_id(self) -> int:
        ids = [int(c.id) for c in self.clientes if str(c.id).isdigit()]
        return (max(ids) + 1) if ids else 1

    def agregar_cliente(self, cliente: Cliente) -> bool:
        if self.buscar_cliente_por_id(cliente.id) is not None:
            return False
        self.clientes.insert(0, cliente)
        return True

    def actualizar_cliente(self, cliente: Cliente) -> bool:
        for idx, actual in enumerate(self.clientes):
            if str(actual.id) == str(cliente.id):
                self.clientes[idx] = cliente
                return True
        return False

    def buscar_cliente_por_id(self, id_cliente: int | str) -> Cliente | None:
        for cli in self.clientes:
            if str(cli.id) == str(id_cliente):
                return cli
        return None

    def eliminar_cliente_por_id(self, id_cliente: int | str) -> bool:
        for idx, cli in enumerate(self.clientes):
            if str(cli.id) == str(id_cliente):
                self.clientes.pop(idx)
                return True
        return False

    def obtener_todos(self) -> list[Cliente]:
        return list(self.clientes)

    def contar_clientes(self) -> int:
        return len(self.clientes)

    def cargar_desde_archivo(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        self.clientes.clear()
        for linea in ArchivoUtil.leer_archivo(destino):
            if not linea.strip():
                continue
            partes = [p.strip() for p in linea.split(",")]
            if len(partes) >= 2:
                try:
                    id_cli = int(partes[0])
                    nombre = partes[1]
                    ap_pat = partes[2] if len(partes) > 2 else ""
                    ap_mat = partes[3] if len(partes) > 3 else ""
                    dni = partes[4] if len(partes) > 4 else ""
                    tel = partes[5] if len(partes) > 5 else ""
                    correo = partes[6] if len(partes) > 6 else ""
                    if self.buscar_cliente_por_id(id_cli) is None:
                        self.clientes.append(
                            Cliente(id_cli, nombre, ap_pat, ap_mat, dni, tel, correo)
                        )
                except ValueError:
                    continue

    def guardar_en_archivo(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        ArchivoUtil.escribir_archivo(destino, [c.to_csv() for c in self.clientes])


class ColaProducto:
    """Colección de productos asociada a una categoría del árbol binario."""

    def __init__(self) -> None:
        self.productos: list[Producto] = []

    def agregar_producto(self, producto: Producto) -> None:
        for idx, existente in enumerate(self.productos):
            if str(existente.id) == str(producto.id):
                self.productos[idx] = producto
                return
        self.productos.append(producto)

    def eliminar_producto_por_id(self, id_producto: int | str) -> Producto | None:
        for idx, prod in enumerate(self.productos):
            if str(prod.id) == str(id_producto):
                return self.productos.pop(idx)
        return None

    def buscar_producto_por_id(self, id_producto: int | str) -> Producto | None:
        for prod in self.productos:
            if str(prod.id) == str(id_producto):
                return prod
        return None

    def esta_vacia(self) -> bool:
        return len(self.productos) == 0

    def contar_productos(self) -> int:
        return len(self.productos)

    def copiar_productos(self) -> list[Producto]:
        return list(self.productos)

    def obtener_productos_ordenados_por_precio(self) -> list[Producto]:
        copia = self.copiar_productos()
        Ordenamiento.burbuja_por_precio(copia)
        return copia

    def obtener_productos_ordenados_por_nombre(self) -> list[Producto]:
        copia = self.copiar_productos()
        Ordenamiento.quicksort_por_nombre(copia)
        return copia


class NodoCategoria:
    """Nodo del Árbol Binario de Búsqueda (BST) de categorías."""

    def __init__(self, nombre_categoria: str) -> None:
        self.nombre_categoria = nombre_categoria.strip()
        self.productos = ColaProducto()
        self.izquierda: NodoCategoria | None = None
        self.derecha: NodoCategoria | None = None

    @property
    def categoria(self) -> str:
        return self.nombre_categoria


class ArbolCategorias:
    """Árbol Binario de Búsqueda de categorías con unicidad global de IDs y normalización de tildes."""

    def __init__(self, ruta: str | Path = "recursos/productos.txt", cargar: bool = True) -> None:
        self.ruta = ruta
        self.raiz: NodoCategoria | None = None
        if cargar:
            self.cargar_desde_archivo(ruta)

    def limpiar(self) -> None:
        self.raiz = None

    def generar_nuevo_id(self) -> int:
        ids = [int(p.id) for p in self.obtener_todos_in_orden() if str(p.id).isdigit()]
        return (max(ids) + 1) if ids else 1

    def buscar_producto_por_id_global(self, id_producto: int | str) -> Producto | None:
        return self._buscar_id_global(self.raiz, id_producto)

    def _buscar_id_global(
        self, nodo: NodoCategoria | None, id_producto: int | str
    ) -> Producto | None:
        if nodo is None:
            return None
        encontrado = nodo.productos.buscar_producto_por_id(id_producto)
        if encontrado is not None:
            return encontrado
        izq = self._buscar_id_global(nodo.izquierda, id_producto)
        if izq is not None:
            return izq
        return self._buscar_id_global(nodo.derecha, id_producto)

    def insertar_producto(
        self, producto: Producto, permitir_reemplazo: bool = False
    ) -> bool:
        existente = self.buscar_producto_por_id_global(producto.id)
        if existente is not None:
            if not permitir_reemplazo:
                return False
            self.eliminar_producto_por_id_global(producto.id)
        self.raiz = self._insertar_rec(self.raiz, producto)
        return True

    def _insertar_rec(
        self, nodo: NodoCategoria | None, producto: Producto
    ) -> NodoCategoria:
        if nodo is None:
            nuevo = NodoCategoria(producto.categoria)
            nuevo.productos.agregar_producto(producto)
            return nuevo
        cat_nueva = normalizar_texto(producto.categoria)
        cat_actual = normalizar_texto(nodo.categoria)
        if cat_nueva < cat_actual:
            nodo.izquierda = self._insertar_rec(nodo.izquierda, producto)
        elif cat_nueva > cat_actual:
            nodo.derecha = self._insertar_rec(nodo.derecha, producto)
        else:
            producto.categoria = nodo.categoria
            nodo.productos.agregar_producto(producto)
        return nodo

    def eliminar_producto_por_id_global(self, id_producto: int | str) -> Producto | None:
        return self._eliminar_global_rec(self.raiz, id_producto)

    def _eliminar_global_rec(
        self, nodo: NodoCategoria | None, id_producto: int | str
    ) -> Producto | None:
        if nodo is None:
            return None
        eliminado = nodo.productos.eliminar_producto_por_id(id_producto)
        if eliminado is not None:
            return eliminado
        izq = self._eliminar_global_rec(nodo.izquierda, id_producto)
        if izq is not None:
            return izq
        return self._eliminar_global_rec(nodo.derecha, id_producto)

    def buscar_categoria(self, nombre: str) -> NodoCategoria | None:
        return self._buscar_cat_rec(self.raiz, nombre)

    def _buscar_cat_rec(
        self, nodo: NodoCategoria | None, nombre: str
    ) -> NodoCategoria | None:
        if nodo is None or not nombre.strip():
            return None
        obj = normalizar_texto(nombre)
        act = normalizar_texto(nodo.categoria)
        if obj == act:
            return nodo
        if obj < act:
            return self._buscar_cat_rec(nodo.izquierda, nombre)
        return self._buscar_cat_rec(nodo.derecha, nombre)

    def obtener_todos_in_orden(self) -> list[Producto]:
        resultado: list[Producto] = []
        self._recolectar_in_orden(self.raiz, resultado)
        return resultado

    def _recolectar_in_orden(
        self, nodo: NodoCategoria | None, resultado: list[Producto]
    ) -> None:
        if nodo is None:
            return
        self._recolectar_in_orden(nodo.izquierda, resultado)
        resultado.extend(nodo.productos.copiar_productos())
        self._recolectar_in_orden(nodo.derecha, resultado)

    def obtener_categorias_in_orden(self) -> list[str]:
        cats: list[str] = []
        self._recolectar_cats(self.raiz, cats)
        return cats

    def _recolectar_cats(self, nodo: NodoCategoria | None, cats: list[str]) -> None:
        if nodo is None:
            return
        self._recolectar_cats(nodo.izquierda, cats)
        if not nodo.productos.esta_vacia():
            cats.append(nodo.categoria)
        self._recolectar_cats(nodo.derecha, cats)

    def contar_total_productos(self) -> int:
        return len(self.obtener_todos_in_orden())

    def contar_categorias(self) -> int:
        return len(self.obtener_categorias_in_orden())

    def cargar_desde_archivo(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        self.limpiar()
        for linea in ArchivoUtil.leer_archivo(destino):
            if not linea.strip():
                continue
            partes = [p.strip() for p in linea.split(",")]
            if len(partes) >= 4:
                try:
                    id_prod = int(partes[0])
                    nombre = partes[1]
                    precio = float(partes[2])
                    categoria = partes[3]
                    stock = int(partes[4]) if len(partes) >= 5 else 0
                    self.insertar_producto(
                        Producto(id_prod, nombre, precio, categoria, stock),
                        permitir_reemplazo=False,
                    )
                except ValueError:
                    continue

    def guardar_en_archivo(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        productos = self.obtener_todos_in_orden()
        Ordenamiento.quicksort_por_id(productos)
        ArchivoUtil.escribir_archivo(destino, [p.to_csv() for p in productos])


class ColaPedidos:
    """Cola FIFO de pedidos pendientes sobre collections.deque[Factura] con persistencia PEDIDO..FIN."""

    def __init__(self, ruta: str | Path = "recursos/pedidos.txt", cargar: bool = True) -> None:
        self.ruta = ruta
        self.pedidos: deque[Factura] = deque()
        if cargar:
            self.cargar_desde_archivo(ruta)

    def esta_vacia(self) -> bool:
        return len(self.pedidos) == 0

    def contar_pedidos(self) -> int:
        return len(self.pedidos)

    def generar_nuevo_id(self) -> int:
        ids = [f.id_factura for f in self.pedidos]
        return (max(ids) + 1) if ids else 1

    def encolar(self, factura: Factura) -> None:
        self.pedidos.append(factura)

    def desencolar(self) -> Factura | None:
        if self.esta_vacia():
            return None
        return self.pedidos.popleft()

    def obtener_pedidos(self) -> list[Factura]:
        return list(self.pedidos)

    def guardar_en_archivo(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        lineas: list[str] = []
        for factura in self.pedidos:
            lineas.append("PEDIDO")
            if factura.cliente is not None:
                c = factura.cliente
                lineas.append(f"{c.id},{c.nombre},{c.ap_paterno},{c.ap_materno}")
            else:
                lineas.append("0,SinNombre,,")
            lineas.append(factura.fecha)
            for det in factura.detalles:
                p = det.producto
                lineas.append(f"{p.id},{p.nombre},{p.precio},{det.cantidad}")
            lineas.append("FIN")
        ArchivoUtil.escribir_archivo(destino, lineas)

    def cargar_desde_archivo(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        self.pedidos.clear()
        factura_actual: Factura | None = None
        contador = 1
        for linea in ArchivoUtil.leer_archivo(destino):
            linea = linea.strip()
            if not linea:
                continue
            if linea == "PEDIDO":
                factura_actual = Factura(id_factura=contador)
                contador += 1
            elif factura_actual is not None and factura_actual.cliente is None:
                partes = [p.strip() for p in linea.split(",")]
                if len(partes) >= 4:
                    try:
                        factura_actual.cliente = Cliente(
                            int(partes[0]), partes[1], partes[2], partes[3]
                        )
                    except ValueError:
                        continue
            elif factura_actual is not None and not factura_actual.fecha:
                factura_actual.fecha = linea
            elif linea == "FIN":
                if factura_actual is not None:
                    self.encolar(factura_actual)
                    factura_actual = None
            elif factura_actual is not None:
                partes = [p.strip() for p in linea.split(",")]
                if len(partes) >= 4:
                    try:
                        prod = Producto(int(partes[0]), partes[1], float(partes[2]), "")
                        factura_actual.agregar_producto(prod, int(partes[3]))
                    except ValueError:
                        continue


class PilaProducto:
    """Pila LIFO para productos eliminados recientemente."""

    def __init__(self) -> None:
        self._pila: list[Producto] = []

    def apilar(self, producto: Producto) -> None:
        self._pila.append(producto)

    def desapilar(self) -> Producto | None:
        return self._pila.pop() if self._pila else None

    def esta_vacia(self) -> bool:
        return len(self._pila) == 0


class PilaVentas:
    """Pila LIFO de ventas con analítica O(n) sobre diccionarios nativos."""

    def __init__(self) -> None:
        self._ventas: list[Venta] = []

    def apilar(self, venta: Venta) -> None:
        self._ventas.append(venta)

    def esta_vacia(self) -> bool:
        return len(self._ventas) == 0

    def obtener_ventas_lifo(self) -> list[Venta]:
        return list(reversed(self._ventas))

    def contar_ventas(self) -> int:
        return len(self._ventas)

    def cliente_mas_frecuente(self) -> str:
        if not self._ventas:
            return "Ninguno"
        conteo: dict[str, int] = {}
        for v in self._ventas:
            conteo[v.cliente] = conteo.get(v.cliente, 0) + 1
        return max(conteo, key=lambda k: conteo[k])

    def producto_mas_vendido(self) -> str:
        if not self._ventas:
            return "Ninguno"
        cantidades: dict[str, int] = {}
        for v in self._ventas:
            for item in v.productos_vendidos:
                cantidades[item.producto.nombre] = (
                    cantidades.get(item.producto.nombre, 0) + item.cantidad
                )
        return max(cantidades, key=lambda k: cantidades[k]) if cantidades else "Ninguno"

    def total_vendido(self) -> float:
        return sum(v.total for v in self._ventas)


class RegistroVentas:
    """Registro cronológico de ventas con persistencia estructurada VENTA..FIN en UTF-8."""

    def __init__(self, ruta: str | Path = "recursos/ventas.txt", cargar: bool = True) -> None:
        self.ruta = ruta
        self.ventas: list[Venta] = []
        if cargar:
            self.cargar_ventas_desde_archivo(ruta)

    def registrar_venta(self, venta: Venta) -> None:
        self.ventas.append(venta)

    def obtener_ventas(self) -> list[Venta]:
        return list(self.ventas)

    def contar_ventas(self) -> int:
        return len(self.ventas)

    def guardar_ventas_estructuradas(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        lineas: list[str] = []
        for venta in self.ventas:
            lineas.append("VENTA")
            lineas.append(venta.cliente)
            lineas.append(venta.fecha)
            for item in venta.productos_vendidos:
                p = item.producto
                lineas.append(f"{p.id},{p.nombre},{p.precio},{item.cantidad}")
            lineas.append("FIN")
        ArchivoUtil.escribir_archivo(destino, lineas)

    def cargar_ventas_desde_archivo(self, ruta: str | Path | None = None) -> None:
        destino = ruta or self.ruta
        self.ventas.clear()
        venta_actual: Venta | None = None
        for linea in ArchivoUtil.leer_archivo(destino):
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
                partes = [p.strip() for p in linea.split(",")]
                if len(partes) >= 4:
                    try:
                        prod = Producto(int(partes[0]), partes[1], float(partes[2]), "")
                        venta_actual.agregar_producto(prod, int(partes[3]))
                    except ValueError:
                        continue
