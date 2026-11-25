"""
Punto de entrada principal del sistema Minimarket TiendaMass (Python 3.12+).

Modos de ejecución:
  python main.py             -> Inicia la interfaz gráfica completa (Tkinter)
  python main.py --consola   -> Inicia el menú interactivo por consola
"""

import sys
from src.tiendamass.algoritmos.busqueda import Busqueda
from src.tiendamass.algoritmos.ordenamiento import Ordenamiento
from src.tiendamass.modelo.arbol_categorias import ArbolCategorias
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.modelo.producto import Producto


def ejecutar_consola() -> None:
    """Interfaz por consola descrita en el alcance del sistema TiendaMass."""
    inventario = ListaProductos(cargar_inicial=True)
    arbol = ArbolCategorias()
    arbol.cargar_desde_archivo("src/recursos/productos.txt")

    while True:
        print("\n=== MINIMARKET TIENDA MASS (CONSOLA PYTHON) ===")
        print("1. Mostrar inventario completo")
        print("2. Agregar producto")
        print("3. Buscar producto por ID (Búsqueda Binaria)")
        print("4. Buscar producto por Nombre (Búsqueda Secuencial)")
        print("5. Ordenar productos por Precio (Bubble Sort / MergeSort)")
        print("6. Ordenar productos por Nombre (QuickSort)")
        print("7. Eliminar producto por ID")
        print("0. Salir")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            print(
                "\nID   | Nombre           | Precio    | Categoría   | Stock\n"
                "-----+------------------+-----------+-------------+------"
            )
            inventario.mostrar_productos()
        elif opcion == "2":
            try:
                id_p = int(input("ID: ").strip())
                nom = input("Nombre: ").strip()
                pre = float(input("Precio: ").strip())
                cat = input("Categoría: ").strip()
                stk = int(input("Stock: ").strip() or "0")
                nuevo = Producto(id_p, nom, pre, cat, stk)
                inventario.agregar_producto(nuevo)
                arbol.insertar_producto(nuevo)
                arbol.guardar_todos_los_productos_en_archivo("src/recursos/productos.txt")
                print("Producto registrado correctamente.")
            except ValueError:
                print("Datos inválidos.")
        elif opcion == "3":
            try:
                id_b = int(input("ID a buscar: ").strip())
                arr = inventario.obtener_todos()
                Ordenamiento.quicksort_por_id(arr)
                res = Busqueda.busqueda_binaria(arr, id_b)
                print(f"Resultado: {res}" if res else "Producto no encontrado.")
            except ValueError:
                print("ID inválido.")
        elif opcion == "4":
            nom_b = input("Nombre a buscar: ").strip()
            res = Busqueda.busqueda_secuencial(inventario.obtener_todos(), nom_b)
            print(f"Resultado: {res}" if res else "Producto no encontrado.")
        elif opcion == "5":
            ordenados = Ordenamiento.mergesort_por_precio(inventario.obtener_todos())
            for p in ordenados:
                print(p)
        elif opcion == "6":
            arr = inventario.obtener_todos()
            Ordenamiento.quicksort_por_nombre(arr)
            for p in arr:
                print(p)
        elif opcion == "7":
            try:
                id_e = int(input("ID a eliminar: ").strip())
                prod = inventario.buscar_producto_por_id(id_e)
                if prod and inventario.eliminar_producto_por_id(id_e):
                    arbol.eliminar_producto_por_id(id_e, prod.categoria)
                    inventario.guardar_en_archivo("src/recursos/productos.txt")
                    print("Producto eliminado.")
                else:
                    print("ID no encontrado.")
            except ValueError:
                print("ID inválido.")
        elif opcion == "0":
            print("Cerrando sistema TiendaMass...")
            break
        else:
            print("Opción no válida.")


def main() -> None:
    if "--consola" in sys.argv:
        ejecutar_consola()
        return

    from src.tiendamass.vista.ventana_login import VentanaLogin

    app = VentanaLogin()
    app.mainloop()


if __name__ == "__main__":
    main()
