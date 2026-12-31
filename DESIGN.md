---
name: "PosIA"
description: "Sistema visual claro y de bajo ruido para el punto de venta y asistente de PosIA: fondo gris cálido, superficies blancas, bordes finos, acento violeta y tipografía del sistema."
colors:
  primary: "#714b67"
  primary-hover: "#604058"
  primary-active: "#5a3c52"
  primary-soft: "#f3edf1"
  primary-border: "#e0cfd9"
  primary-ring: "rgb(113 75 103 / 22%)"
  on-primary: "#ffffff"
  bg: "#f6f5f4"
  surface: "#ffffff"
  surface-muted: "#f8f9fa"
  surface-active: "#f1f3f5"
  text: "#212529"
  text-soft: "#495057"
  text-muted: "#6c757d"
  border: "#dee2e6"
  border-strong: "#ced4da"
  border-hover: "#adb5bd"
  focus-border: "#b8a5b3"
  danger: "#dc3545"
  danger-text: "#b02a37"
  danger-bg: "#f8d7da"
  danger-border: "#f1aeb5"
  warning-bg: "#fff3cd"
  warning-border: "#ffecb5"
  warning-text: "#664d03"
  star: "#f0ad4e"
  star-strong: "#d39e00"
typography:
  display:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 600
    lineHeight: 1.3
  cart-title:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 600
    lineHeight: 1.3
  cart-item:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.3
  total:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "2.75rem"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-0.02em"
  price:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "2.4375rem"
    fontWeight: 700
    lineHeight: 1.05
    letterSpacing: "-0.02em"
  card-title:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "1.6875rem"
    fontWeight: 600
    lineHeight: 1.2
  title:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 600
    lineHeight: 1.4
  button:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1.2
  ui:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1.4
  badge:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.4
  input:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  caption:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 400
    lineHeight: 1.4
  micro:
    fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Ubuntu, 'Noto Sans', Arial, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  sm: "4px"
  md: "6px"
spacing:
  xs: "4px"
  sm: "6px"
  md: "8px"
  lg: "12px"
  xl: "16px"
  2xl: "24px"
  3xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 12px"
    height: "34px"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "{colors.on-primary}"
  button-primary-active:
    backgroundColor: "{colors.primary-active}"
    textColor: "{colors.on-primary}"
  button-ghost:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 10px"
    height: "34px"
  button-ghost-hover:
    backgroundColor: "{colors.surface-muted}"
    textColor: "{colors.text}"
  button-pay:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 20px"
    height: "52px"
  header-bar:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    height: "56px"
  search-field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    typography: "{typography.input}"
    rounded: "{rounded.md}"
    padding: "4px 8px 4px 10px"
    height: "38px"
  category-tab:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-soft}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 10px"
    height: "34px"
  category-tab-active:
    backgroundColor: "{colors.primary-soft}"
    textColor: "{colors.primary-hover}"
    typography: "{typography.button}"
    rounded: "{rounded.md}"
    padding: "0 10px"
    height: "34px"
  search-badge:
    backgroundColor: "{colors.primary-soft}"
    textColor: "{colors.primary-hover}"
    typography: "{typography.badge}"
    rounded: "{rounded.sm}"
    padding: "2px 8px"
  search-badge-counter:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.badge}"
    rounded: "{rounded.sm}"
    padding: "2px 8px"
  product-card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
    padding: "14px"
  cart-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
  toast:
    backgroundColor: "{colors.primary-soft}"
    textColor: "{colors.primary-hover}"
    typography: "{typography.ui}"
    rounded: "{rounded.md}"
    padding: "10px 14px"
  notice-error:
    backgroundColor: "{colors.danger-bg}"
    textColor: "{colors.danger-text}"
    typography: "{typography.ui}"
    rounded: "{rounded.md}"
    padding: "10px 14px"
  stock-chip-out:
    backgroundColor: "{colors.danger-bg}"
    textColor: "{colors.danger-text}"
    typography: "{typography.badge}"
    rounded: "{rounded.sm}"
    padding: "1px 6px"
  stock-chip-low:
    backgroundColor: "{colors.warning-bg}"
    textColor: "{colors.warning-text}"
    typography: "{typography.badge}"
    rounded: "{rounded.sm}"
    padding: "1px 6px"
  empty-state:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-muted}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "32px 24px"
