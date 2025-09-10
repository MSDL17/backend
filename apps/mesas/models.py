from django.db import models
from django.conf import settings

class Mesa(models.Model):
    class EstadoMesa(models.TextChoices):
        DISPONIBLE = 'DISPONIBLE', 'Disponible'
        OCUPADA = 'OCUPADA', 'Ocupada'
        RESERVADA = 'RESERVADA', 'Reservada'

    numero_mesa = models.PositiveIntegerField(unique=True)
    capacidad = models.PositiveIntegerField(default=4)
    estado = models.CharField(max_length=10, choices=EstadoMesa.choices, default=EstadoMesa.DISPONIBLE)
    mesonero_asignado = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='mesas_asignadas',
        limit_choices_to={'role': 'MESONERO'}
    )

    def __str__(self):
        return f"Mesa #{self.numero_mesa} ({self.estado})"