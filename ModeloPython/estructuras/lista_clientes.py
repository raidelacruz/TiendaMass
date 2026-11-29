from estructuras.nodo_cliente import NodoCliente
from modelo.cliente import Cliente
from util.archivo_util import ArchivoUtil


class ListaClientes:

    def __init__(self):
        self.cabeza = None

    def get_cabeza(self):
        return self.cabeza

    def agregar_cliente(self, cliente):

        if self.buscar_cliente_por_id(cliente.get_id()) is not None:
            return False

        nuevo = NodoCliente(cliente)
        nuevo.set_siguiente(self.cabeza)
        self.cabeza = nuevo

        return True

    def buscar_cliente_por_id(self, id):
        actual = self.cabeza

        while actual is not None:

            if actual.get_cliente().get_id() == id:
                return actual.get_cliente()

            actual = actual.get_siguiente()

        return None

    def eliminar_cliente_por_id(self, id):

        if self.cabeza is None:
            return False

        if self.cabeza.get_cliente().get_id() == id:
            self.cabeza = self.cabeza.get_siguiente()
            return True

        anterior = self.cabeza
        actual = self.cabeza.get_siguiente()

        while actual is not None:

            if actual.get_cliente().get_id() == id:
                anterior.set_siguiente(actual.get_siguiente())
                return True

            anterior = actual
            actual = actual.get_siguiente()

        return False

    def contar_clientes(self):

        contador = 0
        actual = self.cabeza

        while actual is not None:
            contador += 1
            actual = actual.get_siguiente()

        return contador

    def mostrar_clientes(self):

        actual = self.cabeza

        while actual is not None:
            print(actual.get_cliente())
            actual = actual.get_siguiente()

    def guardar_en_archivo(self, ruta):
        lineas = []
        actual = self.cabeza

        while actual is not None:
            lineas.append(actual.get_cliente().to_csv())
            actual = actual.get_siguiente()

        ArchivoUtil.escribir_archivo(ruta, lineas)

    def cargar_desde_archivo(self, ruta):
        lineas = ArchivoUtil.leer_archivo(ruta)

        for linea in lineas:
            if linea:
                partes = linea.split(",")
                if len(partes) == 4:
                    id_cliente, nombre, ap_paterno, ap_materno = partes
                    cliente = Cliente(id_cliente, nombre, ap_paterno, ap_materno)
                    self.agregar_cliente(cliente)