import json
from collections import Counter
from decimal import Decimal

from django.db import transaction
from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.utils.text import slugify
from django.views import View
from django.views.generic import ListView

from productos.models import Producto

from .models import DetalleVenta, Venta


def _total_de_ventas(ventas):
    expresion = ExpressionWrapper(
        F("detalles__precio_unitario") * F("detalles__cantidad"),
        output_field=DecimalField(max_digits=14, decimal_places=2),
    )
    return ventas.aggregate(total=Sum(expresion))["total"] or Decimal("0")


def _catalogo():
    productos = list(
        Producto.objects.filter(activo=True)
        .prefetch_related("categorias")
        .order_by("nombre")
    )
    conteos = Counter()
    catalogo = []

    for producto in productos:
        categorias = list(producto.categorias.all())
        if categorias:
            principal = categorias[0]
            categoria_slug = slugify(principal.nombre)
            categoria_nombre = principal.nombre
            for categoria in categorias:
                conteos[categoria.nombre] += 1
        else:
            categoria_slug = "otros"
            categoria_nombre = "Sin categoría"
            conteos[categoria_nombre] += 1

        catalogo.append(
            {
                "id": producto.pk,
                "nombre": producto.nombre,
                "precio": str(producto.precio_venta),
                "stock": producto.stock,
                "stock_minimo": producto.stock_minimo,
                "favorito": producto.favorito,
                "imagen": producto.imagen.url if producto.imagen else "",
                "codigo": producto.codigo_barras or "",
                "categoria": categoria_nombre,
                "categoria_slug": categoria_slug,
                "categorias": [
                    slugify(categoria.nombre) for categoria in categorias
                ],
            }
        )

    categorias = [
        {
            "nombre": nombre,
            "slug": slugify(nombre),
            "cuenta": cuenta,
        }
        for nombre, cuenta in sorted(conteos.items())
    ]
    return catalogo, categorias


def _lineas_del_carrito(items):
    lineas = []
    total = Decimal("0")
    for item in items:
        producto = (
            Producto.objects.prefetch_related("categorias")
            .get(pk=item["producto_id"])
        )
        subtotal = producto.precio_venta * item["cantidad"]
        total += subtotal
        categorias = list(producto.categorias.all())
        lineas.append(
            {
                "producto": producto,
                "cantidad": item["cantidad"],
                "precio_unitario": producto.precio_venta,
                "subtotal": subtotal,
                "categoria_slug": (
                    slugify(categorias[0].nombre) if categorias else "otros"
                ),
            }
        )
    return lineas, total


def _resumen_hoy():
    ventas = Venta.objects.filter(fecha__date=timezone.localdate())
    return {
        "cantidad": ventas.count(),
        "total": _total_de_ventas(ventas),
    }


def _contexto_pos(items, catalogo, categorias, **extra):
    lineas, total = _lineas_del_carrito(items)
    contexto = {
        "nav_activo": "caja",
        "items": json.dumps(items),
        "initial_items": items,
        "lineas": lineas,
        "total": total,
        "total_unidades": sum(linea["cantidad"] for linea in lineas),
        "catalogo": catalogo,
        "categorias": categorias,
        "total_productos": len(catalogo),
        "resumen_hoy": _resumen_hoy(),
        "hoy": timezone.localdate(),
    }
    contexto.update(extra)
    return contexto


class PosView(ListView):
    template_name = "ventas/pos.html"
    paginate_by = 30
    context_object_name = "productos"

    def get_queryset(self):
        self.catalogo, self.categorias = _catalogo()
        return self.catalogo

    def get_context_data(self, **kwargs):
        error = ""
        items = []
        pendiente = self.request.session.pop("pos_error", None)
        if pendiente:
            items = pendiente.get("items", [])
            error = pendiente.get("error", "")

        context = super().get_context_data(**kwargs)
        context.update(
            _contexto_pos(items, self.catalogo, self.categorias)
        )
        if error:
            context["error"] = error

        venta_id = self.request.session.pop("venta_cobrada", None)
        if venta_id:
            venta = (
                Venta.objects.prefetch_related("detalles__producto")
                .filter(pk=venta_id)
                .first()
            )
            if venta:
                detalles = list(venta.detalles.all())
                context["venta"] = venta
                context["venta_unidades"] = sum(
                    detalle.cantidad for detalle in detalles
                )
                context["venta_lineas"] = [
                    {
                        "nombre": detalle.producto.nombre,
                        "cantidad": detalle.cantidad,
                        "subtotal": (
                            detalle.precio_unitario * detalle.cantidad
                        ),
                    }
                    for detalle in detalles
                ]
        return context


class RegistrarVentaView(View):
    def _volver(self, request, items, error):
        request.session["pos_error"] = {"items": items, "error": error}
        return redirect("pos")

    def post(self, request):
        items = json.loads(request.POST.get("items") or "[]")
        lineas, _ = _lineas_del_carrito(items)
        if not lineas:
            return self._volver(
                request, [], "Agregá al menos un producto."
            )

        with transaction.atomic():
            venta = Venta.objects.create()
            for linea in lineas:
                producto = linea["producto"]
                DetalleVenta.objects.create(
                    venta=venta,
                    producto=producto,
                    cantidad=linea["cantidad"],
                    precio_unitario=producto.precio_venta,
                    costo_unitario=producto.costo,
                )
                producto.descontar_stock(linea["cantidad"])

        request.session["venta_cobrada"] = venta.pk
        return redirect("pos")


class AlternarFavoritoView(View):
    def post(self, request, pk):
        producto = get_object_or_404(Producto, pk=pk)
        producto.favorito = not producto.favorito
        producto.save(update_fields=["favorito", "fecha_modificacion"])
        return JsonResponse(
            {"id": producto.pk, "favorito": producto.favorito}
        )