---

# Design System: PosIA

## Overview

**Creative North Star: "El escritorio liviano"**

PosIA adopta el sistema de Venta Simple como un back office claro y de bajo ruido: la página plana sobre `#f6f5f4`, las superficies blancas limpias, bordes finos de 1px (y 1.5px más oscuro en tarjetas e inputs) y un único acento violeta `#714b67` reservado a acciones, selección y enlaces. La caja se lee de un vistazo: el catálogo en tarjetas blancas con el precio de venta como actor principal, el buscador compacto y el carrito como panel de cobro lateral. El asistente y el chat comparten exactamente el mismo idioma visual, sin un segundo mundo.

El material es exacto y plano. Una sola pila sans del sistema hace toda la conversación, con 14px base, pesos 400–600 y el precio de venta en 700. El dinero usa números tabulares. No hay sombras decorativas, degradados, vidrio, blur, mayúsculas con tracking ni transformaciones en hover: la única sombra del sistema es el halo suave de foco. Cada producto muestra su imagen real opcional o un monograma violeta, sin fondos de color por rubro. El éxito y la confirmación usan la familia violeta suave (`primary-soft`, `primary-border`, `primary-hover`), nunca un color de éxito ajeno al acento; el rojo queda para errores y acciones destructivas, y el ámbar para la estrella de favorito.

**Key Characteristics:**
- Fondo gris cálido `#f6f5f4` con superficies blancas, barra superior blanca de 56px y contenido de ancho completo con márgenes laterales de 24px (16px en móvil).
- Un único acento violeta `#714b67` para botones primarios, enlaces y selección; rojo solo para errores y acciones destructivas; ámbar para favoritos.
- Tipografía del sistema en 14px base, pesos 400–600 salvo el precio de venta en 700; etiquetas en caja normal.
- Bordes de 1px (`#dee2e6` / `#ced4da`) y 1.5px `#adb5bd` en tarjetas e inputs; radios de 4px y 6px; cero sombras decorativas.
- Catálogo en tarjetas blancas de 3 → 2 → 1 columnas por container query, miniatura de 64px con imagen o monograma violeta, nombre de 27px y precio de 39px/700 tabular.
- Panel de carrito blanco de borde 1px y radio 6px, legible a distancia: ítems de 20px, precio unitario de 18px, total tabular de 44px y CTA «Cobrar» violeta de 52px; en móvil se apila con barra fija de resumen ampliada.
- Foco de inputs con borde `#b8a5b3` y halo violeta único; outline violeta de 2px en el resto de los controles.

## Colors

Paleta neutra de oficina con un acento violeta sobrio y estados semánticos estándar.

### Primary

- **Violeta PosIA** (`#714b67`): botones primarios, enlaces, sello de marca, selección de texto, foco y contadores de búsqueda.
- **Violeta Hover** (`#604058`): hover de botones primarios, enlaces y texto sobre violeta suave.
- **Violeta Active** (`#5a3c52`): estado presionado y acciones de contraste dentro de mensajes.
- **Violeta Suave** (`#f3edf1`) y **Borde Violeta** (`#e0cfd9`): fondo y borde de badges de búsqueda, mensajes, estados de éxito («Cobrada»), respuestas del asistente y foco.
- **Halo Violeta** (`rgb(113 75 103 / 22%)`): halo de foco único en campos de búsqueda, áreas de texto y composer.

### Neutral

