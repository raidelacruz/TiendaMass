"""Estado de navegación y secciones disponibles en el dashboard."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SeccionDashboard:
    """Metadatos de una opción de navegación."""

    clave: str
    titulo: str
    icono: str
    descripcion: str


SECCIONES = (
    SeccionDashboard("inicio", "Inicio", "inicio", "Resumen del sistema"),
    SeccionDashboard("clientes", "Clientes", "clientes", "Registro y consulta de clientes"),
    SeccionDashboard("productos", "Productos", "productos", "Productos y categorías"),
    SeccionDashboard("pedidos", "Pedidos", "pedidos", "Pedidos pendientes"),
    SeccionDashboard("ventas", "Ventas", "dinero", "Punto de venta"),
    SeccionDashboard("historial", "Historial", "historial", "Historial de ventas"),
    SeccionDashboard("reportes", "Reportes", "reportes", "Reportes y estadísticas"),
)


class ControladorDashboard:
    """Controla la selección de sección sin depender de widgets."""

    def __init__(self) -> None:
        self._secciones = {seccion.clave: seccion for seccion in SECCIONES}
        self._seccion_actual = self._secciones["inicio"]

    @property
    def seccion_actual(self) -> SeccionDashboard:
        return self._seccion_actual

    @property
    def secciones(self) -> tuple[SeccionDashboard, ...]:
        return SECCIONES

    def seleccionar(self, clave: str) -> SeccionDashboard:
        """Selecciona una sección conocida y devuelve sus metadatos."""
        try:
            self._seccion_actual = self._secciones[clave]
        except KeyError as error:
            raise ValueError(f"Sección de dashboard desconocida: {clave}") from error
        return self._seccion_actual

    def reiniciar(self) -> None:
        """Limpia el estado de navegación al cerrar sesión."""
        self._seccion_actual = self._secciones["inicio"]
