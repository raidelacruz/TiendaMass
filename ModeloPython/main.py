from modelo.cliente import Cliente
from modelo.producto import Producto
from estructuras.lista_clientes import ListaClientes
from estructuras.lista_productos import ListaProductos


def main():
    print("=== PRUEBAS DE CLIENTES ===")
    lista_clientes = ListaClientes()

    # 1. Agregar clientes
    lista_clientes.agregar_cliente(Cliente("C001", "Juan", "Perez", "Gomez"))
    lista_clientes.agregar_cliente(Cliente("C002", "Maria", "Lopez", "Diaz"))
    lista_clientes.agregar_cliente(Cliente("C003", "Carlos", "Ruiz", "Torres"))

    print(f"Total clientes registrados: {lista_clientes.contar_clientes()}")
    lista_clientes.mostrar_clientes()

    # 2. Buscar cliente por ID
    buscado = lista_clientes.buscar_cliente_por_id("C002")
    print(f"\nCliente buscado (C002): {buscado}")

    # 3. Guardar y cargar clientes desde archivo TXT
    ruta_clientes = "clientes.txt"
    lista_clientes.guardar_en_archivo(ruta_clientes)

    clientes_cargados = ListaClientes()
    clientes_cargados.cargar_desde_archivo(ruta_clientes)
    print("\nClientes cargados desde clientes.txt:")
    clientes_cargados.mostrar_clientes()

    # 4. Eliminar cliente por ID
    lista_clientes.eliminar_cliente_por_id("C001")
    print(f"\nClientes tras eliminar C001 (Total: {lista_clientes.contar_clientes()}):")
    lista_clientes.mostrar_clientes()

    print("\n" + "=" * 40)
    print("=== PRUEBAS DE PRODUCTOS ===")
    lista_productos = ListaProductos()

    # 1. Agregar productos
    lista_productos.agregar_producto(Producto("P001", "Arroz Costeño", 4.50, "Abarrotes"))
    lista_productos.agregar_producto(Producto("P002", "Leche Gloria", 3.80, "Lacteos"))
    lista_productos.agregar_producto(Producto("P003", "Aceite Primor", 8.90, "Abarrotes"))

    print(f"Total productos registrados: {lista_productos.contar_productos()}")
    lista_productos.mostrar_productos()

    # 2. Buscar producto por ID
    prod_buscado = lista_productos.buscar_producto_por_id("P002")
    print(f"\nProducto buscado (P002): {prod_buscado}")

    # 3. Guardar y cargar productos desde archivo TXT
    ruta_productos = "productos.txt"
    lista_productos.guardar_en_archivo(ruta_productos)

    productos_cargados = ListaProductos()
    productos_cargados.cargar_desde_archivo(ruta_productos)
    print("\nProductos cargados desde productos.txt:")
    productos_cargados.mostrar_productos()

    # 4. Eliminar producto por ID
    lista_productos.eliminar_producto_por_id("P003")
    print(f"\nProductos tras eliminar P003 (Total: {lista_productos.contar_productos()}):")
    lista_productos.mostrar_productos()


if __name__ == "__main__":
    main()