from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse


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
