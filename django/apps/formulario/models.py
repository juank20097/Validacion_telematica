from django.db import models
from apps.usuarios.models import Usuario


class Formulario(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('en_verificacion', 'En Verificacion'),
        ('verificado', 'Verificado'),
        ('completado', 'Completado'),
    ]

    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='formularios')
    requiere_verificacion = models.BooleanField(
        default=False,
        help_text='Switch: True = requiere videollamada de verificacion'
    )
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')

    # Datos del formulario (ampliar segun necesidad institucional)
    nombres = models.CharField(max_length=200)
    apellidos = models.CharField(max_length=200)
    cedula = models.CharField(max_length=10)
    telefono = models.CharField(max_length=15, blank=True)
    correo = models.EmailField(blank=True)
    direccion = models.TextField(blank=True)

    # Auditoria
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Formulario #{self.pk} - {self.cedula} [{self.estado}]"

    class Meta:
        verbose_name = 'Formulario'
        verbose_name_plural = 'Formularios'
        ordering = ['-fecha_creacion']
