class Producto:
    """Representa un artículo del inventario disponible en TiendaMass."""

    def __init__(
        self,
        id: int,
        nombre: str,
        precio: float,
        categoria: str,
        stock: int = 0,
    ) -> None:
        self.id = int(id)
        self.nombre = nombre.strip()
        self.precio = float(precio)
        self.categoria = categoria.strip()
        self.stock = int(stock)

    def descripcion_producto(self) -> str:
        return (
            f"ID: {self.id:<4} NOMBRE: {self.nombre:<18} "
            f"PRECIO: S/ {self.precio:<6.2f} CATEGORIA: {self.categoria:<12} STOCK: {self.stock}"
        )

    def formato_tabla(self) -> str:
        return f"{self.id:<4} | {self.nombre:<16} | S/ {self.precio:<6.2f} | {self.categoria:<11} | {self.stock}"

    def __str__(self) -> str:
        return self.formato_tabla()

    def to_csv(self) -> str:
        return f"{self.id},{self.nombre},{self.precio},{self.categoria},{self.stock}"
