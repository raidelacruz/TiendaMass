class Venta:

    def __init__(self, cliente, fecha):
        self.cliente = cliente
        self.fecha = fecha
        self.productos_vendidos = []
        self.total = 0

    def agregar_producto(self, producto, cantidad):
        self.productos_vendidos.append((producto, cantidad))
        self.total += producto.get_precio() * cantidad

    def get_cliente(self):
        return self.cliente

    def set_cliente(self, cliente):
        self.cliente = cliente

    def get_fecha(self):
        return self.fecha

    def set_fecha(self, fecha):
        self.fecha = fecha

    def get_total(self):
        return self.total

    def get_productos_vendidos(self):
        return self.productos_vendidos

    def __str__(self):
        texto = ""
        texto += f"Cliente: {self.cliente}\n"
        texto += f"Fecha: {self.fecha}\n"
        texto += "Productos:\n"

        for producto, cantidad in self.productos_vendidos:
            texto += f"{producto.get_nombre()} x {cantidad}\n"

        texto += f"Total: S/ {self.total}\n"
        texto += "-" * 50 + "\n"

        return texto