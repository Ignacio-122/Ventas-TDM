from django.urls import path

from . import views

urlpatterns = [
	path('', views.index, name='index'),
	path('inicio-sesion/', views.inicio_sesion, name='inicio_sesion'),
	path('registro/', views.registro, name='registro'),
	path('salir/', views.salir, name='salir'),
	path('agregar-producto/', views.agregar_producto, name='agregar_producto'),
	path('listar-productos/', views.listar_productos, name='listar_productos'),
	path('modificar-producto/<int:id>/', views.modificar_producto, name='modificar_producto'),
	path('eliminar-producto/<int:id>/', views.eliminar_producto, name='eliminar_producto'),
	path('listar-usuarios/', views.listar_usuarios, name='listar_usuarios'),
	path('listar-pedidos/', views.listar_pedidos, name='listar_pedidos'),
	path('actualizar-estado-pedido/<int:pedido_id>/', views.actualizar_estado_pedido, name='actualizar_estado_pedido'),
	path('detalle-pedido/<int:pedido_id>/', views.detalle_pedido, name='detalle_pedido'),
	path('gomas/', views.gomas, name='gomas'),
	path('maderos/', views.maderos, name='maderos'),
	path('zapatillas/', views.zapatillas, name='zapatillas'),
	path('poleras/', views.poleras, name='poleras'),
	path('detalle-producto/<int:producto_id>/', views.detalle_producto, name='detalle_producto'),
	path('carrito/',views.carrito_compra,name='carrito_compra'),
	path('carrito/agregar/<int:producto_id>/',views.agregar_carrito,name='agregar_carrito'),
	path('carrito/modificar/<int:detalle_id>/',views.modificar_cantidad,name='modificar_cantidad'),
	path('carrito/eliminar/<int:detalle_id>/',views.eliminar_carrito,name='eliminar_carrito'),
	path('carrito/confirmar/',views.confirmar_compra,name='confirmar_compra'),
]
