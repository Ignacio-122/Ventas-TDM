from django.contrib import admin
from .models import  DetallePedido, Pedido, Producto , Carrito

# Register your models here.

admin.site.register(Producto)
admin.site.register(Carrito)
admin.site.register(Pedido)
admin.site.register(DetallePedido)
