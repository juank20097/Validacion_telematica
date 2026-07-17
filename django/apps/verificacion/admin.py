from django.contrib import admin
from django.utils.html import format_html
from .models import ConfiguracionVerificacion, SesionVerificacion


@admin.register(ConfiguracionVerificacion)
class ConfiguracionVerificacionAdmin(admin.ModelAdmin):
    list_display = ['descripcion', 'estado_badge', 'fecha_actualizacion', 'actualizado_por']
    readonly_fields = ['fecha_actualizacion']

    fieldsets = (
        ('Control de Verificacion Telematica', {
            'fields': ('requiere_verificacion', 'descripcion', 'actualizado_por'),
            'description': 'Active el switch para que todos los formularios requieran videollamada de verificacion.'
        }),
        ('Auditoria', {
            'fields': ('fecha_actualizacion',),
            'classes': ('collapse',),
        }),
    )

    def estado_badge(self, obj):
        if obj.requiere_verificacion:
            return format_html('<span style="background:{};color:white;padding:3px 10px;border-radius:999px;font-size:12px;">{}</span>', '#16a34a', 'ACTIVA')
        return format_html('<span style="background:{};color:white;padding:3px 10px;border-radius:999px;font-size:12px;">{}</span>', '#6b7280', 'INACTIVA')
    estado_badge.short_description = 'Estado'

    def has_add_permission(self, request):
        # Solo puede existir un registro
        return not ConfiguracionVerificacion.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SesionVerificacion)
class SesionVerificacionAdmin(admin.ModelAdmin):
    list_display = ['pk', 'afiliado', 'gestor', 'estado_badge', 'contrato_aceptado', 'fecha_creacion', 'fecha_fin']
    list_filter = ['estado', 'contrato_aceptado']
    search_fields = ['formulario__cedula', 'formulario__nombres', 'formulario__apellidos']
    readonly_fields = ['sala_jitsi', 'fecha_creacion', 'fecha_inicio', 'fecha_fin', 'fecha_aceptacion_contrato']

    fieldsets = (
        ('Informacion de la Sesion', {
            'fields': ('formulario', 'gestor', 'sala_jitsi', 'estado')
        }),
        ('Contrato', {
            'fields': ('contrato_aceptado', 'fecha_aceptacion_contrato')
        }),
        ('Auditoria', {
            'fields': ('fecha_creacion', 'fecha_inicio', 'fecha_fin', 'observaciones'),
            'classes': ('collapse',),
        }),
    )

    def afiliado(self, obj):
        return f"{obj.formulario.nombres} {obj.formulario.apellidos} — CI: {obj.formulario.cedula}"
    afiliado.short_description = 'Afiliado'

    def estado_badge(self, obj):
        colores = {
            'pendiente':  '#eab308',
            'en_curso':   '#3b82f6',
            'verificado': '#16a34a',
            'rechazado':  '#dc2626',
        }
        color = colores.get(obj.estado, '#6b7280')
        return format_html(
            '<span style="background:{};color:white;padding:3px 10px;border-radius:999px;font-size:12px;">{}</span>',
            color, obj.get_estado_display()
        )
    estado_badge.short_description = 'Estado'