- **Fondo Oficina** (`#f6f5f4`): fondo general de todas las páginas y `theme-color`.
- **Superficie** (`#ffffff`): barra superior, tarjetas del catálogo, paneles, carrito, hojas y campos.
- **Superficie Suave** (`#f8f9fa`) y **Superficie Activa** (`#f1f3f5`): fondos de apoyo, chips, miniaturas y estados.
- **Tinta** (`#212529`): texto principal, títulos, precios y totales.
- **Tinta Suave** (`#495057`): etiquetas, texto secundario, contadores y metadatos sobre fondos claros.
- **Tinta Apagada** (`#6c757d`): ayudas, placeholders, metadatos y texto deshabilitado.
- **Bordes** (`#dee2e6`), **Borde Fuerte** (`#ced4da`) y **Borde Hover** (`#adb5bd`): separadores, controles y contornos de tarjetas e inputs.
- **Borde Foco** (`#b8a5b3`): borde del campo cuando recibe foco.

### Semantic

- **Rojo de Error** (`#dc3545`): token raíz de error y acciones destructivas; la interfaz aplica sus pasos oscuro, claro y de borde en alertas, chip «Sin stock» y acciones destructivas.
- **Error Texto** (`#b02a37`), **Error Fondo** (`#f8d7da`), **Error Borde** (`#f1aeb5`): texto, fondo y borde de validación, alertas de error, chip «Sin stock» y hover de acciones destructivas.
- **Advertencia Fondo** (`#fff3cd`), **Advertencia Borde** (`#ffecb5`), **Advertencia Texto** (`#664d03`): chip de stock bajo («Quedan N»), avisos y el aviso de JavaScript desactivado.
- **Estrella** (`#f0ad4e`) y **Estrella Fuerte** (`#d39e00`): favorito activo en la tarjeta del catálogo.

### Named Rules

**The Single Focus Ring Rule.** Los campos de búsqueda, áreas de texto y composer nunca muestran dos contornos: se elimina el `outline` y el foco es un único halo suave de 3px (`box-shadow: 0 0 0 3px`) junto al borde `#b8a5b3`. Audit test: ningún campo controlado combina `outline` visible con halo o borde coloreado en foco.

**The Red-for-Errors Rule.** El rojo de error (`#dc3545` y sus pasos `danger-text`, `danger-bg`, `danger-border`) solo aparece en validación, errores, acciones destructivas y el estado «Sin stock». Nunca se usa para precios, «Agregar», «Cobrar», etiquetas ni decoración; ningún otro color asume el rol de éxito o cobro.

**The Violet Confirms Rule.** Las confirmaciones y mensajes de éxito (por ejemplo «Cobrada», el recibo, los toasts y los badges de búsqueda) usan `primary-soft` de fondo, `primary-border` de borde y `primary-hover` de texto, o el acento violeta pleno cuando corresponde a una acción primaria.

## Typography

**Display Font:** pila sans del sistema (`system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Ubuntu, "Noto Sans", Arial, sans-serif`)
**Body Font:** la misma pila sans del sistema
**Label/Mono Font:** ninguna; las etiquetas usan la misma sans en caja normal y las cifras usan figuras tabulares.

**Character:** Una sola voz neutra y legible de sistema operativo, sin fuentes descargadas ni display decorativa. La jerarquía la marcan tamaño, peso y espacio: el precio de venta es el único elemento en peso 700 y el número más grande del catálogo; el resto se mantiene entre 400 y 600.

### Hierarchy

