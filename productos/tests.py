import shutil
import tempfile
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image as PilImage

from .models import Categoria, Producto, Proveedor


def imagen_de_prueba(
    formato="PNG",
    nombre="foto-original.png",
    content_type="image/png",
    color=(200, 30, 30),
):
    buffer = BytesIO()
    PilImage.new("RGB", (120, 80), color).save(buffer, format=formato)
    return SimpleUploadedFile(
        nombre,
        buffer.getvalue(),
        content_type=content_type,
    )


class DescuentoDeStockTests(TestCase):
    def setUp(self):
        proveedor = Proveedor.objects.create(
            razon_social="Distribuidora SA",
            cuit="30-12345678-9",
        )
        self.producto = Producto.objects.create(
            nombre="Yerba mate",
            stock=5,
            precio_venta=Decimal("1500.00"),
            costo=Decimal("1000.00"),
            codigo_barras="7791234567890",
            proveedor=proveedor,
        )

    def test_descontar_stock_descuenta_y_no_baja_de_cero(self):
        self.producto.descontar_stock(2)

        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 3)

        self.producto.descontar_stock(5)

        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 0)


class ProductoAdminFavoritoTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="password",
        )
        self.client.force_login(self.user)
        proveedor = Proveedor.objects.create(
            razon_social="Distribuidora SA",
            cuit="30-12345678-9",
        )
        self.producto = Producto.objects.create(
            nombre="Yerba mate",
            stock=5,
            precio_venta=Decimal("1500.00"),
            costo=Decimal("1000.00"),
            codigo_barras="7791234567890",
            proveedor=proveedor,
        )

    def test_detalle_de_producto_en_admin_muestra_favorito_como_checkbox(self):
        response = self.client.get(
            reverse(
                "admin:productos_producto_change",
                args=[self.producto.pk],
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertRegex(
            response.content.decode(),
            r'<input(?=[^>]*type="checkbox")(?=[^>]*name="favorito")[^>]*>',
        )

    def test_admin_no_muestra_estrella_de_favorito(self):
        urls = [
            reverse("admin:productos_producto_changelist"),
            reverse(
                "admin:productos_producto_change",
                args=[self.producto.pk],
            ),
        ]

        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            html = response.content.decode()
            self.assertNotIn("★", html)
            self.assertNotIn("☆", html)
            self.assertNotIn("i-star", html)
            self.assertNotIn("estrella", html.lower())


class ProductoAdminImagenTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media_dir, ignore_errors=True)
        override = override_settings(MEDIA_ROOT=self.media_dir)
        override.enable()
        self.addCleanup(override.disable)
        self.user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="password",
        )
        self.client.force_login(self.user)
        self.proveedor = Proveedor.objects.create(
            razon_social="Distribuidora SA",
            cuit="30-12345678-9",
        )
        self.categoria = Categoria.objects.create(nombre="Almacén")
        self.producto = Producto.objects.create(
            nombre="Yerba mate",
            stock=5,
            stock_minimo=2,
            precio_venta=Decimal("1500.00"),
            costo=Decimal("1000.00"),
            proveedor=self.proveedor,
        )
        self.producto.categorias.add(self.categoria)

    def datos_admin(self, **cambios):
        datos = {
            "nombre": self.producto.nombre,
            "stock": str(self.producto.stock),
            "stock_minimo": str(self.producto.stock_minimo),
            "precio_venta": str(self.producto.precio_venta),
            "costo": str(self.producto.costo),
            "codigo_barras": self.producto.codigo_barras or "",
            "proveedor": str(self.proveedor.pk),
            "categorias": [str(self.categoria.pk)],
            "activo": "on",
        }
        datos.update(cambios)
        return datos

    def url_cambio(self):
        return reverse(
            "admin:productos_producto_change",
            args=[self.producto.pk],
        )

    def test_admin_guarda_imagen_cargada_como_webp_con_nombre_nuevo_asociado_al_producto(self):
        response = self.client.post(
            self.url_cambio(),
            self.datos_admin(imagen=imagen_de_prueba()),
        )

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertTrue(self.producto.imagen)
        nombre = Path(self.producto.imagen.name).name
        self.assertNotEqual(nombre, "foto-original.png")
        self.assertTrue(nombre.startswith(f"producto-{self.producto.pk}-"))
        self.assertTrue(nombre.endswith(".webp"))
        ruta = Path(self.producto.imagen.path)
        self.assertTrue(ruta.exists())
        with PilImage.open(ruta) as imagen:
            self.assertEqual(imagen.format, "WEBP")

    def test_admin_reemplaza_imagen_y_guarda_una_webp_nueva_asociada_al_producto(self):
        self.client.post(
            self.url_cambio(),
            self.datos_admin(imagen=imagen_de_prueba()),
        )
        self.producto.refresh_from_db()
        nombre_anterior = Path(self.producto.imagen.name).name
        url_anterior = self.producto.imagen.url

        response = self.client.post(
            self.url_cambio(),
            self.datos_admin(
                imagen=imagen_de_prueba(
                    formato="JPEG",
                    nombre="otra-foto.jpg",
                    content_type="image/jpeg",
                    color=(20, 120, 200),
                )
            ),
        )

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        nombre_nuevo = Path(self.producto.imagen.name).name
        self.assertNotEqual(nombre_nuevo, nombre_anterior)
        self.assertNotEqual(self.producto.imagen.url, url_anterior)
        self.assertTrue(nombre_nuevo.startswith(f"producto-{self.producto.pk}-"))
        self.assertTrue(nombre_nuevo.endswith(".webp"))
        with PilImage.open(self.producto.imagen.path) as imagen:
            self.assertEqual(imagen.format, "WEBP")
            self.assertEqual(imagen.size, (120, 80))

    def test_admin_borra_del_disco_la_imagen_anterior_al_reemplazarla(self):
        self.client.post(
            self.url_cambio(),
            self.datos_admin(imagen=imagen_de_prueba()),
        )
        self.producto.refresh_from_db()
        ruta_anterior = Path(self.producto.imagen.path)
        self.assertTrue(ruta_anterior.exists())

        response = self.client.post(
            self.url_cambio(),
            self.datos_admin(
                imagen=imagen_de_prueba(
                    nombre="otra-foto.png",
                    color=(20, 120, 200),
                )
            ),
        )

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertFalse(ruta_anterior.exists())
        self.assertTrue(Path(self.producto.imagen.path).exists())

    def test_admin_quita_imagen_y_el_producto_queda_sin_imagen(self):
        self.client.post(
            self.url_cambio(),
            self.datos_admin(imagen=imagen_de_prueba()),
        )
        self.producto.refresh_from_db()
        self.assertTrue(self.producto.imagen)

        response = self.client.post(
            self.url_cambio(),
            self.datos_admin(**{"imagen-clear": "on"}),
        )

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertFalse(self.producto.imagen)

    def test_admin_borra_del_disco_la_imagen_al_quitarla_del_producto(self):
        self.client.post(
            self.url_cambio(),
            self.datos_admin(imagen=imagen_de_prueba()),
        )
        self.producto.refresh_from_db()
        ruta = Path(self.producto.imagen.path)
        self.assertTrue(ruta.exists())

        response = self.client.post(
            self.url_cambio(),
            self.datos_admin(**{"imagen-clear": "on"}),
        )

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertFalse(self.producto.imagen)
        self.assertFalse(ruta.exists())

    def test_admin_permite_guardar_producto_sin_imagen_desde_el_detalle(self):
        response = self.client.get(self.url_cambio())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'type="file"')

        response = self.client.post(
            self.url_cambio(),
            self.datos_admin(nombre="Yerba mate especial"),
        )

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.nombre, "Yerba mate especial")
        self.assertFalse(self.producto.imagen)

    def test_admin_muestra_la_imagen_en_el_listado_solo_si_el_producto_tiene(self):
        Producto.objects.create(
            nombre="Café molido",
            stock=3,
            precio_venta=Decimal("2500.00"),
            costo=Decimal("1800.00"),
            proveedor=self.proveedor,
        )
        self.client.post(
            self.url_cambio(),
            self.datos_admin(imagen=imagen_de_prueba()),
        )
        self.producto.refresh_from_db()

        response = self.client.get(
            reverse("admin:productos_producto_changelist")
        )
        html = response.content.decode()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(html.count("producto-admin-thumb"), 1)
        self.assertIn(self.producto.imagen.url, html)

    def test_admin_muestra_la_imagen_en_el_detalle_solo_si_el_producto_tiene(self):
        response = self.client.get(self.url_cambio())
        self.assertNotContains(response, "producto-admin-preview")

        self.client.post(
            self.url_cambio(),
            self.datos_admin(imagen=imagen_de_prueba()),
        )
        self.producto.refresh_from_db()

        response = self.client.get(self.url_cambio())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "producto-admin-preview")
        self.assertContains(response, self.producto.imagen.url)
