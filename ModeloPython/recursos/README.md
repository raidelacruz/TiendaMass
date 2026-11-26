# Recursos y compatibilidad de datos

Los archivos originales permanecen intactos en
`../../modelojava/src/recursos/`. En la Etapa 2 se copiaron aquí los cinco TXT
y `logo_tiendamass.png` sin normalizar ni modificar su contenido. La aplicación
resolverá estos recursos desde este directorio mediante `util/rutas.py`; la
persistencia futura leerá/escribirá texto con UTF-8, sin depender del
directorio de trabajo.

Formatos observados en el origen:

- `usuarios.txt`: usuario y clave separados por coma.
- `clientes.txt`: ID, nombre y dos apellidos.
- `productos.txt`: ID, nombre, precio, categoría y un quinto valor numérico.
- `pedidos.txt`: bloques delimitados por `PEDIDO` y `FIN`, con cliente, fecha
  y líneas de producto/cantidad.
- `ventas.txt`: está vacío en el repositorio. El código Java incluye tanto un
  formato por bloques `VENTA`/`FIN` como una escritura de texto de presentación.
- `logo_tiendamass.png`: imagen de marca original.

En `productos.txt`, Java solo define y consume ID, nombre, precio y categoría.
El quinto campo no tiene nombre ni tratamiento en el modelo, así que su
significado no está establecido. Se conservará tal como está hasta resolverlo;
no se interpretará como stock ni se eliminará en la migración.
