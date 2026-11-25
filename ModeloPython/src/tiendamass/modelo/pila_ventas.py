from src.tiendamass.modelo.venta import Venta


class PilaVentas:
    """
    Pila LIFO de ventas registradas (historial reciente).
    Sustituye NodoVenta y los arreglos fijos String[100] / String[200] de Java por:
    - list[Venta] dinámica para comportamiento LIFO en O(1)
    - dict[str, int] nativo de Python para cálculo de frecuencias en O(n) sin tope de tamaño
    """

    def __init__(self) -> None:
        self._ventas: list[Venta] = []

    def esta_vacia(self) -> bool:
        return len(self._ventas) == 0

    def apilar(self, venta: Venta) -> None:
        self._ventas.append(venta)

    def desapilar(self) -> Venta | None:
        if self.esta_vacia():
            return None
        return self._ventas.pop()

    def ver_ultima_venta(self) -> Venta | None:
        return self._ventas[-1] if self._ventas else None

    def obtener_ventas_lifo(self) -> list[Venta]:
        """Retorna las ventas desde la más reciente hasta la más antigua (orden de cima a base)."""
        return list(reversed(self._ventas))

    def contar_ventas(self) -> int:
        return len(self._ventas)

    def cliente_mas_frecuente(self) -> str:
        if self.esta_vacia():
            return "Ninguno"
        conteo: dict[str, int] = {}
        for venta in reversed(self._ventas):
            conteo[venta.cliente] = conteo.get(venta.cliente, 0) + 1
        return max(conteo, key=lambda k: conteo[k])

    def producto_mas_vendido(self) -> str:
        if self.esta_vacia():
            return "Ninguno"
        cantidades: dict[str, int] = {}
        for venta in reversed(self._ventas):
            for item in venta.productos_vendidos:
                nombre = item.producto.nombre
                cantidades[nombre] = cantidades.get(nombre, 0) + item.cantidad
        if not cantidades:
            return "Ninguno"
        return max(cantidades, key=lambda k: cantidades[k])

    def total_vendido(self) -> float:
        return sum(v.total for v in self._ventas)

    def mostrar_historial(self) -> str:
        bloques = [f"{venta}\n---------------------------\n" for venta in reversed(self._ventas)]
        return "".join(bloques)
