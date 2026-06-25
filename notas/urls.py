from django.urls import path
from . import views

urlpatterns = [
    path('', views.pizarra, name='pizarra'),
    path('crear/', views.crear_nota, name='crear_nota'),
    path('editar/<int:pk>/', views.editar_nota, name='editar_nota'),
    path('eliminar/<int:pk>/', views.eliminar_nota, name='eliminar_nota'),
    path('marcar-completada/<int:pk>/', views.marcar_completada, name='marcar_completada'),
    path('actualizar-posicion/<int:pk>/', views.actualizar_posicion, name='actualizar_posicion'),
    path('api/notas/', views.obtener_notas_json, name='obtener_notas_json'),
]
