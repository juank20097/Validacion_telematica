import uuid
from django.db import models
from apps.usuarios.models import Usuario


class ConfiguracionVerificacion(models.Model):
    """
    Modelo singleton — el admin controla si los formularios
    requieren verificacion telematica o no.
    """
    requiere_verificacion = models.BooleanField(
        default=False,
        verbose_name='Requiere Verificacion Telematica',
        help_text='Si esta activo, todos los formularios enviados iniciaran una videollamada de verificacion.'
    )
    descripcion = models.CharField(
        max_length=255,
        default='Configuracion global de verificacion telematica',
        verbose_name='Descripcion'
    )
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    actualizado_por = models.CharField(max_length=100, blank=True, verbose_name='Actualizado por')

    class Meta:
        verbose_name = 'Configuracion de Verificacion'
        verbose_name_plural = 'Configuracion de Verificacion'

    def __str__(self):
        estado = 'ACTIVA' if self.requiere_verificacion else 'INACTIVA'
        return f'Verificacion Telematica [{estado}]'

    @classmethod
    def get_config(cls):
        config, _ = cls.objects.get_or_create(pk=1)
        return config


class SesionVerificacion(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('en_curso', 'En Curso'),
        ('verificado', 'Verificado'),
        ('rechazado', 'Rechazado'),
    ]

    formulario = models.OneToOneField(
        'formulario.Formulario',
        on_delete=models.CASCADE,
        related_name='sesion_verificacion'
    )
    gestor = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='sesiones_gestionadas'
    )
    sala_jitsi = models.CharField(
        max_length=100,
        default=uuid.uuid4,
        unique=True,
        help_text='Nombre unico de la sala Jitsi'
    )
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')

    contrato_aceptado = models.BooleanField(default=False)
    fecha_aceptacion_contrato = models.DateTimeField(null=True, blank=True)

    fecha_inicio = models.DateTimeField(null=True, blank=True)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    observaciones = models.TextField(blank=True)

    def __str__(self):
        return f"Sesion #{self.pk} | Sala: {self.sala_jitsi} | Estado: {self.estado}"

    class Meta:
        verbose_name = 'Sesion de Verificacion'
        verbose_name_plural = 'Sesiones de Verificacion'
        ordering = ['-fecha_creacion']
