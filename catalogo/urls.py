from django.urls import path
from . import views
from .views import login_view, logout_view, registro_view  # Amor: importar login, logout y registro

urlpatterns = [
    path('', views.inicio, name='home'),  # página principal
    path('catalogo/', views.catalogo, name='catalogo'),
    path('producto/<int:id>/', views.producto_detalle, name='producto_detalle'),
    path('contacto/', views.contacto, name='contacto'),
    path('acerca/', views.acerca, name='acerca'),
    path('top10/', views.top10, name='top10'),
    path('carrito/', views.carrito, name='carrito'),
    path('generar_ticket/', views.generar_ticket, name='generar_ticket'),
    path('perfil/', views.perfil, name='perfil'),
    path('detalles_cuenta/', views.detalles_cuenta, name='detalles_cuenta'),
    path('pedidos_activos/', views.pedidos_activos, name='pedidos_activos'),
    path('crud/', views.crud, name='crud'),
    path('login/', login_view, name='login'),   # Amor: login
    path('logout/', logout_view, name='logout'), # Amor: logout
    path('registro/', registro_view, name='registro'),  # Amor: registro
    path('editar_producto/<int:id>/', views.editar_producto, name='editar_producto'),
    path('eliminar_producto/<int:id>/', views.eliminar_producto, name='eliminar_producto'),
]
