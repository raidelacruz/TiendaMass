from src.tiendamass.modelo.archivo_util import ArchivoUtil
from src.tiendamass.modelo.cliente import Cliente
from src.tiendamass.util.utilidades import normalizar_texto


class ListaClientes:
    """
    Colección de clientes implementada con un arreglo dinámico (list[Cliente]).
    Reemplaza la lista enlazada manual (NodoCliente) de Java respetando todas las
    operaciones CRUD, ordenamiento alfabético y persistencia en clientes.txt.
    """

    def __init__(self, cargar_inicial: bool = True) -> None:
        self.clientes: list[Cliente] = []
        if cargar_inicial:
            self.cargar_desde_archivo("src/recursos/clientes.txt")

    def agregar_cliente(self, cliente: Cliente, al_inicio: bool = True) -> bool:
        if self.buscar_cliente_por_id(cliente.id) is not None:
            return False
        if al_inicio:
            self.clientes.insert(0, cliente)
        else:
            self.clientes.append(cliente)
        return True

    def buscar_cliente_por_id(self, id_cliente: int) -> Cliente | None:
        for cliente in self.clientes:
            if cliente.id == id_cliente:
                return cliente
        return None

    def buscar_por_nombre(self, fragmento: str) -> list[Cliente]:
        """Busca clientes por nombre o apellidos sin distinguir tildes ni mayúsculas."""
        objetivo = normalizar_texto(fragmento)
        if not objetivo:
            return []
        return [
            c for c in self.clientes if objetivo in normalizar_texto(c.nombre_completo)
        ]

    def obtener_clientes_ordenados_por_nombre(self) -> list[Cliente]:
        arreglo = list(self.clientes)
        n = len(arreglo)
        for j in range(n - 1):
            for k in range(n - j - 1):
                if normalizar_texto(arreglo[k].nombre_completo) > normalizar_texto(
                    arreglo[k + 1].nombre_completo
                ):
                    arreglo[k], arreglo[k + 1] = arreglo[k + 1], arreglo[k]
        return arreglo

    def eliminar_cliente_por_id(self, id_cliente: int) -> bool:
        for idx, cliente in enumerate(self.clientes):
            if cliente.id == id_cliente:
                self.clientes.pop(idx)
                return True
        return False

    def mostrar_clientes(self) -> None:
        for cliente in self.clientes:
            print(cliente)

    def contar_clientes(self) -> int:
        return len(self.clientes)

    def obtener_todos(self) -> list[Cliente]:
        return list(self.clientes)

    def cargar_desde_archivo(self, ruta: str = "src/recursos/clientes.txt") -> None:
        self.clientes.clear()
        for linea in ArchivoUtil.leer_archivo(ruta):
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split(",")
            if len(partes) >= 2:
                try:
                    id_cli = int(partes[0].strip())
                    nombre = partes[1].strip()
                    ap_pat = partes[2].strip() if len(partes) > 2 else ""
                    ap_mat = partes[3].strip() if len(partes) > 3 else ""
                    if self.buscar_cliente_por_id(id_cli) is None:
                        self.clientes.append(Cliente(id_cli, nombre, ap_pat, ap_mat))
                except ValueError:
                    print(f"Error al parsear cliente: {linea}")

    def guardar_en_archivo(self, ruta: str = "src/recursos/clientes.txt") -> None:
        lineas = [c.to_csv() for c in self.clientes]
        ArchivoUtil.escribir_archivo(ruta, lineas)

    def obtener_clientes_como_arreglo(self) -> list[str]:
        return [f"{c.id} - {c.nombre_completo}" for c in self.clientes]
