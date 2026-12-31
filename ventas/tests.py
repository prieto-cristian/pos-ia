import html as html_module
import json
import re
import shutil
import tempfile
from datetime import datetime, timedelta, timezone as datetime_timezone
from decimal import Decimal
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image as PilImage

from productos.models import Categoria, Producto, Proveedor
from ventas.templatetags.formato import pesos

from .models import DetalleVenta, Venta


def _json_script(response, element_id):
    html = response.content.decode()
    patron = (
        rf'<script id="{element_id}" type="application/json">(.*?)</script>'
    )
    coincidencia = re.search(patron, html, re.S)
    return json.loads(coincidencia.group(1)) if coincidencia else None


def catalogo_enviado(response):
    return _json_script(response, "pos-catalogo")


def items_iniciales(response):
    return _json_script(response, "pos-initial-items")


def items_enviados(response):
    html = response.content.decode()
    coincidencia = re.search(
        r'id="items-input"\s+value="([^"]*)"', html, re.S
    )
    if not coincidencia:
        return None
    return json.loads(html_module.unescape(coincidencia.group(1)))


def tarjeta_de_producto(response, producto):
    html = response.content.decode()
    patron = (
        rf'<article[^>]*data-product-id="{producto.pk}"[\s\S]*?</article>'
    )
    coincidencia = re.search(patron, html)
    return coincidencia.group(0) if coincidencia else ""


class CajaBaseTests(TestCase):
    def setUp(self):
        self.proveedor = Proveedor.objects.create(
            razon_social="Distribuidora SA",
            cuit="30-12345678-9",
        )
        self.almacen = Categoria.objects.create(nombre="Almacén")
        self.bebidas = Categoria.objects.create(nombre="Bebidas")
        self.yerba = Producto.objects.create(
            nombre="Yerba mate",
            stock=10,
            stock_minimo=2,
            precio_venta=Decimal("1500.00"),
            costo=Decimal("1000.00"),
            codigo_barras="7791234567890",
            proveedor=self.proveedor,
        )
        self.yerba.categorias.add(self.almacen)
        self.cafe = Producto.objects.create(
            nombre="Café molido",
            stock=8,
            stock_minimo=2,
            precio_venta=Decimal("2500.00"),
            costo=Decimal("1800.00"),
            codigo_barras="7791234567891",
            proveedor=self.proveedor,
        )
        self.cafe.categorias.add(self.bebidas)

    def datos_de_venta(self, items):
        return {"items": json.dumps(items)}


class RaizTests(TestCase):
    def test_la_raiz_lleva_a_la_caja(self):
        response = self.client.get("/")

        self.assertRedirects(response, reverse("pos"))


class FormatoPesosTests(TestCase):
    def test_formatea_miles_y_centavos_en_pesos(self):
        self.assertEqual(pesos(Decimal("10540")), "$ 10.540")
        self.assertEqual(pesos(Decimal("10540.50")), "$ 10.540,50")
        self.assertEqual(pesos(Decimal("0")), "$ 0")
        self.assertEqual(pesos(Decimal("-1234.50")), "-$ 1.234,50")


