class Pedido:

    def __init__(self, cliente, producto, cantidad, estado):
        self.cliente = cliente
        self.producto = producto
        self.cantidad = cantidad
        self.estado = estado

    def get_cliente(self):
        return self.cliente

    def get_producto(self):
        return self.producto

    def get_cantidad(self):
        return self.cantidad

    def get_estado(self):
        return self.estado

    def set_cliente(self, cliente):
        self.cliente = cliente

    def set_producto(self, producto):
        self.producto = producto

    def set_cantidad(self, cantidad):
        self.cantidad = cantidad

    def set_estado(self, estado):
        self.estado = estado