- **Display** (600, 1.125rem/18px, line-height 1.3): títulos de página (Caja, Asistente comercial, Chat), nombre de marca y título del chat vacío.
- **Price** (700, 2.4375rem/39px, line-height 1.05, tracking -0.02em, tabular): precio de venta en las tarjetas del catálogo; único uso de peso 700.
- **Cart Title** (600, 1.5rem/24px, line-height 1.3): título «Carrito» y título del recibo «Venta N°…».
- **Cart Item** (600, 1.25rem/20px, line-height 1.3): nombre del ítem en el carrito, total de línea, título del carrito vacío y total de la barra móvil.
- **Cart and Receipt Total** (600, 2.75rem/44px, line-height 1.05, tracking -0.02em, tabular): total del carrito y total del recibo de venta cobrada.
- **Card Title** (600, 1.6875rem/27px, line-height 1.2): nombre de producto en las tarjetas del catálogo.
- **Title** (600, 0.9375rem/15px, line-height 1.25): títulos de estados vacíos, títulos de paneles y encabezado de respuesta.
- **Body** (400, 0.875rem/14px, line-height 1.5; 1.65 en respuestas y 1.6 en chat): texto base, prosa del asistente y mensajes de IA.
- **Label** (600, 0.8125rem/13px, line-height 1.4): etiquetas de formulario, títulos de respuesta y etiquetas de línea.
- **Button** (500, 0.8125rem/13px, line-height 1.2): botones y acciones.
- **UI** (500, 0.8125rem/13px, line-height 1.4): enlaces de cabecera, botones de texto, acciones destructivas y toasts.
- **Badge** (500, 0.75rem/12px, line-height 1.4): chips de stock, badges de búsqueda, badges de respuesta y chip «Cobrada».
- **Input** (400, 1rem/16px, line-height 1.5): texto dentro de inputs, buscador, textarea del asistente y composer del chat; nunca baja de 16px.
- **Caption** (400, 0.75rem/12px, line-height 1.4): metadatos, ayudas, pistas, notas y texto de apoyo.
- **Micro** (500, 0.6875rem/11px, line-height 1.4): contadores de categoría y chips compactos; el rol de sesión usa el mismo tamaño en peso 400.

### Named Rules

**The System Sans Rule.** Una única pila sans del sistema; no se descarga ninguna fuente, no se usan mayúsculas con tracking decorativo y ningún texto supera el peso 600, salvo el precio de venta de las tarjetas en 700. Las únicas mayúsculas son los monogramas de una letra.

**The Tabular Money Rule.** Todo precio, subtotal, total, cantidad, contador y rango de paginación usa `font-variant-numeric: tabular-nums`; las figuras proporcionales son un bug donde el dinero o las cantidades cambian.

**The Price Is the Loudest Rule.** El precio de venta de la tarjeta es el único elemento en 39px/700; los totales del carrito y del recibo son grandes pero en peso 600, y el resto de la interfaz se mantiene por debajo.

## Layout

- **Contenedor:** ancho completo de la ventana con padding lateral de 24px; en ≤720px pasa a 16px. Sin ancho máximo centrado: en escritorio la barra, la caja, el asistente y el chat ocupan todo el ancho disponible.
- **Barra superior:** 56px de alto en escritorio, blanca, borde inferior de 1px; sello violeta de 30px con radio 4px, wordmark «PosIA» 600 en 1.125rem, navegación de operación (Caja, Asistente, Chat), gestión (Productos, Ventas, Compras, Administración) y sesión. Los enlaces miden 34px (48px en puntero grueso). En ≤720px la barra se apila en una fila de marca y dos filas de enlaces (operación + sesión, gestión), sin drawer ni menú oculto; el wordmark baja a 1rem y se oculta el rol de sesión.
- **Caja:** grilla `minmax(0, 1fr) 33.333%` con gap de 16px y padding vertical 16px/32px: el catálogo ocupa dos tercios y el carrito un tercio de la pantalla en escritorio. El panel de carrito es sticky a 16px, mide `calc(100dvh - 88px)` con mínimo 420px, y sus líneas son la única región que hace scroll: encabezado, total y CTA quedan siempre visibles. En ≤980px la caja se apila en columna con 84px de padding inferior, el panel de carrito deja de ser sticky y una barra fija inferior muestra cantidad, total y «Ver carrito» mientras el carrito no está en pantalla.
- **Catálogo:** sin título de sección visible; el contador de resultados vive en la fila de la etiqueta «Buscador»; riel de categorías que envuelve; resultados en un contenedor de consulta (`container-type: inline-size`). La grilla tiene 3 columnas con gap de 12px, baja a 2 columnas bajo 56rem de ancho de contenedor y a 1 columna bajo 36rem. Cada tarjeta mide al menos 132px de alto, padding 14px, borde 1.5px y radio 6px; miniatura de 64px a la izquierda y contenido a la derecha.
- **Asistente:** grilla de 330px para «Consultas rápidas» más una columna fluida para el composer y la respuesta, con gap de 16px. En ≤980px se apila con el composer y la respuesta primero y las consultas rápidas después.
- **Chat:** el shell de conversación ocupa todo el ancho disponible del contenedor; la página ocupa `100dvh` sin scroll exterior en escritorio y el hilo es la única región con scroll, con el composer fijo al pie. En móvil la barra superior variable deja el resto del alto al chat.
- **Ritmo de espaciado:** 4, 6, 8, 12, 16, 24 y 32px para la estructura; los componentes usan rellenos compactos de 2, 10, 14 y 18px además de los pasos anteriores.

