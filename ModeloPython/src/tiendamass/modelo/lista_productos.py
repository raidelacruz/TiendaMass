from src.tiendamass.modelo.archivo_util import ArchivoUtil
from src.tiendamass.modelo.producto import Producto


class ListaProductos:
    """
    Inventario lineal de productos sobre arreglo dinámico (list[Producto]).
    Reemplaza NodoProducto de Java y soporta selección lineal de extremos
    (mayor precio y mayor stock) descrita en la documentación del proyecto.
    """

    def __init__(self, cargar_inicial: bool = True) -> None:
        self.productos: list[Producto] = []
        if cargar_inicial:
            self.cargar_desde_archivo("src/recursos/productos.txt")

    def agregar_producto(self, producto: Producto) -> None:
        existente = self.buscar_producto_por_id(producto.id)
        if existente is not None:
            existente.nombre = producto.nombre
            existente.precio = producto.precio
            existente.categoria = producto.categoria
            existente.stock = producto.stock
        else:
            self.productos.append(producto)

    def buscar_producto_por_id(self, id_producto: int) -> Producto | None:
        for prod in self.productos:
            if prod.id == id_producto:
                return prod
        return None

    def eliminar_producto_por_id(self, id_producto: int) -> bool:
        for idx, prod in enumerate(self.productos):
            if prod.id == id_producto:
                self.productos.pop(idx)
                return True
        return False

    def obtener_todos(self) -> list[Producto]:
        return list(self.productos)

    def mostrar_productos(self) -> None:
        for prod in self.productos:
            print(prod)

    def contar_productos(self) -> int:
        return len(self.productos)

    def seleccionar_mayor_precio(self) -> Producto | None:
        """Selección lineal O(n) del producto con mayor precio."""
        if not self.productos:
            return None
        mayor = self.productos[0]
        for prod in self.productos[1:]:
            if prod.precio > mayor.precio:
                mayor = prod
        return mayor

    def seleccionar_mayor_stock(self) -> Producto | None:
        """Selección lineal O(n) del producto con mayor stock."""
        if not self.productos:
            return None
        mayor = self.productos[0]
        for prod in self.productos[1:]:
            if prod.stock > mayor.stock:
                mayor = prod
        return mayor

    def cargar_desde_archivo(self, ruta: str = "src/recursos/productos.txt") -> None:
        self.productos.clear()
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
                    self.agregar_producto(
                        Producto(id_prod, nombre, precio, categoria, stock)
                    )
                except ValueError:
                    print(f"Error al parsear producto: {linea}")

    def guardar_en_archivo(self, ruta: str = "src/recursos/productos.txt") -> None:
        lineas = [p.to_csv() for p in self.productos]
        ArchivoUtil.escribir_archivo(ruta, lineas)
