class Producto:

    def __init__(self, id, nombre, precio, categoria):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.categoria = categoria

    def set_id(self, id):
        self.id = id

    def set_nombre(self, nombre):
        self.nombre = nombre

    def set_precio(self, precio):
        self.precio = precio

    def set_categoria(self, categoria):
        self.categoria = categoria

    def get_id(self):
        return self.id

    def get_nombre(self):
        return self.nombre

    def get_precio(self):
        return self.precio

    def get_categoria(self):
        return self.categoria

    def to_csv(self):
        return f"{self.id},{self.nombre},{self.precio},{self.categoria}"

    def __str__(self):
        return f"{self.id:<4} | {self.nombre:<14} | S/ {self.precio:.2f} | {self.categoria}"