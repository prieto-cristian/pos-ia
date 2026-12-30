from django.contrib import admin
from .models import Venta, DetalleVenta
# Register your models here.

@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ("id", "fecha", "monto_total")
    ordering = ("-fecha",)


@admin.register(DetalleVenta)
class DetalleVentaAdmin(admin.ModelAdmin):
    list_display = ("venta", "producto", "cantidad", "precio_unitario",
                    "costo_unitario")
    list_filter = ("precio_unitario", "costo_unitario")
    list_select_related = ("venta", "producto")
    search_fields = ("producto__nombre",)
    ordering = ("-venta__fecha",)

    def get_fields(self, request, obj=None):
        if obj is None:
            return ("venta", "producto", "cantidad")
        return super().get_fields(request, obj)

    def save_model(self, request, obj, form, change):
        if change:
            cantidad_anterior = DetalleVenta.objects.get(pk=obj.pk).cantidad
            obj.producto.stock -= obj.cantidad - cantidad_anterior
            obj.producto.save(update_fields=["stock", "fecha_modificacion"])
        else:
            obj.precio_unitario = obj.producto.precio_venta
            obj.costo_unitario = obj.producto.costo
            obj.producto.descontar_stock(obj.cantidad)
        super().save_model(request, obj, form, change)

    def delete_model(self, request, obj):
        obj.producto.stock += obj.cantidad
        obj.producto.save(update_fields=["stock", "fecha_modificacion"])
        super().delete_model(request, obj)