# TiendaMass Python

Aplicación de escritorio para la migración de TiendaMass. El login y el
dashboard con navegación están implementados; los módulos de negocio aún no se
han migrado.

## Responsabilidades

- `main.py`: punto de entrada, sin lógica de negocio.
- `modelo/entidades/`: entidades del dominio (clientes, productos, ventas,
  facturas y pedidos).
- `modelo/estructuras/`: nodos y estructuras académicas propias: listas
  enlazadas, pilas, colas y árbol binario.
- `controlador/`: coordinación de casos de uso y validaciones; no contiene
  widgets ni acceso directo a la interfaz.
- `algoritmos/`: búsqueda y ordenamiento reutilizables.
- `util/`: rutas independientes del directorio actual y persistencia TXT en
  UTF-8.
- `vista/`: aplicación CustomTkinter, pantallas y componentes visuales. La
  interfaz prevista incluye acceso, dashboard, clientes, productos/categorías,
  pedidos, punto de venta, historial y reportes.
- `recursos/`: datos y recursos de la aplicación. La documentación de formatos
  y compatibilidad está en `recursos/README.md`.

Las estructuras enlazadas no se reemplazarán por colecciones nativas cuando
ello suprima su propósito académico. Los arreglos auxiliares podrán usarse
únicamente donde los algoritmos existentes los requieren.

## Campo adicional de `productos.txt`

El archivo Java actual contiene cinco valores por producto. El código leído
permite determinar que los cuatro primeros son ID, nombre, precio y categoría:
`Producto` solo declara esos cuatro atributos; `ListaProductos` consume esas
cuatro posiciones y no procesa la quinta, mientras `ArbolCategorias` solo
carga líneas con exactamente cuatro campos. El último valor del TXT es
numérico en los registros revisados, pero el código Java no lo nombra, modela
ni consulta. Por tanto, no se puede afirmar que represente stock ni asignarle
otra semántica todavía.

La migración conservará el formato original y no descartará ni reinterpretará
ese valor hasta acordar su tratamiento. Los detalles observados están
documentados en `recursos/README.md`.

## Requisitos y ejecución

Se requiere Python 3.12 o posterior, CustomTkinter y Pillow. Desde esta carpeta,
en Windows:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
python main.py
```

También se instalará el comando `tiendamass` al instalar el proyecto. Las
rutas de datos se resolverán respecto a la ubicación del proyecto, no al
directorio de trabajo desde el que se inicie.

El acceso se valida contra `recursos/usuarios.txt` desde el controlador. El
dashboard ofrece Inicio, Clientes, Productos, Pedidos, Ventas, Historial y
Reportes. Las secciones de negocio muestran «Módulo en desarrollo» hasta que
se migren sus operaciones; no se presentan registros ni estadísticas ficticias.
Cerrar sesión limpia el usuario y el estado de navegación y vuelve al login.
