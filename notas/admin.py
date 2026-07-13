from django.contrib import admin
from .models import Nota, Empleado, Ficha, Tarea

@admin.register(Nota)
class NotaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'color', 'completada', 'fecha_creacion')
    list_filter = ('color', 'completada', 'fecha_creacion')
    search_fields = ('titulo', 'contenido')
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')


@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'puesto', 'fecha_creacion')
    search_fields = ('nombre', 'puesto')
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')


@admin.register(Ficha)
class FichaAdmin(admin.ModelAdmin):
    list_display = ('empleado', 'tipo', 'fecha_hora')
    list_filter = ('tipo', 'fecha_hora')
    search_fields = ('empleado__nombre', 'nota')


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'empleado', 'estado', 'fecha_creacion')
    list_filter = ('estado', 'fecha_creacion')
    search_fields = ('titulo', 'descripcion', 'empleado__nombre')
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')
