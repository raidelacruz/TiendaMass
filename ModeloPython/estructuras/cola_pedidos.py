class ColaPedidos:

    def __init__(self):
        self.pedidos = []

    def esta_vacia(self):
        return len(self.pedidos) == 0

    def contar_pedidos(self):
        return len(self.pedidos)

    def encolar(self, factura):
        self.pedidos.append(factura)

    def desencolar(self):

        if self.esta_vacia():
            return None

        return self.pedidos.pop(0)

    def mostrar_pedidos(self):

        for pedido in self.pedidos:
            print(pedido)