### Named Rules

**The Money Stays in Reach Rule.** En escritorio el encabezado del carrito, el total y el botón «Cobrar» nunca se van con el scroll de las líneas; en móvil la barra fija reemplaza esa función hasta que el panel es visible. Al cobrar o ante un error, si la pantalla es compacta, la vista lleva el foco al panel de carrito.

## Elevation & Depth

Sistema completamente plano. Las superficies se separan con bordes de 1px/1.5px y pasos tonales; no hay sombras decorativas, degradados, vidrio, blur ni `transform` en hover. La única sombra del sistema es el halo de foco sin desplazamiento (`box-shadow: 0 0 0 3px`), que comunica estado activo y no profundidad.

### Shadow Vocabulary

- **Focus Halo** (`box-shadow: 0 0 0 3px rgb(113 75 103 / 22%)`): campo de búsqueda, área de texto o composer enfocado, acompañado de borde `#b8a5b3`.

### Named Rules

**The Quiet Surface Rule.** Las superficies se separan con un borde de 1px o 1.5px según su jerarquía sobre el fondo gris o blanco; no se agregan `box-shadow` decorativas, degradados ni `transform` en hover. La única sombra permitida es el halo de foco.

## Shapes

Esquinas suaves de 4px y 6px: 4px para miniaturas, chips, badges, contadores y focos pequeños; 6px para botones, inputs, áreas de texto, tarjetas y paneles. Los bordes estructurales son de 1px; las tarjetas del catálogo, inputs, steppers, buscador y composer usan 1.5px `#adb5bd`, y el foco agrega un halo suave de 3px sin cambiar el grosor del borde. No hay radios tipo píldora ni valores mayores a 6px; las formas circulares solo existen dentro de pictogramas SVG.

### Named Rules

**The Strong Contour Rule.** Los bordes estructurales son de 1px; las tarjetas y los controles (inputs, stepper, buscador, composer) usan 1.5px en `#adb5bd` para un contorno más firme. Ningún borde supera 1.5px y el error se comunica con color (`danger-*`) + texto, y con icono en alertas. Audit test: no existe `border-width` mayor a 1.5px.

## Components

### Top bar and navigation
Barra superior blanca de 56px con borde inferior de 1px. El sello de PosIA es un cuadrado violeta de 30px con radio 4px y el pictograma blanco de recibo propio del producto, seguido del wordmark «PosIA» en 18px/600. Los enlaces de navegación son violeta, 13px/500, 34px de alto, radio 4px, sin subrayado base; hover con fondo `surface-muted` y subrayado; el activo lleva fondo `primary-soft`, texto `primary-hover` y peso 600. La sesión muestra el nombre y el rol en dos líneas compactas o «Caja 1 / Mostrador» con enlace «Ingresar». En móvil los grupos se acomodan en dos filas visibles sin drawer y el wordmark baja a 16px.

