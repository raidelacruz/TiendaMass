class PilaVentas:

    def __init__(self):
        self.ventas = []

    def esta_vacia(self):
        return len(self.ventas) == 0

    def apilar(self, venta):
        self.ventas.append(venta)

    def desapilar(self):

        if self.esta_vacia():
            return None

        return self.ventas.pop()

    def ver_ultima_venta(self):

        if self.esta_vacia():
            return None

        return self.ventas[-1]

    def total_vendido(self):

        total = 0

        for venta in self.ventas:
            total += venta.get_total()

        return total

    def contar_ventas(self):
        return len(self.ventas)

    def mostrar_historial(self):

        texto = ""

        for venta in reversed(self.ventas):
            texto += str(venta)
            texto += "\n---------------------------\n"

        return texto