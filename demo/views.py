from django.views.generic import TemplateView


class DemoView(TemplateView):
    """Presentación interactiva de DatIA en seis actos."""

    template_name = "demo/index.html"
