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
]