### Buttons
- **Shape:** 34px de alto (38px en el carrito y en el recibo), radio 6px, padding horizontal 10–12px (16px en «Cobrar»), tipografía 13px/500.
- **Primary:** relleno violeta `#714b67`, borde 1px violeta, texto blanco; hover `#604058`, active `#5a3c52`; deshabilitado en `surface-active` con texto apagado. Se usa para Agregar, Cobrar, Consultar, Enviar, Nueva venta y acciones primarias.
- **Secondary / Ghost:** fondo blanco, borde 1px `#ced4da`, texto `#212529`; hover `surface-muted` con borde `#adb5bd`. Botones de texto y enlaces usan violeta o `danger-text` para acciones destructivas como «Vaciar».
- **Focus:** outline violeta de 2px con offset 2px. En puntero grueso los botones de acción y filtros suben a 48px de alto, el envío del chat a 45px y los botones de icono y stepper a 44px.

### Search and filters
- **Search field:** 38px de alto, radio 6px, borde 1.5px `#adb5bd`, fondo blanco, lupa SVG de 16px, texto de input de 16px con caret violeta y etiqueta visible «Buscador» de 12px/500 junto al contador de resultados en la misma fila. Foco único: borde `#b8a5b3` + halo violeta de 3px. El botón de limpiar es un cuadrado de 28px con radio 4px que aparece solo con texto; no hay keycap visible en el campo.
- **Badges de búsqueda:** chips de fondo `primary-soft`, borde `primary-border`, texto `primary-hover`, radio 4px, 12px/500; el contador `+N` invierte a violeta pleno con texto blanco y cifras tabulares. Se muestran dentro del campo, hasta 3 recientes más el contador.
- **Category tabs:** 34px de alto, fondo blanco, borde 1px `#ced4da`, radio 6px, texto 13px/500 `text-soft`; hover `surface-muted`. La activa usa `primary-soft`, borde `primary-border` y texto `primary-hover` 600. El contador es un chip gris de 4px de radio con cifras tabulares (nunca una píldora).

### Product cards
Tarjeta blanca con borde 1.5px `#adb5bd`, radio 6px, padding 14px, min-height 132px. A la izquierda, miniatura de 64px con radio 4px y borde 1px: imagen real del producto con `object-fit: cover` o monograma violeta en `surface-muted`. A la derecha: nombre en 27px/600 con `overflow-wrap: anywhere`, fila de metadatos en 12px con categoría a la izquierda y stock a la derecha, y precio en 39px/700 tabular. Las acciones de 34px (botón «Agregar» primario o stepper de cantidad con borde 1.5px) ocupan todo el ancho interior de la tarjeta, por debajo de la miniatura y el contenido. La estrella de favorito es un botón de 34px en la esquina superior derecha, radio 4px: contorno gris en reposo, relleno ámbar `#f0ad4e` con trazo `#d39e00` cuando está activo. Stock bajo usa chip `warning-*` («Quedan N»); sin stock usa chip `danger-*` («Sin stock»). Hover y foco de la tarjeta cambian el borde a violeta, sin sombra ni transformación. En puntero grueso, estrella, stepper y botón suben a 44–48px.

