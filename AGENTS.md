# AGENTS.md

## Contexto

PosIA (también DatIA) es un punto de venta de mostrador para almacenes de barrio en Argentina. Lo usan cajeros y cajeras, y dueños o encargados, para registrar ventas contra el catálogo y el stock reales, administrar productos, ventas y compras, y consultar información comercial con un asistente.

## Stack

- Aplicación web Django 6.1 con patrón Model View Template (MVT) y plantillas del lado del servidor con Django Template Language (DTL).
- Vistas basadas en clases (CBVs).
- HTML, CSS y JavaScript; sin build de frontend.
- Base de datos SQLite local (`db.sqlite3`).
- Zona horaria America/Argentina/Buenos_Aires; importes en pesos argentinos.

## Decisiones de producto

- Favorito es global del producto y se marca con una estrella clickeable desde el detalle o la vista de productos, en administración y en la caja.
- Cada producto tiene una imagen opcional, cargable desde su detalle y visible en administración y en la caja.
- La última actualización del producto cambia con cada modificación y se muestra solo en administración.
- Los productos se listan en una ListView paginada de hasta 30 por página, con navegación 1-30, 31-60, etc.
- Las ventas se registran sin forma de pago.
