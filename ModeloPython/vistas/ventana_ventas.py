import tkinter as tk
from tkinter import messagebox
from modelos.entidades import Venta
from vistas.componentes import preparar_ventana, encabezado, boton

class VentanaVentas(tk.Toplevel):
    def __init__(self,parent,datos):
        super().__init__(parent); self.datos=datos; self.venta_actual=None
        preparar_ventana(self,"Registro de Ventas","850x600"); encabezado(self,"Registro de Ventas")
        form=tk.LabelFrame(self,text="Datos de la venta",padx=10,pady=10); form.pack(fill="x",padx=14,pady=10)
        self.cliente=self.campo(form,"Cliente",0); self.categoria=self.campo(form,"Categoría",1)
        self.id_producto=self.campo(form,"ID producto",2); self.cantidad=self.campo(form,"Cantidad",3)
        acciones=tk.Frame(self); acciones.pack(fill="x",padx=12)
        boton(acciones,"Agregar producto",self.agregar_producto).pack(side="left",padx=4)
        boton(acciones,"Registrar venta",self.registrar).pack(side="left",padx=4)
        boton(acciones,"Ver historial",self.ver_historial).pack(side="left",padx=4)
        boton(acciones,"Últimas ventas",self.ultimas).pack(side="left",padx=4)
        self.salida=tk.Text(self,height=18,font=("Consolas",10)); self.salida.pack(fill="both",expand=True,padx=14,pady=10)

    def campo(self,parent,texto,fila):
        tk.Label(parent,text=texto).grid(row=fila//2,column=(fila%2)*2,padx=5,pady=5,sticky="w")
        e=tk.Entry(parent,width=25); e.grid(row=fila//2,column=(fila%2)*2+1,padx=5,pady=5); return e

    def agregar_producto(self):
        try:
            cliente=self.cliente.get().strip(); categoria=self.categoria.get().strip()
            ident=int(self.id_producto.get()); cantidad=int(self.cantidad.get())
            if not cliente or not categoria: raise ValueError("Completa cliente y categoría.")
            if cantidad<=0: raise ValueError("La cantidad debe ser mayor que cero.")
            producto=next((p for p in self.datos.arbol.productos() if p.id==ident and p.categoria.lower()==categoria.lower()),None)
            if not producto: raise ValueError("Producto no encontrado en esa categoría.")
            if producto.stock < cantidad: raise ValueError(f"Stock insuficiente. Disponible: {producto.stock}.")
            if self.venta_actual is None: self.venta_actual=Venta(cliente)
            elif self.venta_actual.cliente.lower()!=cliente.lower(): raise ValueError("Todos los productos de una venta deben pertenecer al mismo cliente.")
            self.venta_actual.agregar_producto(producto,cantidad)
            self.salida.insert("end",f"Agregado: {producto.nombre} x{cantidad} - S/ {producto.precio*cantidad:.2f}\n")
            self.salida.see("end")
        except ValueError as e: messagebox.showerror("Venta",str(e))

    def registrar(self):
        if not self.venta_actual or not self.venta_actual.items:
            messagebox.showwarning("Venta","No hay productos en la venta actual."); return
        for item in self.venta_actual.items: item.producto.stock -= item.cantidad
        self.datos.ventas.append(self.venta_actual); self.datos.historial.apilar(self.venta_actual)
        self.datos.guardar_productos(); self.datos.guardar_ventas()
        self.salida.insert("end",f"\nVENTA REGISTRADA\nCliente: {self.venta_actual.cliente}\nFecha: {self.venta_actual.fecha}\nTotal: S/ {self.venta_actual.total:.2f}\n")
        self.venta_actual=None
        for e in (self.cliente,self.categoria,self.id_producto,self.cantidad): e.delete(0,"end")

    def ver_historial(self):
        self.salida.delete("1.0","end")
        if not self.datos.ventas: self.salida.insert("end","No hay ventas registradas."); return
        for i,v in enumerate(self.datos.ventas,1):
            self.salida.insert("end",f"Venta #{i} | {v.cliente} | {v.fecha} | S/ {v.total:.2f}\n")
            for item in v.items: self.salida.insert("end",f"  {item.producto.nombre} x{item.cantidad} = S/ {item.subtotal:.2f}\n")

    def ultimas(self):
        self.salida.delete("1.0","end")
        for v in self.datos.historial.cima_a_base():
            self.salida.insert("end",f"{v.fecha} - {v.cliente} - S/ {v.total:.2f}\n")