### Cart and checkout panel (signature)
Panel blanco de borde 1px `#dee2e6` y radio 6px, sticky en escritorio con encabezado «Carrito» (24px/600), icono de 22px, contador de 15px/600 y acción destructiva «Vaciar» de 16px. Cada línea tiene miniatura de 64px con radio 4px (imagen real o letra violeta), nombre 20px/600 en hasta tres líneas, precio unitario 18px/500 `text-soft` tabular, stepper de 48px de alto con botones de 44×44px y cantidad de 18px/600, total de línea 20px/600 tabular y botón de quitar de 40px que vira a `danger-*` en hover. El bloque de cobro queda fijo al pie: etiqueta «Total» de 16px/600 y cantidad de artículos de 14px a la izquierda, total de 44px/600 tabular a la derecha, y botón «Cobrar» violeta de 52px de alto y 18px/600 a ancho completo. Estado vacío con ilustración de recibo de 96px en gris, título 20px, copy 16px `text-soft` y ayuda de teclado ampliada. Error de cobro en alerta `danger-bg` / `danger-border` / `danger-text` de 15px con icono de 20px. Al cobrar, el panel se convierte en el recibo: marca cuadrada de 56px en `primary-soft` con borde `primary-border` y radio 6px, chip «Cobrada» de 15px en el mismo tratamiento, «Venta N°…» en 24px/600, total en 44px/600 tabular, líneas vendidas en 16px, botón «Nueva venta» violeta de 52px y enlace violeta «Ver en administración» de 16px. En móvil el panel se apila debajo del catálogo y una barra fija blanca de 64px de alto con borde `primary-border` y radio 6px muestra icono de 22px, contador de 15px, total de 20px/600 y «Ver carrito» de 15px/600; desaparece cuando el panel está a la vista o cuando se muestra el recibo. Los toasts de carrito usan texto de 15px y acción «Deshacer» de 15px con objetivo táctil de 44px en puntero grueso.

**The Cart at Reach Rule.** El carrito se lee a 1–1,5 m del monitor o con vista reducida: ítems y totales de línea de 20px, precio unitario de 18px, total de 44px, CTA de 52px y controles de cantidad de 44px con stepper de 48px; los estados vacío, error y recibo usan la misma escala ampliada y mayor contraste (`text-soft`) para textos secundarios.

### Assistant
Paneles blancos de borde 1px `#dee2e6` y radio 6px. «Consultas rápidas» es un panel lateral de 330px con filas separadas por hairlines, iconos de 28px en tiles `surface-muted` con radio 4px, títulos 13px/600 y preguntas 12px apagadas; cierra con la nota de solo lectura. El composer es un panel con etiqueta «Tu consulta» en 13px/600 en caja normal, textarea de 16px con borde 1.5px `#adb5bd`, radio 6px, mínimo 112px de alto y foco único de borde + halo; al pie, contador de caracteres tabular y botón «Consultar» violeta de 34px. La respuesta se muestra en panel blanco con encabezado separado por hairline, título 15px/600, badge «Datos del POS» en `primary-soft`/`primary-border`/`primary-hover` y botón «Copiar» secundario; la pregunta repetida va en una caja neutra `surface-muted` con borde 1px y radio 6px, y la respuesta en prosa de 14px con líneas de 72ch máximo. El estado vacío es un panel blanco con borde 1px y texto apagado; los errores usan la alerta `danger-*`.

### Chat
Shell blanco de borde 1px y radio 6px, ancho completo disponible, llenando el alto disponible. Cabecera con «Conversación» 13px/600 y badge «Datos del POS» en violeta suave. El hilo tiene turnos con separación de 16px: el mensaje del usuario va alineado a la derecha con fondo violeta pleno, texto blanco, radio 6px y 13px/1.5; la respuesta de IA lleva avatar de 26px en `primary-soft` con borde `primary-border` y radio 4px, y burbuja `surface-muted` con borde 1px, radio 6px y texto 14px/1.6. Títulos, listas, citas (caja con borde completo, sin barra lateral) y tablas (contenedor `.msg-table-scroll` de borde 1px, radio 4px, scroll horizontal y cifras tabulares) siguen la misma paleta. El chat vacío muestra marca de 44px en `primary-soft`, título 18px/600, explicación 13px apagada y chips de sugerencia secundarios de 34px. El composer es una fila de 38px con borde 1.5px `#adb5bd`, radio 6px, textarea de 16px sin borde ni outline propio, foco único borde + halo y botón «Enviar» violeta integrado a la derecha; debajo van las pistas en 12px. El indicador de escritura son tres cuadrados violetas de 6px con animación de opacidad, sin círculos. Los errores se muestran como aviso `danger-*` dentro del composer.

