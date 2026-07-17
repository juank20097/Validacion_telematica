from django.db import models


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
    actualizado_por = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = 'Configuracion de Verificacion'
        verbose_name_plural = 'Configuracion de Verificacion'

    def __str__(self):
        estado = 'ACTIVA' if self.requiere_verificacion else 'INACTIVA'
        return f'Verificacion Telematica [{estado}]'

    @classmethod
    def get_config(cls):
        """Retorna la configuracion activa, la crea si no existe."""
        config, _ = cls.objects.get_or_create(pk=1)
        return config
