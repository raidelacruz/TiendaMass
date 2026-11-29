"""Filtrado, validación y stock temporal para la vista de demostración."""

from decimal import Decimal, InvalidOperation


FilaProductoDemo = tuple[str, str, Decimal, str, int]

CATEGORIAS_DEMO = (
    "Abarrotes",
    "Bebidas",
    "Cuidado personal",
    "Limpieza",
)

FILAS_PRODUCTOS_DEMO: tuple[FilaProductoDemo, ...] = (
    ("DEMO-P001", "Arroz extra 1 kg", Decimal("4.50"), "Abarrotes", 18),
    ("DEMO-P002", "Aceite vegetal 900 ml", Decimal("8.90"), "Abarrotes", 0),
    ("DEMO-P003", "Agua sin gas 625 ml", Decimal("1.20"), "Bebidas", 32),
    ("DEMO-P004", "Jabón de tocador", Decimal("3.40"), "Cuidado personal", 7),
    ("DEMO-P005", "Detergente 800 g", Decimal("6.80"), "Limpieza", 0),
)


class ControladorProductosDemo:
    """Provee datos y operaciones temporales, sin modelo ni persistencia."""

    def __init__(
        self,
        filas: tuple[FilaProductoDemo, ...] = FILAS_PRODUCTOS_DEMO,
    ) -> None:
        self._filas = filas

    @property
    def filas(self) -> tuple[FilaProductoDemo, ...]:
        return self._filas

    @property
    def categorias(self) -> tuple[str, ...]:
        return CATEGORIAS_DEMO

    def buscar(
        self,
        consulta: str,
        categoria: str = "",
    ) -> tuple[FilaProductoDemo, ...]:
        """Filtra las filas por ID/nombre y, opcionalmente, categoría."""
        consulta = consulta.strip().casefold()
        return tuple(
            fila
            for fila in self._filas
            if (not consulta or consulta in fila[0].casefold() or consulta in fila[1].casefold())
            and (not categoria or fila[3] == categoria)
        )

    @staticmethod
    def validar_formulario(valores: tuple[str, ...]) -> str | None:
        """Devuelve el primer error, o ``None`` cuando los campos son válidos."""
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

    def ajustar_stock(
        self,
        product_id: str,
        cantidad: int,
        *,
        aumentar: bool,
    ) -> str | None:
        """Ajusta únicamente el stock en memoria de una fila de demostración."""
        if type(cantidad) is not int or cantidad <= 0:
            return "Ingresa una cantidad entera mayor que cero."
        for index, fila in enumerate(self._filas):
            if fila[0] != product_id:
                continue
            if not aumentar and cantidad > fila[4]:
                return "La cantidad no puede superar el stock disponible."
            nuevo_stock = fila[4] + cantidad if aumentar else fila[4] - cantidad
            self._filas = (
                self._filas[:index]
                + ((fila[0], fila[1], fila[2], fila[3], nuevo_stock),)
                + self._filas[index + 1 :]
            )
            return None
        raise KeyError(f"Producto de demostración no encontrado: {product_id}")
