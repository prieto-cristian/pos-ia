from django.test import SimpleTestCase
from django.urls import reverse


class DemoPageTests(SimpleTestCase):
    def test_demo_page_renders_the_single_use_case(self):
        response = self.client.get(reverse("demo"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "¿Cuáles fueron las ventas de este mes?")
        self.assertContains(response, "CURRENT_DATE")
        self.assertContains(response, "$45.000")
        self.assertContains(response, "Este mes vendiste")
        self.assertContains(response, "Datos ilustrativos")