### Feedback and motion
Los toasts son barras fijas al pie con fondo `primary-soft`, borde `primary-border`, texto `primary-hover`, radio 6px y acción «Deshacer» subrayada; no llevan sombra. Las transiciones de color y borde duran 120ms ease-in-out; el toast aparece en 140ms; una línea nueva del carrito destella con un lavado `primary-soft` de 600ms; el indicador de escritura respira cada 1.2s. Con `prefers-reduced-motion: reduce` todas las animaciones y transiciones se reducen a 0.01ms y el indicador de escritura queda estático. Ningún hover usa transformaciones.

## Do's and Don'ts

### Do:

- **Do** usar el fondo `#f6f5f4`, superficies blancas, bordes de 1px para la estructura y 1.5px `#adb5bd` en tarjetas, inputs, steppers y composer.
- **Do** reservar el violeta `#714b67` para acciones primarias, enlaces, selección y foco; el rojo `#dc3545` solo para errores y acciones destructivas; el ámbar `#f0ad4e` / `#d39e00` solo para la estrella de favorito.
- **Do** usar `primary-soft` / `primary-border` / `primary-hover` para estados de éxito, confirmaciones, mensajes y badges; nunca introducir un color de éxito o cobro ajeno al acento.
- **Do** usar una sola tipografía del sistema en 14px base con pesos 400–600 (precio de venta en 700) y etiquetas en caja normal.
- **Do** mantener radios de 4px en chips, miniaturas, badges y contadores y de 6px en botones, inputs, tarjetas y paneles.
- **Do** usar un único halo suave de foco junto al borde coloreado en inputs y `outline` violeta de 2px en botones y enlaces, sin contornos dobles.
- **Do** mantener el catálogo en tarjetas de 3 → 2 → 1 columnas por container query, con miniatura de 64px, nombre de 27px y precio de venta de 39px/700 tabular como actor principal.
- **Do** mostrar la imagen real opcional del producto o un monograma violeta, sin fondos de color por rubro ni pictogramas decorativos.
- **Do** mantener el total y el CTA «Cobrar» siempre visibles en escritorio y la barra fija equivalente en móvil; en pantallas compactas llevar la vista al carrito al mostrar un recibo o un error.
- **Do** subir los objetivos táctiles a 44–48px en puntero grueso y respetar `prefers-reduced-motion`.
- **Do** formatear los pesos como `$ 4.500` y usar cifras tabulares en todo dinero, cantidad y contador.

### Don't:

- **Don't** envolver la aplicación en marcos flotantes ni sombras decorativas; la página es plana sobre `#f6f5f4` con barra superior blanca de 56px.
- **Don't** usar un color de éxito o cobro ajeno al acento violeta, ni rojos para precios, favoritos, botones de agregar o decoración.
- **Don't** usar bordes mayores a 1.5px, contornos dobles en campos, píldoras, controles circulares ni radios mayores a 6px.
- **Don't** agregar `box-shadow` decorativas, degradados, glass, backdrop blur ni `transform` en hover; solo existe el halo de foco.
- **Don't** descargar fuentes, usar una tercera tipografía, mayúsculas con tracking decorativo ni superar el peso 600 salvo el precio de venta en 700.
- **Don't** agregar fotos de banco, clientes, mesas, turnos, medios de pago, descuentos, impuestos, tickets impresos ni métricas inventadas; el catálogo y las ventas reales son el único contenido.
- **Don't** agregar fondos de color por rubro ni pictogramas decorativos en tarjetas, carrito o paneles.
- **Don't** reemplazar el logo propio de PosIA por el de Venta Simple; el sello conserva el dibujo de recibo de PosIA en violeta.