class CajaTests(CajaBaseTests):
    def test_caja_no_ofrece_medios_de_pago_ni_pago_dividido(self):
        response = self.client.get(reverse("pos"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="busqueda"')
        self.assertContains(response, 'id="items-input"')
        self.assertEqual(items_enviados(response), [])
        self.assertEqual(items_iniciales(response), [])
        self.assertContains(response, "Carrito vacío")
        self.assertContains(response, 'id="form-pago"')
        self.assertContains(response, 'id="pay-btn"')
        self.assertNotContains(response, "data-method=")
        self.assertNotContains(response, 'id="payment-note"')
        self.assertNotContains(response, 'id="payment-inputs"')
        self.assertNotContains(response, "payment-methods")

    def test_caja_incluye_el_catalogo_activo_y_excluye_inactivos(self):
        inactivo = Producto.objects.create(
            nombre="Producto discontinuado",
            stock=5,
            precio_venta=Decimal("800.00"),
            costo=Decimal("500.00"),
            codigo_barras="7790000000001",
            proveedor=self.proveedor,
            activo=False,
        )

        response = self.client.get(reverse("pos"))
        catalogo = catalogo_enviado(response)

        self.assertEqual(
            {producto["nombre"] for producto in catalogo},
            {"Yerba mate", "Café molido"},
        )
        yerba = next(
            producto
            for producto in catalogo
            if producto["id"] == self.yerba.pk
        )
        self.assertEqual(yerba["precio"], "1500.00")
        self.assertEqual(yerba["stock"], 10)
        self.assertEqual(yerba["categoria_slug"], "almacen")
        self.assertEqual(yerba["codigo"], self.yerba.codigo_barras)

        html = response.content.decode()
        self.assertIn(f'data-product-id="{self.yerba.pk}"', html)
        self.assertIn(f'data-product-id="{self.cafe.pk}"', html)
        self.assertNotIn(f'data-product-id="{inactivo.pk}"', html)
        self.assertNotIn("Producto discontinuado", html)

    def test_caja_muestra_conteo_por_categoria_y_total(self):
        response = self.client.get(reverse("pos"))
        html = response.content.decode()

        self.assertContains(response, 'data-cat="almacen"')
        self.assertContains(response, 'data-cat="bebidas"')
        self.assertRegex(
            html,
            r'data-cat="almacen"[\s\S]*?<span class="tab-count">1</span>',
        )
        self.assertRegex(
            html,
            r'data-cat="bebidas"[\s\S]*?<span class="tab-count">1</span>',
        )
        self.assertContains(response, ">2</span>")
        self.assertContains(response, "Activá JavaScript")

    def test_caja_muestra_el_precio_y_la_etiqueta_de_cada_producto(self):
        response = self.client.get(reverse("pos"))

        self.assertContains(response, pesos(self.yerba.precio_venta))
        self.assertContains(response, pesos(self.cafe.precio_venta))
        self.assertContains(
            response,
            f'aria-label="Agregar {self.yerba.nombre} al carrito"',
        )
        self.assertContains(response, 'title="Stock disponible: 10 unidades"')

    def test_caja_incluye_la_barra_compacta_de_carrito(self):
        response = self.client.get(reverse("pos"))

        self.assertContains(response, 'id="mobile-cart-bar"')
        self.assertContains(response, 'href="#carrito"')
        self.assertContains(response, 'id="carrito"')

    def test_caja_no_muestra_la_ultima_actualizacion(self):
        momento = datetime(
            2026,
            1,
            2,
            1,
            30,
            tzinfo=datetime_timezone.utc,
        )
        Producto.objects.filter(pk=self.yerba.pk).update(
            fecha_modificacion=momento
        )

        response = self.client.get(reverse("pos"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Última actualización")
        self.assertNotContains(response, "fecha_modificacion")
        self.assertNotContains(response, "1 Enero 2026 22:30")
        for producto in catalogo_enviado(response):
            self.assertNotIn("fecha_modificacion", producto)


class BuscadorCajaTests(TestCase):
    def setUp(self):
        self.proveedor = Proveedor.objects.create(
            razon_social="Distribuidora SA",
            cuit="30-12345678-9",
        )
        self.almacen = Categoria.objects.create(nombre="Almacén")
        self.bebidas = Categoria.objects.create(nombre="Bebidas")

    def crear_producto(self, nombre, codigo=None, categoria=None, **extra):
        datos = {
            "nombre": nombre,
            "stock": 5,
            "precio_venta": Decimal("100.00"),
            "costo": Decimal("50.00"),
            "proveedor": self.proveedor,
            "codigo_barras": codigo,
        }
        datos.update(extra)
        producto = Producto.objects.create(**datos)
        if categoria:
            producto.categorias.add(categoria)
        return producto

    def ids(self, response):
        return re.findall(
            r'<article[^>]*data-product-id="(\d+)"',
            response.content.decode(),
        )

    def test_buscador_usa_formulario_get_con_q_autofocus_y_badges(self):
        response = self.client.get(reverse("pos"))
        html = response.content.decode()

        self.assertContains(response, 'id="search-form"')
        self.assertContains(response, 'name="q"')
        self.assertContains(response, "autofocus")
        self.assertContains(response, 'id="badges"')
        self.assertContains(response, 'aria-label="Búsquedas acumuladas"')
        self.assertRegex(
            html,
            r'<input[^>]*id="busqueda"[^>]*name="q"',
        )

    def test_buscar_por_nombre_ignora_mayusculas_y_acentos(self):
        self.crear_producto("Café en grano 500 g")
        self.crear_producto("Té negro 100 g")

        response = self.client.get(reverse("pos"), {"q": "CAFE"})

        self.assertContains(response, "Café en grano 500 g")
        self.assertNotContains(response, "Té negro 100 g")

    def test_buscar_por_nombre_solo_incluye_activos(self):
        self.crear_producto("Café en grano 500 g")
        self.crear_producto("Café molido 250 g", activo=False)

        response = self.client.get(reverse("pos"), {"q": "cafe"})

        self.assertContains(response, "Café en grano 500 g")
        self.assertNotContains(response, "Café molido 250 g")

    def test_buscar_oculta_el_listado_por_defecto(self):
        self.crear_producto("Café en grano 500 g")
        self.crear_producto("Té negro 100 g")

        response = self.client.get(reverse("pos"), {"q": "cafe"})

        self.assertContains(response, "Café en grano 500 g")
        self.assertNotContains(response, "Té negro 100 g")

    def test_buscar_sin_coincidencias_muestra_aviso_y_oculta_el_listado(self):
        self.crear_producto("Café en grano 500 g")

        response = self.client.get(reverse("pos"), {"q": "yerba"})

        self.assertContains(response, "No hay coincidencias.")
        self.assertNotContains(response, "Café en grano 500 g")

    def test_buscar_con_mas_de_30_coincidencias_pagina_de_a_30(self):
        for numero in range(1, 46):
            self.crear_producto(f"Producto {numero:02d}")

        primera = self.client.get(reverse("pos"), {"q": "Producto"})
        html = primera.content.decode()
        self.assertEqual(len(self.ids(primera)), 30)
        self.assertRegex(
            html,
            r'<span[^>]*class="pagination-range"[^>]*>\s*1-30\s*</span>',
        )
        self.assertRegex(
            html,
            r'<a[^>]*href="\?page=2&amp;q=Producto"[^>]*>\s*Siguiente\s*</a>',
        )

        segunda = self.client.get(
            reverse("pos"), {"q": "Producto", "page": 2}
        )
        html_segunda = segunda.content.decode()
        self.assertEqual(len(self.ids(segunda)), 15)
        self.assertRegex(
            html_segunda,
            r'<span[^>]*class="pagination-range"[^>]*>\s*31-45\s*</span>',
        )

    def test_buscar_ordena_primero_la_palabra_exacta(self):
        self.crear_producto("Aceite de girasol 900 ml")
        self.crear_producto("Placer 500 g")
        self.crear_producto("Ace 750 ml")

        response = self.client.get(reverse("pos"), {"q": "ace"})
        contenido = response.content.decode()

        self.assertLess(
            contenido.index("Ace 750 ml"),
            contenido.index("Aceite de girasol 900 ml"),
        )
        self.assertLess(
            contenido.index("Ace 750 ml"),
            contenido.index("Placer 500 g"),
        )

    def test_buscar_por_codigo_exacto_muestra_el_producto(self):
        self.crear_producto("Yerba mate 1 kg", codigo="0123456789012")
        self.crear_producto("Té negro 100 g", codigo="9000000000066")

        response = self.client.get(
            reverse("pos"), {"q": "0123456789012"}
        )

        self.assertContains(response, "Yerba mate 1 kg")
        self.assertNotContains(response, "Té negro 100 g")

    def test_buscar_codigo_inexistente_o_inactivo_sin_coincidencias(self):
        self.crear_producto("Café en grano 500 g", codigo="9000000000067")
        self.crear_producto(
            "Café molido 250 g",
            codigo="7791234567891",
            activo=False,
        )

        for consulta in ("7791234567890", "7791234567891"):
            with self.subTest(consulta=consulta):
                response = self.client.get(
                    reverse("pos"), {"q": consulta}
                )
                self.assertContains(response, "No hay coincidencias.")
                self.assertNotContains(response, "Café molido 250 g")
                self.assertNotContains(response, "Café en grano 500 g")

    def test_buscar_digitos_busca_por_nombre_y_por_codigo(self):
        self.crear_producto("Café 500 g", codigo="7790000000001")
        self.crear_producto("Yerba mate 1 kg", codigo="500")

        response = self.client.get(reverse("pos"), {"q": "500"})

        self.assertContains(response, "Café 500 g")
        self.assertContains(response, "Yerba mate 1 kg")

    def test_busquedas_acumuladas_la_ultima_arriba_y_codigo_primero(self):
        self.crear_producto("Yerba mate 1 kg", codigo="111")
        self.crear_producto("Café en grano 500 g", codigo="222")
        self.crear_producto("Té negro 100 g", codigo="9000000000083")

        response = self.client.get(
            reverse("pos"), {"q": ["111", "222", "negro"]}
        )
        contenido = response.content.decode()

        self.assertLess(
            contenido.index("Café en grano 500 g"),
            contenido.index("Yerba mate 1 kg"),
        )
        self.assertLess(
            contenido.index("Yerba mate 1 kg"),
            contenido.index("Té negro 100 g"),
        )

    def test_producto_reencontrado_no_se_duplica_y_sube(self):
        self.crear_producto("Cafetera italiana", codigo="9000000000080")
        cafe = self.crear_producto(
            "Café en grano 500 g", codigo="9000000000081"
        )

        response = self.client.get(
            reverse("pos"), {"q": ["caf", "grano"]}
        )
        html = response.content.decode()

        self.assertEqual(self.ids(response).count(str(cafe.pk)), 1)
        self.assertLess(
            html.index("Café en grano 500 g"),
            html.index("Cafetera italiana"),
        )

    def test_escaneado_reencontrado_por_nombre_no_baja_ni_se_repite(self):
        self.crear_producto("Yerba orgánica 500 g", codigo="9000000000084")
        mate = self.crear_producto("Yerba mate 1 kg", codigo="111")

        response = self.client.get(
            reverse("pos"), {"q": ["111", "yerba"]}
        )
        html = response.content.decode()

        self.assertEqual(self.ids(response).count(str(mate.pk)), 1)
        self.assertLess(
            html.index("Yerba mate 1 kg"),
            html.index("Yerba orgánica 500 g"),
        )

    def test_con_acumulados_una_busqueda_sin_coincidencias_no_avisa(self):
        self.crear_producto("Té negro 100 g")

        for busquedas in (["desconocido", "negro"], ["negro", "desconocido"]):
            with self.subTest(busquedas=busquedas):
                response = self.client.get(reverse("pos"), {"q": busquedas})
                self.assertContains(response, "Té negro 100 g")
                self.assertNotContains(response, "No hay coincidencias.")

    def test_categoria_activa_filtra_los_resultados_de_busqueda(self):
        self.crear_producto("Café en grano", categoria=self.bebidas)
        self.crear_producto("Café molido", categoria=self.almacen)

        response = self.client.get(
            reverse("pos"), {"q": "cafe", "cat": "almacen"}
        )

        self.assertContains(response, "Café molido")
        self.assertNotContains(response, "Café en grano")

    def test_paginacion_de_busqueda_conserva_q_y_categoria(self):
        for numero in range(1, 32):
            self.crear_producto(
                f"Yerba {numero:02d}", categoria=self.almacen
            )

        response = self.client.get(
            reverse("pos"), {"q": "yerba", "cat": "almacen"}
        )
        html = response.content.decode()

        self.assertIn(
            "?page=2&amp;q=yerba&amp;cat=almacen",
            html,
        )

    def test_buscador_conserva_el_texto_buscado(self):
        self.crear_producto("Café en grano 500 g")

        response = self.client.get(reverse("pos"), {"q": "CAF"})

        self.assertContains(response, 'value="CAF"')

    def test_q_vacio_muestra_el_listado_por_defecto(self):
        self.crear_producto("Café en grano 500 g")

        response = self.client.get(reverse("pos"), {"q": ""})

        self.assertContains(response, "Café en grano 500 g")
        self.assertNotContains(response, "No hay coincidencias.")


class PaginacionCatalogoTests(CajaBaseTests):
    def crear_productos(self, cantidad, desde=1, activo=True):
        productos = []
        for indice in range(desde, desde + cantidad):
            productos.append(
                Producto.objects.create(
                    nombre=f"Producto {indice:03d}",
                    stock=5,
                    precio_venta=Decimal("100.00"),
                    costo=Decimal("50.00"),
                    proveedor=self.proveedor,
                    activo=activo,
                )
            )
        return productos

    def ids_de_tarjetas(self, response):
        return re.findall(
            r'<article[^>]*data-product-id="(\d+)"',
            response.content.decode(),
        )

    def test_caja_con_hasta_30_activos_muestra_todos_en_una_pagina_sin_navegacion(self):
        activos = self.crear_productos(28)
        inactivo = self.crear_productos(1, desde=100, activo=False)[0]

        response = self.client.get(reverse("pos"))

        self.assertEqual(response.status_code, 200)
        ids = self.ids_de_tarjetas(response)
        esperados = {
            str(self.yerba.pk),
            str(self.cafe.pk),
            *[str(producto.pk) for producto in activos],
        }
        self.assertEqual(set(ids), esperados)
        self.assertEqual(len(ids), 30)
        self.assertNotIn(str(inactivo.pk), ids)
        self.assertNotContains(response, 'aria-label="Páginas del catálogo"')

    def test_caja_con_mas_de_30_activos_muestra_30_en_la_primera_pagina_y_navegacion_por_rangos(self):
        self.crear_productos(58)

        primera = self.client.get(reverse("pos"))
        self.assertEqual(primera.status_code, 200)
        html = primera.content.decode()
        self.assertEqual(len(self.ids_de_tarjetas(primera)), 30)
        self.assertContains(primera, 'aria-label="Páginas del catálogo"')
        self.assertRegex(
            html,
            r'<span[^>]*class="pagination-range"[^>]*>\s*1-30\s*</span>',
        )
        self.assertRegex(
            html,
            r'<span[^>]*aria-disabled="true"[^>]*>\s*Anterior\s*</span>',
        )
        self.assertRegex(
            html,
            r'<a[^>]*href="\?page=2"[^>]*>\s*Siguiente\s*</a>',
        )

        segunda = self.client.get(reverse("pos"), {"page": 2})
        html_segunda = segunda.content.decode()
        self.assertEqual(len(self.ids_de_tarjetas(segunda)), 30)
        self.assertRegex(
            html_segunda,
            r'<span[^>]*class="pagination-range"[^>]*>\s*31-60\s*</span>',
        )
        self.assertRegex(
            html_segunda,
            r'<a[^>]*href="\?page=1"[^>]*>\s*Anterior\s*</a>',
        )
        self.assertRegex(
            html_segunda,
            r'<span[^>]*aria-disabled="true"[^>]*>\s*Siguiente\s*</span>',
        )

        vuelta = self.client.get(reverse("pos"), {"page": 1})
        self.assertRegex(
            vuelta.content.decode(),
            r'<span[^>]*class="pagination-range"[^>]*>\s*1-30\s*</span>',
        )

    def test_caja_recorre_todas_las_paginas_sin_repetir_ni_saltear_activos(self):
        activos = self.crear_productos(63)
        inactivos = self.crear_productos(2, desde=200, activo=False)
        esperados = {
            str(self.yerba.pk),
            str(self.cafe.pk),
            *[str(producto.pk) for producto in activos],
        }

        vistos = []
        rangos = []
        url = reverse("pos")
        visitas = 0
        while url:
            visitas += 1
            self.assertLessEqual(visitas, 3)
            pagina = self.client.get(url)
            self.assertEqual(pagina.status_code, 200)
            html = pagina.content.decode()
            ids = self.ids_de_tarjetas(pagina)
            self.assertLessEqual(len(ids), 30)
            vistos.extend(ids)
            rangos.extend(
                re.findall(
                    r'<span[^>]*class="pagination-range"[^>]*>'
                    r'\s*(\d+-\d+)\s*</span>',
                    html,
                )
            )
            siguiente = re.search(
                r'<a[^>]*href="(\?page=\d+)"[^>]*>\s*Siguiente\s*</a>',
                html,
            )
            url = reverse("pos") + siguiente.group(1) if siguiente else None

        self.assertEqual(visitas, 3)
        self.assertEqual(rangos, ["1-30", "31-60", "61-65"])
        self.assertEqual(len(vistos), len(set(vistos)))
        self.assertEqual(set(vistos), esperados)
        for inactivo in inactivos:
            self.assertNotIn(str(inactivo.pk), vistos)

    def test_caja_conserva_el_catalogo_completo_en_cualquier_pagina_para_el_carrito(self):
        activos = self.crear_productos(33)
        esperados = {
            self.yerba.pk,
            self.cafe.pk,
            *[producto.pk for producto in activos],
        }

        response = self.client.get(reverse("pos"), {"page": 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.ids_de_tarjetas(response)), 5)
        catalogo = catalogo_enviado(response)
        self.assertEqual(len(catalogo), 35)
        self.assertEqual(
            {producto["id"] for producto in catalogo},
            esperados,
        )


class RegistrarVentaTests(CajaBaseTests):
    def test_registrar_venta_sin_forma_de_pago_guarda_detalles_y_descuenta_stock(self):
        items = [
            {"producto_id": self.yerba.pk, "cantidad": 2},
            {"producto_id": self.cafe.pk, "cantidad": 1},
        ]

        response = self.client.post(
            reverse("registrar_venta"),
            {"items": json.dumps(items)},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("pos"))
        self.assertEqual(Venta.objects.count(), 1)

        venta = Venta.objects.get()
        self.assertEqual(venta.detalles.count(), 2)
        detalle_yerba = venta.detalles.get(producto=self.yerba)
        self.assertEqual(detalle_yerba.cantidad, 2)
        self.assertEqual(detalle_yerba.precio_unitario, Decimal("1500.00"))
        self.assertEqual(detalle_yerba.costo_unitario, Decimal("1000.00"))
        detalle_cafe = venta.detalles.get(producto=self.cafe)
        self.assertEqual(detalle_cafe.cantidad, 1)
        self.assertEqual(detalle_cafe.precio_unitario, Decimal("2500.00"))
        self.assertEqual(detalle_cafe.costo_unitario, Decimal("1800.00"))

        self.yerba.refresh_from_db()
        self.cafe.refresh_from_db()
        self.assertEqual(self.yerba.stock, 8)
        self.assertEqual(self.cafe.stock, 7)

    def test_confirmacion_muestra_venta_sin_detalle_de_pagos(self):
        items = [{"producto_id": self.yerba.pk, "cantidad": 2}]

        self.client.post(
            reverse("registrar_venta"),
            {"items": json.dumps(items)},
        )
        venta = Venta.objects.get()
        page = self.client.get(reverse("pos"))

        self.assertContains(page, f"Venta N°{venta.pk}")
        self.assertContains(page, "Cobrada")
        self.assertContains(page, pesos(Decimal("3000.00")))
        self.assertContains(page, "Yerba mate")
        self.assertContains(page, 'class="success-lines"')
        self.assertContains(page, "2×")
        self.assertNotContains(page, "success-payments")
        self.assertNotContains(page, "Efectivo")
        self.assertNotContains(page, "Tarjeta")
        self.assertNotContains(page, "Transferencia")

    def test_registrar_sin_productos_avisa_y_no_crea_venta(self):
        response = self.client.post(
            reverse("registrar_venta"),
            {"items": "[]"},
        )

        self.assertEqual(response.status_code, 302)
        page = self.client.get(reverse("pos"))
        self.assertContains(page, "Agregá al menos un producto")
        self.assertContains(page, "Carrito vacío")
        self.assertEqual(Venta.objects.count(), 0)

    def test_registrar_venta_deja_stock_en_cero_si_supera_el_disponible(
        self,
    ):
        self.yerba.stock = 1
        self.yerba.save(update_fields=["stock"])
        items = [{"producto_id": self.yerba.pk, "cantidad": 3}]

        response = self.client.post(
            reverse("registrar_venta"),
            self.datos_de_venta(items),
        )

        self.assertEqual(response.status_code, 302)
        self.yerba.refresh_from_db()
        self.assertEqual(self.yerba.stock, 0)
        self.assertEqual(Venta.objects.get().detalles.get().cantidad, 3)

    def test_la_confirmacion_se_muestra_una_sola_vez(self):
        items = [{"producto_id": self.yerba.pk, "cantidad": 1}]
        self.client.post(
            reverse("registrar_venta"),
            self.datos_de_venta(items),
        )
        venta = Venta.objects.get()

        primera = self.client.get(reverse("pos"))
        segunda = self.client.get(reverse("pos"))

        self.assertContains(primera, f"Venta N°{venta.pk}")
        self.assertNotContains(segunda, f"Venta N°{venta.pk}")
        self.assertEqual(Venta.objects.count(), 1)

    def test_caja_registrar_venta_actualiza_la_ultima_actualizacion_de_los_productos_vendidos(self):
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk__in=[self.yerba.pk, self.cafe.pk]).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse("registrar_venta"),
            self.datos_de_venta(
                [{"producto_id": self.yerba.pk, "cantidad": 2}]
            ),
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 302)
        self.yerba.refresh_from_db()
        self.cafe.refresh_from_db()
        self.assertGreaterEqual(self.yerba.fecha_modificacion, antes)
        self.assertLessEqual(self.yerba.fecha_modificacion, despues)
        self.assertEqual(self.cafe.fecha_modificacion, anterior)


class CarritoRestauradoTests(CajaBaseTests):
    def test_el_aviso_de_error_se_muestra_una_sola_vez(self):
        self.client.post(
            reverse("registrar_venta"),
            {"items": "[]"},
        )

        primera = self.client.get(reverse("pos"))
        segunda = self.client.get(reverse("pos"))

        self.assertContains(primera, "Agregá al menos un producto")
        self.assertNotContains(segunda, "Agregá al menos un producto")
        self.assertEqual(items_enviados(segunda), [])


class FavoritoEnCajaTests(CajaBaseTests):
    def test_tarjeta_de_producto_muestra_estrella_como_boton_clickeable(self):
        response = self.client.get(reverse("pos"))
        tarjeta = tarjeta_de_producto(response, self.yerba)

        self.assertRegex(tarjeta, r'<button[^>]*type="button"')
        self.assertIn(
            f'aria-label="Marcar {self.yerba.nombre} como favorito"',
            tarjeta,
        )
        self.assertNotIn('type="checkbox"', tarjeta)

    def test_tarjeta_muestra_estrella_segun_el_favorito(self):
        self.yerba.favorito = True
        self.yerba.save(update_fields=["favorito"])

        response = self.client.get(reverse("pos"))
        tarjeta_yerba = tarjeta_de_producto(response, self.yerba)
        tarjeta_cafe = tarjeta_de_producto(response, self.cafe)

        self.assertIn('aria-pressed="true"', tarjeta_yerba)
        self.assertIn("is-favorite", tarjeta_yerba)
        self.assertIn(
            f'aria-label="Quitar {self.yerba.nombre} de favoritos"',
            tarjeta_yerba,
        )
        self.assertIn("#i-star-filled", tarjeta_yerba)

        self.assertIn('aria-pressed="false"', tarjeta_cafe)
        self.assertNotIn("is-favorite", tarjeta_cafe)
        self.assertIn(
            f'aria-label="Marcar {self.cafe.nombre} como favorito"',
            tarjeta_cafe,
        )
        self.assertIn("#i-star", tarjeta_cafe)
        self.assertNotIn("#i-star-filled", tarjeta_cafe)

    def test_alternar_favorito_desde_caja_lo_guarda_global_y_persiste(self):
        url = reverse("alternar_favorito", args=[self.yerba.pk])
        otro_cliente = self.client_class()

        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)

        recarga = otro_cliente.get(reverse("pos"))
        tarjeta = tarjeta_de_producto(recarga, self.yerba)
        self.assertIn('aria-pressed="true"', tarjeta)
        self.assertIn(
            f'aria-label="Quitar {self.yerba.nombre} de favoritos"',
            tarjeta,
        )

        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)

        recarga = otro_cliente.get(reverse("pos"))
        tarjeta = tarjeta_de_producto(recarga, self.yerba)
        self.assertIn('aria-pressed="false"', tarjeta)
        self.assertIn(
            f'aria-label="Marcar {self.yerba.nombre} como favorito"',
            tarjeta,
        )

    def test_caja_alternar_favorito_actualiza_la_ultima_actualizacion(self):
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk=self.yerba.pk).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse("alternar_favorito", args=[self.yerba.pk])
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 200)
        self.yerba.refresh_from_db()
        self.assertGreaterEqual(self.yerba.fecha_modificacion, antes)
        self.assertLessEqual(self.yerba.fecha_modificacion, despues)


