from django.urls import path

from . import views

urlpatterns = [
	path('', views.index, name='index'),
	path('inicio-sesion/', views.inicio_sesion, name='inicio_sesion'),
	path('registro/', views.registro, name='registro'),
]
