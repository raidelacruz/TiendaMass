"""Controlador real de Productos conectado a ArbolCategorias, PilaProducto y productos.txt."""

from decimal import Decimal, InvalidOperation
from pathlib import Path

from algoritmos.ordenamiento import Ordenamiento
from modelo.entidades.producto import Producto
from modelo.estructuras.estructuras_sistema import ArbolCategorias, PilaProducto
from util.rutas import normalizar_texto


FilaProducto = tuple[str, str, Decimal, str, int]


class ControladorProductos:
    """Gestiona inventario real en ArbolCategorias (BST) y persiste en productos.txt."""

    def __init__(self, ruta_productos: str | Path = "recursos/productos.txt") -> None:
        self._arbol = ArbolCategorias(ruta=ruta_productos, cargar=True)
        self._pila_eliminados = PilaProducto()

    @property
    def arbol(self) -> ArbolCategorias:
        return self._arbol

    @staticmethod
    def _a_fila(prod: Producto) -> FilaProducto:
        return (
            str(prod.id),
            prod.nombre,
            Decimal(f"{prod.precio:.2f}"),
            prod.categoria,
            prod.stock,
        )

    @property
    def filas(self) -> tuple[FilaProducto, ...]:
        productos = self._arbol.obtener_todos_in_orden()
        Ordenamiento.quicksort_por_id(productos)
        return tuple(self._a_fila(p) for p in productos)

    @property
    def categorias(self) -> tuple[str, ...]:
        return tuple(self._arbol.obtener_categorias_in_orden())

    def buscar(
        self, consulta: str = "", categoria: str = ""
    ) -> tuple[FilaProducto, ...]:
        obj_q = normalizar_texto(consulta)
        obj_cat = normalizar_texto(categoria)
        return tuple(
            fila
            for fila in self.filas
            if (
                not obj_q
                or obj_q in normalizar_texto(fila[0])
                or obj_q in normalizar_texto(fila[1])
            )
            and (not obj_cat or normalizar_texto(fila[3]) == obj_cat)
        )

    @staticmethod
    def validar_formulario(valores: tuple[str, ...]) -> str | None:
        if len(valores) != 4:
            raise ValueError("El formulario debe contener cuatro campos.")
        if any(not valor.strip() for valor in valores):
            return "Completa todos los campos antes de continuar."
        try:
            precio = Decimal(valores[1].strip())
        except InvalidOperation:
            return "El precio debe ser un número válido mayor que cero."
        if not precio.is_finite() or precio <= 0:
            return "El precio debe ser un número válido mayor que cero."
        stock = valores[3].strip()
        if not stock.isdecimal():
            return "El stock debe ser un entero no negativo."
        return None

    def agregar_producto(self, valores: tuple[str, ...]) -> str | None:
        error = self.validar_formulario(valores)
        if error:
            return error
        nombre, precio_txt, categoria, stock_txt = (v.strip() for v in valores)
        nuevo = Producto(
            id=self._arbol.generar_nuevo_id(),
            nombre=nombre,
            precio=float(Decimal(precio_txt)),
            categoria=categoria,
            stock=int(stock_txt),
        )
        self._arbol.insertar_producto(nuevo)
        self._arbol.guardar_en_archivo()
        return None

    def editar_producto(self, product_id: str, valores: tuple[str, ...]) -> str | None:
        error = self.validar_formulario(valores)
        if error:
            return error
        if self._arbol.buscar_producto_por_id_global(product_id) is None:
            return f"No se encontró el producto con ID {product_id}."
        nombre, precio_txt, categoria, stock_txt = (v.strip() for v in valores)
        actualizado = Producto(
            id=product_id,
            nombre=nombre,
            precio=float(Decimal(precio_txt)),
            categoria=categoria,
            stock=int(stock_txt),
        )
        self._arbol.insertar_producto(actualizado, permitir_reemplazo=True)
        self._arbol.guardar_en_archivo()
        return None

    def eliminar_producto(self, product_id: str) -> bool:
        eliminado = self._arbol.eliminar_producto_por_id_global(product_id)
        if eliminado is not None:
            self._pila_eliminados.apilar(eliminado)
            self._arbol.guardar_en_archivo()
            return True
        return False

    def ajustar_stock(
        self, product_id: str, cantidad: int, *, aumentar: bool
    ) -> str | None:
        if type(cantidad) is not int or cantidad <= 0:
            return "Ingresa una cantidad entera mayor que cero."
        prod = self._arbol.buscar_producto_por_id_global(product_id)
        if prod is None:
            raise KeyError(f"Producto no encontrado: {product_id}")
        if not aumentar and cantidad > prod.stock:
            return "La cantidad no puede superar el stock disponible."
        prod.stock = prod.stock + cantidad if aumentar else prod.stock - cantidad
        self._arbol.guardar_en_archivo()
        return None
