from src.tiendamass.modelo.archivo_util import ArchivoUtil
from src.tiendamass.modelo.nodo_categoria import NodoCategoria
from src.tiendamass.modelo.producto import Producto
from src.tiendamass.util.utilidades import normalizar_texto


class ArbolCategorias:
    """
    Árbol Binario de Búsqueda (BST) de categorías de productos.
    Conserva la estructura jerárquica y los recorridos recursivos (InOrden, PreOrden,
    PostOrden) del sistema original, normalizando tildes/mayúsculas en las categorías
    y garantizando unicidad global de IDs de producto.
    """

    def __init__(self) -> None:
        self.raiz: NodoCategoria | None = None

    def limpiar(self) -> None:
        self.raiz = None

    def buscar_producto_por_id_global(self, id_producto: int) -> Producto | None:
        return self._buscar_id_global_recursivo(self.raiz, id_producto)

    def _buscar_id_global_recursivo(
        self, nodo: NodoCategoria | None, id_producto: int
    ) -> Producto | None:
        if nodo is None:
            return None
        encontrado = nodo.productos.buscar_producto_por_id(id_producto)
        if encontrado is not None:
            return encontrado
        izq = self._buscar_id_global_recursivo(nodo.izquierda, id_producto)
        if izq is not None:
            return izq
        return self._buscar_id_global_recursivo(nodo.derecha, id_producto)

    def insertar_producto(
        self, producto: Producto, permitir_reemplazo: bool = False
    ) -> bool:
        """
        Inserta un producto en su categoría (insensible a tildes/mayúsculas).
        Retorna False si el ID ya existe y permitir_reemplazo es False.
        """
        existente = self.buscar_producto_por_id_global(producto.id)
        if existente is not None:
            if not permitir_reemplazo:
                return False
            self.eliminar_producto_por_id_global(producto.id)

        self.raiz = self._insertar_recursivo(self.raiz, producto)
        return True

    def _insertar_recursivo(
        self, nodo: NodoCategoria | None, producto: Producto
    ) -> NodoCategoria:
        if nodo is None:
            nuevo = NodoCategoria(producto.categoria)
            nuevo.productos.agregar_producto(producto)
            return nuevo

        cat_nueva = normalizar_texto(producto.categoria)
        cat_actual = normalizar_texto(nodo.categoria)

        if cat_nueva < cat_actual:
            nodo.izquierda = self._insertar_recursivo(nodo.izquierda, producto)
        elif cat_nueva > cat_actual:
            nodo.derecha = self._insertar_recursivo(nodo.derecha, producto)
        else:
            # Reutiliza el nombre canónico de la categoría existente (ej. 'Lácteos')
            producto.categoria = nodo.categoria
            nodo.productos.agregar_producto(producto)
        return nodo

    def contar_total_productos(self) -> int:
        return self._contar_productos_recursivo(self.raiz)

    def _contar_productos_recursivo(self, nodo: NodoCategoria | None) -> int:
        if nodo is None:
            return 0
        return (
            nodo.productos.contar_productos()
            + self._contar_productos_recursivo(nodo.izquierda)
            + self._contar_productos_recursivo(nodo.derecha)
        )

    def contar_categorias(self) -> int:
        return self._contar_categorias_recursivo(self.raiz)

    def _contar_categorias_recursivo(self, nodo: NodoCategoria | None) -> int:
        if nodo is None:
            return 0
        propia = 0 if nodo.productos.esta_vacia() else 1
        return (
            propia
            + self._contar_categorias_recursivo(nodo.izquierda)
            + self._contar_categorias_recursivo(nodo.derecha)
        )

    def buscar_categoria(self, nombre: str) -> NodoCategoria | None:
        return self._buscar_recursivo(self.raiz, nombre.strip())

    def _buscar_recursivo(
        self, nodo: NodoCategoria | None, nombre: str
    ) -> NodoCategoria | None:
        if nodo is None or not nombre:
            return None
        objetivo = normalizar_texto(nombre)
        actual = normalizar_texto(nodo.categoria)
        if objetivo == actual:
            return nodo
        if objetivo < actual:
            return self._buscar_recursivo(nodo.izquierda, nombre)
        return self._buscar_recursivo(nodo.derecha, nombre)

    def eliminar_producto_por_id(
        self, id_producto: int, categoria: str
    ) -> Producto | None:
        nodo = self.buscar_categoria(categoria)
        if nodo is not None:
            return nodo.productos.eliminar_producto_por_id(id_producto)
        return None

    def eliminar_producto_por_id_global(self, id_producto: int) -> Producto | None:
        return self._eliminar_global_recursivo(self.raiz, id_producto)

    def _eliminar_global_recursivo(
        self, nodo: NodoCategoria | None, id_producto: int
    ) -> Producto | None:
        if nodo is None:
            return None
        eliminado = nodo.productos.eliminar_producto_por_id(id_producto)
        if eliminado is not None:
            return eliminado
        izq = self._eliminar_global_recursivo(nodo.izquierda, id_producto)
        if izq is not None:
            return izq
        return self._eliminar_global_recursivo(nodo.derecha, id_producto)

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
        categorias: list[str] = []
        self._recolectar_categorias(self.raiz, categorias)
        return categorias

    def _recolectar_categorias(
        self, nodo: NodoCategoria | None, categorias: list[str]
    ) -> None:
        if nodo is None:
            return
        self._recolectar_categorias(nodo.izquierda, categorias)
        if not nodo.productos.esta_vacia():
            categorias.append(nodo.categoria)
        self._recolectar_categorias(nodo.derecha, categorias)

    def mostrar_in_orden_como_texto(self) -> str:
        partes: list[str] = []
        self._in_orden_texto(self.raiz, partes)
        return "".join(partes)

    def _in_orden_texto(self, nodo: NodoCategoria | None, partes: list[str]) -> None:
        if nodo is not None:
            self._in_orden_texto(nodo.izquierda, partes)
            partes.append(f"Categoría: {nodo.categoria}\n{nodo.productos}\n")
            self._in_orden_texto(nodo.derecha, partes)

    def mostrar_pre_orden_como_texto(self) -> str:
        partes: list[str] = []
        self._pre_orden_texto(self.raiz, partes)
        return "".join(partes)

    def _pre_orden_texto(self, nodo: NodoCategoria | None, partes: list[str]) -> None:
        if nodo is not None:
            partes.append(f"Categoría: {nodo.categoria}\n{nodo.productos}\n")
            self._pre_orden_texto(nodo.izquierda, partes)
            self._pre_orden_texto(nodo.derecha, partes)

    def mostrar_post_orden_como_texto(self) -> str:
        partes: list[str] = []
        self._post_orden_texto(self.raiz, partes)
        return "".join(partes)

    def _post_orden_texto(self, nodo: NodoCategoria | None, partes: list[str]) -> None:
        if nodo is not None:
            self._post_orden_texto(nodo.izquierda, partes)
            self._post_orden_texto(nodo.derecha, partes)
            partes.append(f"Categoría: {nodo.categoria}\n{nodo.productos}\n")

    def cargar_desde_archivo(self, ruta: str = "src/recursos/productos.txt") -> None:
        self.limpiar()
        for linea in ArchivoUtil.leer_archivo(ruta):
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split(",")
            if len(partes) >= 4:
                try:
                    id_prod = int(partes[0].strip())
                    nombre = partes[1].strip()
                    precio = float(partes[2].strip())
                    categoria = partes[3].strip()
                    stock = int(partes[4].strip()) if len(partes) >= 5 else 0
                    self.insertar_producto(
                        Producto(id_prod, nombre, precio, categoria, stock),
                        permitir_reemplazo=False,
                    )
                except ValueError:
                    print(f"Error al cargar producto en árbol: {linea}")

    def guardar_todos_los_productos_en_archivo(
        self, ruta: str = "src/recursos/productos.txt"
    ) -> None:
        productos = self.obtener_todos_in_orden()
        lineas = [p.to_csv() for p in productos]
        ArchivoUtil.escribir_archivo(ruta, lineas)
