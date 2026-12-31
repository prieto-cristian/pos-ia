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

- Favorito es global del producto y se marca con una estrella clickeable en la vista de productos de la caja; en administración no se muestra.
- Cada producto tiene una imagen opcional, cargable desde su detalle y visible en administración y en la caja.
- La última actualización del producto cambia con cada modificación y se muestra solo en administración.
- Los productos se listan en una ListView paginada de hasta 30 por página, con navegación 1-30, 31-60, etc.
- Buscador de la caja (`/ventas/pos/`): un solo campo sobre productos activos; el nombre filtra en vivo y el código de barras coincide solo completo (un texto de solo dígitos también busca por nombre y ambos conviven). Enter —del lector o del teclado— confirma la búsqueda sin recargar, la acumula y deja el campo vacío; si hay código exacto o un único resultado por nombre, además lo agrega al carrito y mantiene el foco en el buscador.
- Las búsquedas confirmadas se acumulan en una sola lista ordenada: primero los encontrados por código exacto (el último arriba y un escaneado nunca baja) y después los de nombre (el último arriba; dentro de cada búsqueda, la palabra exacta primero). Un producto reencontrado no se duplica: sube dentro de su zona. La búsqueda en curso se ve en vivo.
- Las búsquedas confirmadas se muestran como badges dentro del buscador, incluidas las que no tuvieron coincidencias; una repetida no se duplica y pasa a ser la más reciente. Con más de 3 se ven las 3 más recientes y un contador `+N`; los badges no alteran el orden. Backspace con el campo vacío elimina resultados acumulados, badges y contador y vuelve al listado por defecto. Con resultados acumulados, una búsqueda sin coincidencias no muestra aviso.
- La búsqueda de la caja se combina con la categoría activa y también se pagina de a 30; mientras hay búsqueda o resultados acumulados se oculta el listado por defecto y la paginación conserva `q` y categoría.
- Las ventas se registran sin forma de pago.
