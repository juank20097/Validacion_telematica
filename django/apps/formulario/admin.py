from django.contrib import admin
from .models import Formulario


@admin.register(Formulario)
class FormularioAdmin(admin.ModelAdmin):
    list_display = ['pk', 'nombres', 'apellidos', 'cedula', 'estado', 'requiere_verificacion', 'fecha_creacion']
    list_filter = ['estado', 'requiere_verificacion']
    search_fields = ['cedula', 'nombres', 'apellidos']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
