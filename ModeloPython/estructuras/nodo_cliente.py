class NodoCliente:

    def __init__(self, cliente):
        self.cliente = cliente
        self.siguiente = None

    def get_cliente(self):
        return self.cliente

    def set_cliente(self, cliente):
        self.cliente = cliente

    def get_siguiente(self):
        return self.siguiente

    def set_siguiente(self, siguiente):
        self.siguiente = siguiente