class ImagenEnCajaTests(CajaBaseTests):
    def setUp(self):
        super().setUp()
        self.media_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media_dir, ignore_errors=True)
        override = override_settings(MEDIA_ROOT=self.media_dir)
        override.enable()
        self.addCleanup(override.disable)

    def guardar_imagen(self, producto, color=(200, 30, 30)):
        buffer = BytesIO()
        PilImage.new("RGB", (160, 90), color).save(buffer, format="WEBP")
        producto.imagen.save(
            f"producto-{producto.pk}-test.webp",
            ContentFile(buffer.getvalue()),
            save=True,
        )
        producto.refresh_from_db()

    def test_caja_muestra_la_imagen_en_la_tarjeta_del_producto_que_la_tiene_y_conserva_categoria_y_stock(self):
        self.guardar_imagen(self.yerba)

        response = self.client.get(reverse("pos"))
        tarjeta = tarjeta_de_producto(response, self.yerba)

        self.assertIn(f'src="{self.yerba.imagen.url}"', tarjeta)
        self.assertIn("<img", tarjeta)
        self.assertNotIn("product-icon", tarjeta)
        self.assertIn("Almacén", tarjeta)
        self.assertIn("10 u.", tarjeta)

    def test_caja_muestra_monograma_violeta_en_la_tarjeta_del_producto_sin_imagen(self):
        response = self.client.get(reverse("pos"))
        tarjeta = tarjeta_de_producto(response, self.cafe)

        self.assertIn("product-thumb monograma", tarjeta)
        self.assertIn(">C<", tarjeta.replace("\n", "").replace(" ", ""))
        self.assertNotIn("<img", tarjeta)
        self.assertNotIn("product-icon", tarjeta)
        self.assertNotIn("#cat-", tarjeta)


