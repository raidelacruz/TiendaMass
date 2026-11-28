class Cliente:

    def __init__(self, id, nombre, ap_paterno, ap_materno):
        self.id = id
        self.nombre = nombre
        self.ap_paterno = ap_paterno
        self.ap_materno = ap_materno

    def get_id(self):
        return self.id

    def get_nombre(self):
        return self.nombre

    def get_ap_paterno(self):
        return self.ap_paterno

    def get_ap_materno(self):
        return self.ap_materno

    def get_nombre_completo(self):
        return f"{self.nombre} {self.ap_paterno} {self.ap_materno}"

    def to_csv(self):
        return f"{self.id},{self.nombre},{self.ap_paterno},{self.ap_materno}"

    def __str__(self):
        return f"{self.id} - {self.nombre} - {self.ap_paterno} - {self.ap_materno}"