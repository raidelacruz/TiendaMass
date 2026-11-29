class ArchivoUtil:

    @staticmethod
    def leer_archivo(ruta):

        lineas = []

        try:
            with open(ruta, "r", encoding="utf-8") as archivo:

                for linea in archivo:
                    lineas.append(linea.strip())

        except Exception:
            print(f"Error al leer archivo: {ruta}")

        return lineas

    @staticmethod
    def escribir_archivo(ruta, lineas):

        try:
            with open(ruta, "w", encoding="utf-8") as archivo:

                for linea in lineas:
                    archivo.write(linea + "\n")

        except Exception as e:
            print(f"Error al escribir archivo: {ruta}")
            print(e)