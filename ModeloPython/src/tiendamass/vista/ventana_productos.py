import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from src.tiendamass.algoritmos.busqueda import Busqueda
from src.tiendamass.algoritmos.ordenamiento import Ordenamiento
from src.tiendamass.modelo.arbol_categorias import ArbolCategorias
from src.tiendamass.modelo.lista_productos import ListaProductos
from src.tiendamass.modelo.pila_producto import PilaProducto
from src.tiendamass.modelo.producto import Producto
from src.tiendamass.vista.estilos import (
    AZUL_MASS,
    BLANCO,
    FONDO_FORMULARIO,
    FONDO_RESULTADOS,
    centrar_ventana,
    crear_encabezado,
    estilizar_boton_mass,
)


class VentanaProductos(tk.Toplevel):
    """
    Ventana gráfica para gestionar productos por categoría usando ArbolCategorias (BST),
    arreglos dinámicos para ordenamiento/búsqueda binaria y PilaProducto para restaurar.
    Previene IDs duplicados y normaliza categorías sin distinguir tildes ni mayúsculas.
    """

    CABECERA_TABLA = (
        "ID   | Nombre           | Precio    | Categoría   | Stock\n"
        "-----+------------------+-----------+-------------+------\n"
    )

    def __init__(
        self,
        master: tk.Misc,
        arbol_categorias: ArbolCategorias,
        lista_productos: ListaProductos,
        pila_eliminados: PilaProducto | None = None,
    ) -> None:
        super().__init__(master)
        self.arbol = arbol_categorias
        self.lista_productos = lista_productos
        self.pila_eliminados = pila_eliminados or PilaProducto()

        self.title("Gestión de Productos por Categoría - TiendaMass")
        centrar_ventana(self, 920, 620)
        self.configure(bg=BLANCO)

        crear_encabezado(self, "Gestión de Productos", alto=100)

        panel_central = tk.Frame(self, bg=BLANCO, padx=35, pady=10)
        panel_central.pack(fill=tk.X)

        panel_form = tk.LabelFrame(
            panel_central,
            text="Datos del Producto",
            bg=FONDO_FORMULARIO,
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=8,
        )
        panel_form.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))

        self.txt_id = self._crear_campo(panel_form, "ID:", 0)
        self.txt_nombre = self._crear_campo(panel_form, "Nombre:", 1)
        self.txt_precio = self._crear_campo(panel_form, "Precio (S/):", 2)

        tk.Label(
            panel_form, text="Categoría:", bg=FONDO_FORMULARIO, font=("Segoe UI", 10)
        ).grid(row=3, column=0, sticky="w", pady=3, padx=(0, 8))
        self.cmb_categoria = ttk.Combobox(
            panel_form,
            font=("Segoe UI", 10),
            values=self.arbol.obtener_categorias_in_orden(),
        )
        self.cmb_categoria.grid(row=3, column=1, sticky="ew", pady=3)

        self.txt_stock = self._crear_campo(panel_form, "Stock:", 4)

        panel_botones = tk.LabelFrame(
            panel_central,
            text="Opciones",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=8,
        )
        panel_botones.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        botones = [
            ("Agregar", self.agregar_producto),
            ("Eliminar", self.eliminar_producto),
            ("Buscar Categoría", self.buscar_categoria),
            ("Mostrar Todo", self.mostrar_categorias),
            ("Ordenar por Precio", self.ordenar_por_precio),
            ("Ordenar por Nombre", self.ordenar_por_nombre),
            ("Buscar ID (Binaria)", self.buscar_id_binaria),
            ("Restaurar Eliminado", self.restaurar_ultimo_eliminado),
        ]
        for idx, (texto, cmd) in enumerate(botones):
            fila, col = divmod(idx, 2)
            btn = tk.Button(
                panel_botones,
                text=texto,
                font=("Segoe UI", 9, "bold"),
                width=19,
                height=2,
                command=cmd,
            )
            estilizar_boton_mass(btn)
            btn.grid(row=fila, column=col, padx=5, pady=4, sticky="nsew")
        for c in range(2):
            panel_botones.columnconfigure(c, weight=1)

        panel_res = tk.LabelFrame(
            self,
            text="Resultados",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=6,
        )
        panel_res.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 14))

        self.area_salida = ScrolledText(
            panel_res,
            font=("Consolas", 10),
            bg=FONDO_RESULTADOS,
            padx=10,
            pady=10,
            state=tk.DISABLED,
        )
        self.area_salida.pack(fill=tk.BOTH, expand=True)

        self.mostrar_categorias()

    def _crear_campo(self, padre: tk.Widget, etiqueta: str, fila: int) -> tk.Entry:
        tk.Label(
            padre, text=etiqueta, bg=FONDO_FORMULARIO, font=("Segoe UI", 10)
        ).grid(row=fila, column=0, sticky="w", pady=3, padx=(0, 8))
        entrada = tk.Entry(padre, font=("Segoe UI", 10), width=24)
        entrada.grid(row=fila, column=1, sticky="ew", pady=3)
        padre.columnconfigure(1, weight=1)
        return entrada

    def _escribir_salida(self, texto: str) -> None:
        self.area_salida.configure(state=tk.NORMAL)
        self.area_salida.delete("1.0", tk.END)
        self.area_salida.insert(tk.END, texto)
        self.area_salida.configure(state=tk.DISABLED)

    def _limpiar_campos(self) -> None:
        for campo in (self.txt_id, self.txt_nombre, self.txt_precio, self.txt_stock):
            campo.delete(0, tk.END)
        self.cmb_categoria.set("")

    def _sincronizar_persistencia(self) -> None:
        self.arbol.guardar_todos_los_productos_en_archivo("src/recursos/productos.txt")
        self.lista_productos.cargar_desde_archivo("src/recursos/productos.txt")
        self.cmb_categoria.configure(values=self.arbol.obtener_categorias_in_orden())

    def agregar_producto(self) -> None:
        try:
            id_prod = int(self.txt_id.get().strip())
            nombre = self.txt_nombre.get().strip()
            precio = float(self.txt_precio.get().strip())
            categoria = self.cmb_categoria.get().strip()
            stock_txt = self.txt_stock.get().strip()
            stock = int(stock_txt) if stock_txt else 0
        except ValueError:
            self._escribir_salida(
                "Error al agregar producto. Verifica que ID, Precio y Stock sean numéricos."
            )
            return

        if id_prod <= 0 or not nombre or not categoria or precio < 0 or stock < 0:
            self._escribir_salida(
                "Completa todos los campos con valores positivos válidos antes de agregar."
            )
            return

        existente = self.arbol.buscar_producto_por_id_global(id_prod)
        if existente is not None:
            messagebox.showwarning(
                "ID Duplicado",
                f"Ya existe un producto con el ID {id_prod}: '{existente.nombre}' "
                f"(Categoría: {existente.categoria}).\nUsa un ID diferente.",
                parent=self,
            )
            self._escribir_salida(
                f"No se pudo agregar: el ID {id_prod} ya pertenece a:\n\n"
                f"{self.CABECERA_TABLA}{existente}\n"
            )
            return

        nuevo = Producto(id_prod, nombre, precio, categoria, stock)
        self.arbol.insertar_producto(nuevo)
        self._sincronizar_persistencia()
        self._limpiar_campos()
        self._escribir_salida(
            f"Producto agregado correctamente a la categoría '{nuevo.categoria}':\n\n"
            f"{self.CABECERA_TABLA}{nuevo}\n"
        )

    def eliminar_producto(self) -> None:
        try:
            id_prod = int(self.txt_id.get().strip())
        except ValueError:
            self._escribir_salida("Error al eliminar producto. Ingresa un ID numérico válido.")
            return

        categoria = self.cmb_categoria.get().strip()
        objetivo = self.arbol.buscar_producto_por_id_global(id_prod)
        if objetivo is None:
            self._escribir_salida(f"No se encontró ningún producto con ID {id_prod}.")
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar el producto '{objetivo.nombre}' (ID {id_prod}) de la categoría '{objetivo.categoria}'?",
            parent=self,
        )
        if not confirmar:
            self._escribir_salida("Eliminación cancelada.")
            return

        eliminado = (
            self.arbol.eliminar_producto_por_id(id_prod, categoria)
            if categoria
            else self.arbol.eliminar_producto_por_id_global(id_prod)
        )
        if eliminado is None:
            eliminado = self.arbol.eliminar_producto_por_id_global(id_prod)

        if eliminado is not None:
            self.pila_eliminados.apilar(eliminado)
            self._sincronizar_persistencia()
            self._limpiar_campos()
            self._escribir_salida(
                f"Producto eliminado correctamente de '{eliminado.categoria}' "
                f"(guardado en PilaProducto para poder restaurar):\n\n"
                f"{self.CABECERA_TABLA}{eliminado}\n"
            )
        else:
            self._escribir_salida("No se encontró el producto especificado.")

    def restaurar_ultimo_eliminado(self) -> None:
        restaurado = self.pila_eliminados.desapilar()
        if restaurado is None:
            self._escribir_salida("La pila de productos eliminados está vacía.")
            return
        self.arbol.insertar_producto(restaurado, permitir_reemplazo=True)
        self._sincronizar_persistencia()
        self._escribir_salida(
            f"Producto restaurado desde la pila LIFO:\n\n{self.CABECERA_TABLA}{restaurado}\n"
        )

    def _pedir_tipo_recorrido(self, categoria: str) -> str | None:
        dialogo = tk.Toplevel(self)
        dialogo.title("Seleccionar recorrido")
        centrar_ventana(dialogo, 380, 150)
        dialogo.configure(bg=BLANCO)
        dialogo.transient(self)
        dialogo.grab_set()

        eleccion: dict[str, str | None] = {"valor": None}
        tk.Label(
            dialogo,
            text=f"¿Qué tipo de recorrido deseas para '{categoria}'?",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            wraplength=340,
        ).pack(pady=(18, 12))

        fila = tk.Frame(dialogo, bg=BLANCO)
        fila.pack(pady=6)
        for opcion in ("InOrden", "PreOrden", "PostOrden"):
            btn = tk.Button(
                fila,
                text=opcion,
                width=10,
                font=("Segoe UI", 9, "bold"),
                command=lambda op=opcion: (
                    eleccion.__setitem__("valor", op),
                    dialogo.destroy(),
                ),
            )
            estilizar_boton_mass(btn, fg=AZUL_MASS)
            btn.pack(side=tk.LEFT, padx=6)

        self.wait_window(dialogo)
        return eleccion["valor"]

    def buscar_categoria(self) -> None:
        categoria = self.cmb_categoria.get().strip()
        if not categoria:
            self._escribir_salida("Selecciona o ingresa una categoría para realizar la búsqueda.")
            return

        recorrido = self._pedir_tipo_recorrido(categoria)
        if recorrido is None:
            return

        nodo = self.arbol.buscar_categoria(categoria)
        if nodo is None or nodo.productos.esta_vacia():
            self._escribir_salida(
                f"La categoría '{categoria}' no existe o no tiene productos registrados."
            )
            return

        if recorrido == "PreOrden":
            productos = nodo.productos.obtener_productos_pre_orden()
        elif recorrido == "PostOrden":
            productos = nodo.productos.obtener_productos_post_orden()
        else:
            productos = nodo.productos.obtener_productos_in_orden()

        cuerpo = "".join(f"{p}\n" for p in productos)
        self._escribir_salida(
            f"Productos en la categoría '{nodo.categoria}' ({recorrido}):\n"
            f"{self.CABECERA_TABLA}{cuerpo}"
        )

    def mostrar_categorias(self) -> None:
        productos = self.arbol.obtener_todos_in_orden()
        cuerpo = "".join(f"{p}\n" for p in productos)
        self._escribir_salida(
            f"Listado completo de categorías y productos registrados ({len(productos)} ítems):\n"
            f"{self.CABECERA_TABLA}{cuerpo}"
        )

    def ordenar_por_precio(self) -> None:
        categoria = self.cmb_categoria.get().strip()
        if categoria:
            nodo = self.arbol.buscar_categoria(categoria)
            if nodo is None or nodo.productos.esta_vacia():
                self._escribir_salida(
                    f"La categoría '{categoria}' no existe o no tiene productos."
                )
                return
            productos = nodo.productos.obtener_productos_ordenados_por_precio()
            titulo = f"Productos ordenados por precio (Bubble Sort) en '{nodo.categoria}':\n"
        else:
            productos = self.arbol.obtener_todos_in_orden()
            Ordenamiento.burbuja_por_precio(productos)
            titulo = "Todos los productos ordenados por precio (Bubble Sort ascendente):\n"

        cuerpo = "".join(f"{p}\n" for p in productos)
        self._escribir_salida(f"{titulo}{self.CABECERA_TABLA}{cuerpo}")

    def ordenar_por_nombre(self) -> None:
        categoria = self.cmb_categoria.get().strip()
        if categoria:
            nodo = self.arbol.buscar_categoria(categoria)
            if nodo is None or nodo.productos.esta_vacia():
                self._escribir_salida(
                    f"La categoría '{categoria}' no existe o no tiene productos."
                )
                return
            productos = nodo.productos.obtener_productos_ordenados_por_nombre()
            titulo = f"Productos ordenados por nombre (QuickSort) en '{nodo.categoria}':\n"
        else:
            productos = self.arbol.obtener_todos_in_orden()
            Ordenamiento.quicksort_por_nombre(productos)
            titulo = "Todos los productos ordenados alfabéticamente (QuickSort):\n"

        cuerpo = "".join(f"{p}\n" for p in productos)
        self._escribir_salida(f"{titulo}{self.CABECERA_TABLA}{cuerpo}")

    def buscar_id_binaria(self) -> None:
        try:
            id_buscado = int(self.txt_id.get().strip())
        except ValueError:
            self._escribir_salida("Ingresa un ID numérico válido para ejecutar Búsqueda Binaria.")
            return

        arreglo = self.arbol.obtener_todos_in_orden()
        Ordenamiento.quicksort_por_id(arreglo)
        encontrado = Busqueda.busqueda_binaria(arreglo, id_buscado)
        if encontrado is not None:
            self._escribir_salida(
                f"Resultado de Búsqueda Binaria O(log n) para ID {id_buscado}:\n\n"
                f"{self.CABECERA_TABLA}{encontrado}\n"
            )
        else:
            self._escribir_salida(f"No se encontró ningún producto con ID {id_buscado}.")
