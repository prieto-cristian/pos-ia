from io import BytesIO
import uuid

from django.contrib import admin
from django.core.files.base import ContentFile
from django.utils import timezone
from django.utils.html import format_html
from PIL import Image

from .models import Categoria, Proveedor, Producto


def _convertir_a_webp(archivo):
    archivo.seek(0)
    with Image.open(archivo) as imagen:
        if imagen.mode not in ("RGB", "RGBA"):
            if "A" in imagen.getbands():
                imagen = imagen.convert("RGBA")
            else:
                imagen = imagen.convert("RGB")
        salida = BytesIO()
        imagen.save(salida, format="WEBP")
    return salida.getvalue()

class BajaLogicaAdmin(admin.ModelAdmin):
    actions = ["dar_de_baja", "reactivar"]

    @admin.action(description="Dar de baja los registros seleccionados")
    def dar_de_baja(self, request, queryset):
        cambios = {"activo": False}
        if hasattr(self.model, "fecha_modificacion"):
            cambios["fecha_modificacion"] = timezone.now()
        cantidad = queryset.filter(activo=True).update(**cambios)
        self.message_user(
            request,
            f"{cantidad} registro(s) dado(s) de baja."
        )

    @admin.action(description="Reactivar los registros seleccionados")
    def reactivar(self, request, queryset):
        cambios = {"activo": True}
        if hasattr(self.model, "fecha_modificacion"):
            cambios["fecha_modificacion"] = timezone.now()
        cantidad = queryset.filter(activo=False).update(**cambios)
        self.message_user(
            request,
            f"{cantidad} registro(s) reactivado(s)."
        )

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Categoria)
class CategoriaAdmin(BajaLogicaAdmin):
    list_display = ("nombre", "activo")
    list_filter = ("activo",)
    search_fields = ("nombre",)
    ordering = ("nombre",)

@admin.register(Proveedor)
class ProveedorAdmin(BajaLogicaAdmin):
    list_display = ("razon_social", "nombre", "telefono", "cuit", "activo")
    list_filter = ("activo",)
    search_fields = ("razon_social", "nombre", "cuit")
    ordering = ("nombre",)

@admin.register(Producto)
class ProductoAdmin(BajaLogicaAdmin):
    list_display = (
        "nombre",
        "mostrar_imagen",
        "stock",
        "stock_minimo",
        "precio_venta",
        "costo",
        "codigo_barras",
        "proveedor",
        "mostrar_categorias",
        "fecha_modificacion",
        "activo"
    )

    list_filter = ("activo", "categorias", "proveedor")
    search_fields = ("nombre", "codigo_barras")
    ordering = ("nombre",)
    readonly_fields = ("vista_previa_imagen", "fecha_modificacion")
    empty_value_display = ""

    def save_model(self, request, obj, form, change):
        imagen_anterior = None
        if change and obj.pk:
            imagen_anterior = (
                Producto.objects.filter(pk=obj.pk)
                .values_list("imagen", flat=True)
                .first()
            )
        imagen = form.cleaned_data.get("imagen")
        if imagen is False:
            obj.imagen = None
            super().save_model(request, obj, form, change)
            if imagen_anterior:
                Producto._meta.get_field("imagen").storage.delete(
                    imagen_anterior
                )
            return
        if not imagen:
            super().save_model(request, obj, form, change)
            return

        datos = _convertir_a_webp(imagen)
        if not obj.pk:
            obj.imagen = None
            super().save_model(request, obj, form, change)
        nombre = f"producto-{obj.pk}-{uuid.uuid4().hex[:8]}.webp"
        obj.imagen.save(nombre, ContentFile(datos), save=False)
        super().save_model(request, obj, form, change)
        if imagen_anterior and imagen_anterior != obj.imagen.name:
            Producto._meta.get_field("imagen").storage.delete(imagen_anterior)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "proveedor":
            kwargs["queryset"] = Proveedor.objects.filter(activo=True)

        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "categorias":
            kwargs["queryset"] = Categoria.objects.filter(activo=True)

        return super().formfield_for_manytomany(db_field, request, **kwargs)

    @admin.display(description="Vista previa")
    def vista_previa_imagen(self, obj):
        if not obj or not obj.imagen:
            return ""
        return format_html(
            '<img src="{}" alt="{}" class="producto-admin-preview" '
            'style="max-height: 160px; width: auto; border-radius: 8px;">',
            obj.imagen.url,
            obj.nombre,
        )

    @admin.display(description="Imagen")
    def mostrar_imagen(self, obj):
        if not obj.imagen:
            return ""
        return format_html(
            '<img src="{}" alt="{}" class="producto-admin-thumb" '
            'style="height: 40px; width: auto; border-radius: 4px;">',
            obj.imagen.url,
            obj.nombre,
        )

    @admin.display(description="Categorías")
    def mostrar_categorias(self, obj):
        return ", ".join(
            categoria.nombre for categoria in obj.categorias.all()
        )