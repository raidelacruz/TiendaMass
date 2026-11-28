from estructuras.nodo_producto import NodoProducto
from modelo.producto import Producto
from util.archivo_util import ArchivoUtil


class ListaProductos:

    def __init__(self):
        self.cabeza = None

    def agregar_producto(self, producto):

        nuevo = NodoProducto(producto)

        if self.cabeza is None:
            self.cabeza = nuevo

        else:

            actual = self.cabeza

            while actual.get_siguiente() is not None:
                actual = actual.get_siguiente()

            actual.set_siguiente(nuevo)

    def buscar_producto_por_id(self, id):

        actual = self.cabeza

        while actual is not None:

            if actual.get_producto().get_id() == id:
                return actual.get_producto()

            actual = actual.get_siguiente()

        return None

    def eliminar_producto_por_id(self, id):

        if self.cabeza is None:
            return False

        if self.cabeza.get_producto().get_id() == id:
            self.cabeza = self.cabeza.get_siguiente()
            return True

        anterior = self.cabeza
        actual = self.cabeza.get_siguiente()

        while actual is not None:

            if actual.get_producto().get_id() == id:
                anterior.set_siguiente(actual.get_siguiente())
                return True

            anterior = actual
            actual = actual.get_siguiente()

        return False

    def contar_productos(self):

        contador = 0
        actual = self.cabeza

        while actual is not None:
            contador += 1
            actual = actual.get_siguiente()

        return contador

    def mostrar_productos(self):

        actual = self.cabeza

        while actual is not None:
            print(actual.get_producto())
            actual = actual.get_siguiente()

    def guardar_en_archivo(self, ruta):
        lineas = []
        actual = self.cabeza

        while actual is not None:
            lineas.append(actual.get_producto().to_csv())
            actual = actual.get_siguiente()

        ArchivoUtil.escribir_archivo(ruta, lineas)

    def cargar_desde_archivo(self, ruta):
        lineas = ArchivoUtil.leer_archivo(ruta)

        for linea in lineas:
            if linea:
                partes = linea.split(",")
                if len(partes) == 4:
                    id_prod, nombre, precio, categoria = partes
                    producto = Producto(id_prod, nombre, float(precio), categoria)
                    self.agregar_producto(producto)