"""Controlador real de Clientes conectado a ListaClientes y recursos/clientes.txt."""

from pathlib import Path
import re

from modelo.entidades.cliente import Cliente
from modelo.estructuras.estructuras_sistema import ListaClientes
from util.rutas import normalizar_texto


FilaCliente = tuple[str, str, str, str, str, str]


class ControladorClientes:
    """Gestiona CRUD, búsqueda sin tildes y persistencia real en clientes.txt."""

    def __init__(self, ruta_clientes: str | Path = "recursos/clientes.txt") -> None:
        self._lista = ListaClientes(ruta=ruta_clientes, cargar=True)

    @property
    def lista(self) -> ListaClientes:
        return self._lista

    @staticmethod
    def _a_fila(cliente: Cliente) -> FilaCliente:
        return (
            str(cliente.id),
            cliente.dni or "-",
            cliente.nombre,
            cliente.apellidos,
            cliente.telefono or "-",
            cliente.correo or "-",
        )

    @property
    def filas(self) -> tuple[FilaCliente, ...]:
        return tuple(self._a_fila(c) for c in self._lista.obtener_todos())

    @property
    def nombres_completos(self) -> tuple[str, ...]:
        return tuple(c.nombre_completo for c in self._lista.obtener_todos())

    def buscar(self, consulta: str) -> tuple[FilaCliente, ...]:
        objetivo = normalizar_texto(consulta)
        if not objetivo:
            return self.filas
        return tuple(
            fila
            for fila in self.filas
            if objetivo in normalizar_texto(fila[0])
            or objetivo in normalizar_texto(fila[1])
            or objetivo in normalizar_texto(fila[2])
            or objetivo in normalizar_texto(fila[3])
        )

    @staticmethod
    def validar_formulario(valores: tuple[str, ...]) -> str | None:
        if len(valores) != 5:
            raise ValueError("El formulario debe contener cinco campos.")
        dni, nombres, apellidos, telefono, correo = (v.strip() for v in valores)
        if not nombres or not apellidos:
            return "Completa al menos Nombres y Apellidos."
        if dni and dni != "-" and re.fullmatch(r"\d{8}", dni) is None:
            return "El DNI debe contener exactamente 8 dígitos (o dejarlo vacío)."
        return None

    def agregar_cliente(self, valores: tuple[str, ...]) -> str | None:
        error = self.validar_formulario(valores)
        if error:
            return error
        dni, nombres, apellidos, telefono, correo = (v.strip() for v in valores)
        partes_ap = apellidos.split(maxsplit=1)
        ap_pat = partes_ap[0]
        ap_mat = partes_ap[1] if len(partes_ap) > 1 else ""
        nuevo = Cliente(
            id=self._lista.generar_nuevo_id(),
            nombre=nombres,
            ap_paterno=ap_pat,
            ap_materno=ap_mat,
            dni="" if dni == "-" else dni,
            telefono="" if telefono == "-" else telefono,
            correo="" if correo == "-" else correo,
        )
        self._lista.agregar_cliente(nuevo)
        self._lista.guardar_en_archivo()
        return None

    def editar_cliente(self, client_id: str, valores: tuple[str, ...]) -> str | None:
        error = self.validar_formulario(valores)
        if error:
            return error
        dni, nombres, apellidos, telefono, correo = (v.strip() for v in valores)
        partes_ap = apellidos.split(maxsplit=1)
        ap_pat = partes_ap[0]
        ap_mat = partes_ap[1] if len(partes_ap) > 1 else ""
        actualizado = Cliente(
            id=client_id,
            nombre=nombres,
            ap_paterno=ap_pat,
            ap_materno=ap_mat,
            dni="" if dni == "-" else dni,
            telefono="" if telefono == "-" else telefono,
            correo="" if correo == "-" else correo,
        )
        if not self._lista.actualizar_cliente(actualizado):
            return f"No se encontró el cliente con ID {client_id}."
        self._lista.guardar_en_archivo()
        return None

    def eliminar_cliente(self, client_id: str) -> bool:
        eliminado = self._lista.eliminar_cliente_por_id(client_id)
        if eliminado:
            self._lista.guardar_en_archivo()
        return eliminado
