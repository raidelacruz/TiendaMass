class NodoProducto:

    def __init__(self, producto):
        self.producto = producto
        self.siguiente = None

    def get_producto(self):
        return self.producto

    def set_producto(self, producto):
        self.producto = producto

    def get_siguiente(self):
        return self.siguiente

    def set_siguiente(self, siguiente):
        self.siguiente = siguiente