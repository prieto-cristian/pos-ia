from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Producto, Proveedor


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
