from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.pedidos.models import Pedido

class EncuestaSatisfaccion(models.Model):
    pedido = models.OneToOneField(Pedido, on_delete=models.CASCADE, related_name='encuesta')
    calificacion_comida = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    calificacion_servicio = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentarios = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Encuesta para Pedido #{self.pedido.id}"