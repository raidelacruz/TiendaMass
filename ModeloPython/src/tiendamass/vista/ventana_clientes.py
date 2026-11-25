import tkinter as tk
from tkinter import messagebox, ttk
from src.tiendamass.modelo.cliente import Cliente
from src.tiendamass.modelo.lista_clientes import ListaClientes
from src.tiendamass.vista.estilos import (
    AZUL_MASS,
    BLANCO,
    FONDO_FORMULARIO,
    centrar_ventana,
    crear_encabezado,
    estilizar_boton_mass,
)


class VentanaClientes(tk.Toplevel):
    """Ventana gráfica para gestionar clientes (CRUD, búsqueda sin tildes y ordenamiento)."""

    def __init__(self, master: tk.Misc, lista_clientes: ListaClientes) -> None:
        super().__init__(master)
        self.lista = lista_clientes
        self.title("Gestión de Clientes - TiendaMass")
        centrar_ventana(self, 920, 620)
        self.configure(bg=BLANCO)

        crear_encabezado(self, "Registro de Clientes", alto=95)

        panel_central = tk.Frame(self, bg=BLANCO, padx=35, pady=10)
        panel_central.pack(fill=tk.X)

        panel_form = tk.LabelFrame(
            panel_central,
            text="Datos del Cliente",
            bg=FONDO_FORMULARIO,
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10,
        )
        panel_form.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))

        self.txt_id = self._crear_campo(panel_form, "ID:", 0)
        self.txt_nombre = self._crear_campo(panel_form, "Nombre:", 1)
        self.txt_ap_paterno = self._crear_campo(panel_form, "Apellido Paterno:", 2)
        self.txt_ap_materno = self._crear_campo(panel_form, "Apellido Materno:", 3)

        panel_botones = tk.LabelFrame(
            panel_central,
            text="Opciones",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10,
        )
        panel_botones.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        acciones = [
            ("Agregar", self.agregar_cliente),
            ("Buscar por ID", self.buscar_cliente),
            ("Buscar por Nombre", self.buscar_por_nombre),
            ("Eliminar", self.eliminar_cliente),
            ("Mostrar Todos", self.mostrar_clientes),
            ("Ordenar por Nombre", self.ordenar_por_nombre),
        ]
        for idx, (texto, comando) in enumerate(acciones):
            fila, col = divmod(idx, 3)
            btn = tk.Button(
                panel_botones,
                text=texto,
                font=("Segoe UI", 10, "bold"),
                width=17,
                height=2,
                command=comando,
            )
            estilizar_boton_mass(btn)
            btn.grid(row=fila, column=col, padx=6, pady=8, sticky="nsew")
        for c in range(3):
            panel_botones.columnconfigure(c, weight=1)

        # Contador visible de clientes registrados
        barra_conteo = tk.Frame(self, bg=BLANCO, padx=35)
        barra_conteo.pack(fill=tk.X, pady=(0, 4))
        self.lbl_total = tk.Label(
            barra_conteo,
            text="",
            font=("Segoe UI", 10, "bold"),
            fg=AZUL_MASS,
            bg=BLANCO,
        )
        self.lbl_total.pack(side=tk.LEFT)

        panel_tabla = tk.LabelFrame(
            self,
            text="Lista de Clientes Registrados (clic en una fila para seleccionar)",
            bg=BLANCO,
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=6,
        )
        panel_tabla.pack(fill=tk.BOTH, expand=True, padx=35, pady=(0, 15))

        columnas = ("id", "nombre", "ap_paterno", "ap_materno")
        self.tabla = ttk.Treeview(
            panel_tabla, columns=columnas, show="headings", height=11
        )
        encabezados = {
            "id": ("ID", 90),
            "nombre": ("Nombre", 220),
            "ap_paterno": ("Ap. Paterno", 220),
            "ap_materno": ("Ap. Materno", 220),
        }
        for clave, (texto, ancho) in encabezados.items():
            self.tabla.heading(clave, text=texto)
            self.tabla.column(
                clave, width=ancho, anchor=tk.CENTER if clave == "id" else tk.W
            )

        scroll = ttk.Scrollbar(panel_tabla, orient=tk.VERTICAL, command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar_fila)
        self._poblar_tabla(self.lista.obtener_todos())

    def _crear_campo(self, padre: tk.Widget, etiqueta: str, fila: int) -> tk.Entry:
        tk.Label(
            padre, text=etiqueta, bg=FONDO_FORMULARIO, font=("Segoe UI", 10)
        ).grid(row=fila, column=0, sticky="w", pady=4, padx=(0, 8))
        entrada = tk.Entry(padre, font=("Segoe UI", 10), width=26)
        entrada.grid(row=fila, column=1, sticky="ew", pady=4)
        padre.columnconfigure(1, weight=1)
        return entrada

    def _al_seleccionar_fila(self, _evento: object) -> None:
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        if len(valores) == 4:
            self._limpiar_campos()
            self.txt_id.insert(0, str(valores[0]))
            self.txt_nombre.insert(0, str(valores[1]))
            self.txt_ap_paterno.insert(0, str(valores[2]))
            self.txt_ap_materno.insert(0, str(valores[3]))

    def _poblar_tabla(self, clientes: list[Cliente]) -> None:
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        for cli in clientes:
            self.tabla.insert(
                "", tk.END, values=(cli.id, cli.nombre, cli.ap_paterno, cli.ap_materno)
            )
        self.lbl_total.configure(
            text=f"Mostrando {len(clientes)} de {self.lista.contar_clientes()} clientes registrados"
        )

    def _limpiar_campos(self) -> None:
        for campo in (
            self.txt_id,
            self.txt_nombre,
            self.txt_ap_paterno,
            self.txt_ap_materno,
        ):
            campo.delete(0, tk.END)

    def agregar_cliente(self) -> None:
        try:
            id_cli = int(self.txt_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "ID inválido.", parent=self)
            return

        if id_cli <= 0:
            messagebox.showerror("Error", "El ID debe ser un número positivo.", parent=self)
            return

        nombre = self.txt_nombre.get().strip()
        ap_pat = self.txt_ap_paterno.get().strip()
        ap_mat = self.txt_ap_materno.get().strip()

        if not nombre or not ap_pat or not ap_mat:
            messagebox.showwarning("Aviso", "Completa todos los campos.", parent=self)
            return

        nuevo = Cliente(id_cli, nombre, ap_pat, ap_mat)
        if self.lista.agregar_cliente(nuevo):
            self.lista.guardar_en_archivo("src/recursos/clientes.txt")
            self._limpiar_campos()
            self._poblar_tabla(self.lista.obtener_todos())
            messagebox.showinfo("Éxito", "Cliente agregado correctamente.", parent=self)
        else:
            messagebox.showwarning("Duplicado", "Ya existe un cliente con ese ID.", parent=self)

    def buscar_cliente(self) -> None:
        try:
            id_cli = int(self.txt_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "ID inválido.", parent=self)
            return

        encontrado = self.lista.buscar_cliente_por_id(id_cli)
        if encontrado is not None:
            self._poblar_tabla([encontrado])
        else:
            self._poblar_tabla([])
            messagebox.showinfo("Búsqueda", "Cliente no encontrado.", parent=self)

    def buscar_por_nombre(self) -> None:
        texto = self.txt_nombre.get().strip()
        if not texto:
            messagebox.showwarning(
                "Aviso", "Ingresa un nombre o apellido para buscar.", parent=self
            )
            return
        coincidencias = self.lista.buscar_por_nombre(texto)
        self._poblar_tabla(coincidencias)
        if not coincidencias:
            messagebox.showinfo("Búsqueda", "No se encontraron coincidencias.", parent=self)

    def eliminar_cliente(self) -> None:
        try:
            id_cli = int(self.txt_id.get().strip())
        except ValueError:
            messagebox.showerror("Error", "ID inválido.", parent=self)
            return

        if self.lista.eliminar_cliente_por_id(id_cli):
            self.lista.guardar_en_archivo("src/recursos/clientes.txt")
            self._limpiar_campos()
            self._poblar_tabla(self.lista.obtener_todos())
            messagebox.showinfo("Éxito", "Cliente eliminado correctamente.", parent=self)
        else:
            messagebox.showinfo("Aviso", "No se encontró el cliente.", parent=self)

    def mostrar_clientes(self) -> None:
        self._poblar_tabla(self.lista.obtener_todos())

    def ordenar_por_nombre(self) -> None:
        self._poblar_tabla(self.lista.obtener_clientes_ordenados_por_nombre())
