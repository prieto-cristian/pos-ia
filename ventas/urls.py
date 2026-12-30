from django.urls import path

from .views import AlternarFavoritoView, PosView, RegistrarVentaView


urlpatterns = [
    path("pos/", PosView.as_view(), name="pos"),
    path(
        "pos/registrar/",
        RegistrarVentaView.as_view(),
        name="registrar_venta",
    ),
    path(
        "pos/favorito/<int:pk>/",
        AlternarFavoritoView.as_view(),
        name="alternar_favorito",
    ),
]
