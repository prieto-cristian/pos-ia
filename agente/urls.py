from django.urls import path

from .views import AsistenteView


app_name = "agente"

urlpatterns = [
    path("", AsistenteView.as_view(), name="chat"),
]