class DetalleVentaAdminTests(TestCase):
    def setUp(self):
        proveedor = Proveedor.objects.create(
            razon_social="Distribuidora SA",
            cuit="30-12345678-9",
        )
        self.producto = Producto.objects.create(
            nombre="Yerba mate",
            stock=1,
            precio_venta=Decimal("1500.00"),
            costo=Decimal("1000.00"),
            codigo_barras="7791234567890",
            proveedor=proveedor,
        )
        self.venta = Venta.objects.create()
        self.user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="password",
        )
        self.client.force_login(self.user)

    def test_admin_alta_de_detalle_usa_el_descuento_con_piso_en_cero(self):
        response = self.client.post(
            reverse("admin:ventas_detalleventa_add"),
            {
                "venta": self.venta.pk,
                "producto": self.producto.pk,
                "cantidad": 3,
            },
        )

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 0)

        detalle = DetalleVenta.objects.get()
        self.assertEqual(detalle.cantidad, 3)
        self.assertEqual(detalle.precio_unitario, Decimal("1500.00"))
        self.assertEqual(detalle.costo_unitario, Decimal("1000.00"))

    def test_admin_alta_de_detalle_de_venta_actualiza_la_ultima_actualizacion_del_producto(self):
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk=self.producto.pk).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse("admin:ventas_detalleventa_add"),
            {
                "venta": self.venta.pk,
                "producto": self.producto.pk,
                "cantidad": 1,
            },
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertGreaterEqual(self.producto.fecha_modificacion, antes)
        self.assertLessEqual(self.producto.fecha_modificacion, despues)

    def test_admin_edicion_de_detalle_de_venta_actualiza_la_ultima_actualizacion_del_producto(self):
        detalle = DetalleVenta.objects.create(
            venta=self.venta,
            producto=self.producto,
            cantidad=1,
            precio_unitario=Decimal("1500.00"),
            costo_unitario=Decimal("1000.00"),
        )
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk=self.producto.pk).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse(
                "admin:ventas_detalleventa_change",
                args=[detalle.pk],
            ),
            {
                "venta": self.venta.pk,
                "producto": self.producto.pk,
                "cantidad": 2,
                "precio_unitario": "1500.00",
                "costo_unitario": "1000.00",
            },
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertGreaterEqual(self.producto.fecha_modificacion, antes)
        self.assertLessEqual(self.producto.fecha_modificacion, despues)

    def test_admin_eliminacion_de_detalle_de_venta_actualiza_la_ultima_actualizacion_del_producto(self):
        detalle = DetalleVenta.objects.create(
            venta=self.venta,
            producto=self.producto,
            cantidad=1,
            precio_unitario=Decimal("1500.00"),
            costo_unitario=Decimal("1000.00"),
        )
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk=self.producto.pk).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse(
                "admin:ventas_detalleventa_delete",
                args=[detalle.pk],
            ),
            {"post": "yes"},
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertGreaterEqual(self.producto.fecha_modificacion, antes)
        self.assertLessEqual(self.producto.fecha_modificacion, despues)
