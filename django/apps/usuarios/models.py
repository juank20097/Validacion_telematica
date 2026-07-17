from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    ROL_CHOICES = [
        ('gestor', 'Gestor de Verificacion'),
        ('afiliado', 'Afiliado'),
    ]
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='afiliado')
    cedula = models.CharField(max_length=10, unique=True, null=True, blank=True)

    def es_gestor(self):
        return self.rol == 'gestor'

    def __str__(self):
        return f"{self.get_full_name()} [{self.rol}]"
