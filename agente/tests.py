from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from productos.models import Producto, Proveedor
from ventas.models import DetalleVenta, Venta

from .consultas import resumen_ventas


class ResumenVentasTests(TestCase):
    def test_resumen_informa_cantidad_unidades_e_importe_vendido(self):
        proveedor = Proveedor.objects.create(
            razon_social="Distribuidora SA",
            cuit="30-12345678-9",
        )
        producto = Producto.objects.create(
            nombre="Yerba mate",
            precio_venta=Decimal("1500.00"),
            costo=Decimal("1000.00"),
            proveedor=proveedor,
        )
        venta = Venta.objects.create()
        DetalleVenta.objects.create(
            venta=venta,
            producto=producto,
            cantidad=2,
            precio_unitario=Decimal("1500.00"),
            costo_unitario=Decimal("1000.00"),
        )

        resumen = resumen_ventas()

        self.assertEqual(resumen["cantidad_ventas"], 1)
        self.assertEqual(resumen["unidades_vendidas"], 2)
        self.assertEqual(resumen["importe_vendido"], "3000.00")
        self.assertNotIn("importe_cobrado", resumen)
        self.assertNotIn("saldo_pendiente", resumen)


class AsistenteViewTests(TestCase):
    def test_get_muestra_las_consultas_rapidas_en_el_html_del_servidor(self):
        response = self.client.get(reverse("agente:chat"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Consultas rápidas")
        self.assertContains(response, "¿Qué productos tienen stock bajo?")
        self.assertContains(response, 'name="pregunta"')

    def test_post_sin_pregunta_muestra_error(self):
        response = self.client.post(
            reverse("agente:chat"), {"pregunta": "   "}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Escribí una pregunta.")

    def test_post_con_pregunta_muestra_la_respuesta(self):
        with patch("agente.views.responder") as responder:
            responder.return_value = "Hay 2 productos con stock bajo."

            response = self.client.post(
                reverse("agente:chat"),
                {"pregunta": "¿Qué productos tienen stock bajo?"},
            )

        self.assertEqual(response.status_code, 200)
        responder.assert_called_once_with("¿Qué productos tienen stock bajo?")
        self.assertContains(response, "Hay 2 productos con stock bajo.")
        self.assertContains(response, 'class="answer-question"')

    def test_post_con_pregunta_larga_muestra_error(self):
        response = self.client.post(
            reverse("agente:chat"),
            {"pregunta": "a" * 1001},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, "La pregunta no puede superar los 1000 caracteres."
        )

    def test_post_con_error_del_asistente_muestra_error_y_conserva_la_pregunta(
        self,
    ):
        with (
            patch("agente.views.responder") as responder,
            self.assertLogs("agente.views", level="ERROR"),
        ):
            responder.side_effect = RuntimeError("sin clave")

            response = self.client.post(
                reverse("agente:chat"),
                {"pregunta": "¿Cuánto vendí?"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "No se pudo consultar el asistente. "
            "Revisá la configuración y volvé a intentar.",
        )
        self.assertContains(response, "¿Cuánto vendí?")

    def test_metodo_no_permitido_responde_405(self):
        response = self.client.put(reverse("agente:chat"))

        self.assertEqual(response.status_code, 405)
