from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard, name='notas_home'),
    path('empleado/<int:pk>/', views.empleado_detalle, name='empleado_detalle'),
    path('empleado/<int:pk>/fichar/', views.fichar_empleado, name='fichar_empleado'),
    path('empleado/<int:pk>/editar/', views.editar_empleado, name='editar_empleado'),
    path('empleado/<int:pk>/eliminar/', views.eliminar_empleado, name='eliminar_empleado'),
    path('empleado/<int:pk>/tarea/crear/', views.crear_tarea, name='crear_tarea'),
    path('empleado/<int:pk>/tarea/<int:tarea_pk>/editar/', views.editar_tarea, name='editar_tarea'),
    path('empleado/<int:pk>/tarea/<int:tarea_pk>/eliminar/', views.eliminar_tarea, name='eliminar_tarea'),
    path('empleado/<int:pk>/tarea/<int:tarea_pk>/toggle/', views.toggle_tarea, name='toggle_tarea'),
    path('pizarra/', views.pizarra, name='pizarra'),
    path('crear/', views.crear_nota, name='crear_nota'),
    path('editar/<int:pk>/', views.editar_nota, name='editar_nota'),
    path('eliminar/<int:pk>/', views.eliminar_nota, name='eliminar_nota'),
    path('marcar-completada/<int:pk>/', views.marcar_completada, name='marcar_completada'),
    path('actualizar-posicion/<int:pk>/', views.actualizar_posicion, name='actualizar_posicion'),
    path('api/notas/', views.obtener_notas_json, name='obtener_notas_json'),
]
