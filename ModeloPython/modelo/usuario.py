class Usuario:

    def __init__(self, nombre, clave):
        self.nombre = nombre
        self.clave = clave

    def get_nombre(self):
        return self.nombre

    def get_clave(self):
        return self.clave

    def validar(self, nombre, clave):
        return self.nombre == nombre and self.clave == clave

    def to_csv(self):
        return f"{self.nombre},{self.clave}"