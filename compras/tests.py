from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from productos.models import Producto, Proveedor

from .models import Compra, DetalleCompra


class DetalleCompraAdminUltimaActualizacionTests(TestCase):
    def setUp(self):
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
        self.producto = Producto.objects.create(
            nombre="Yerba mate",
            stock=5,
            precio_venta=Decimal("1500.00"),
            costo=Decimal("1000.00"),
            proveedor=self.proveedor,
        )
        self.compra = Compra.objects.create(proveedor=self.proveedor)

    def test_admin_alta_de_detalle_de_compra_actualiza_la_ultima_actualizacion_del_producto(self):
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk=self.producto.pk).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse("admin:compras_detallecompra_add"),
            {
                "compra": self.compra.pk,
                "producto": self.producto.pk,
                "cantidad": 2,
                "costo_unitario": "1000.00",
            },
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertGreaterEqual(self.producto.fecha_modificacion, antes)
        self.assertLessEqual(self.producto.fecha_modificacion, despues)

    def test_admin_edicion_de_detalle_de_compra_actualiza_la_ultima_actualizacion_del_producto(self):
        detalle = DetalleCompra.objects.create(
            compra=self.compra,
            producto=self.producto,
            cantidad=2,
            costo_unitario=Decimal("1000.00"),
        )
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk=self.producto.pk).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse(
                "admin:compras_detallecompra_change",
                args=[detalle.pk],
            ),
            {
                "compra": self.compra.pk,
                "producto": self.producto.pk,
                "cantidad": 3,
                "costo_unitario": "1000.00",
            },
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertGreaterEqual(self.producto.fecha_modificacion, antes)
        self.assertLessEqual(self.producto.fecha_modificacion, despues)

    def test_admin_eliminacion_de_detalle_de_compra_actualiza_la_ultima_actualizacion_del_producto(self):
        detalle = DetalleCompra.objects.create(
            compra=self.compra,
            producto=self.producto,
            cantidad=1,
            costo_unitario=Decimal("1000.00"),
        )
        anterior = timezone.now() - timedelta(days=5)
        Producto.objects.filter(pk=self.producto.pk).update(
            fecha_modificacion=anterior
        )
        antes = timezone.now()
        response = self.client.post(
            reverse(
                "admin:compras_detallecompra_delete",
                args=[detalle.pk],
            ),
            {"post": "yes"},
        )
        despues = timezone.now()

        self.assertEqual(response.status_code, 302)
        self.producto.refresh_from_db()
        self.assertGreaterEqual(self.producto.fecha_modificacion, antes)
        self.assertLessEqual(self.producto.fecha_modificacion, despues)
