from django.db import models
from apps.pedidos.models import Pedido
import uuid

class Pago(models.Model):
    class MetodoPago(models.TextChoices):
        EFECTIVO = 'EFECTIVO', 'Efectivo'
        TARJETA_CREDITO = 'TARJETA_CREDITO', 'Tarjeta de Crédito'
        TARJETA_DEBITO = 'TARJETA_DEBITO', 'Tarjeta de Débito'
        TRANSFERENCIA = 'TRANSFERENCIA', 'Transferencia'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pedido = models.OneToOneField(Pedido, on_delete=models.PROTECT, related_name='pago')
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=20, choices=MetodoPago.choices)
    fecha_pago = models.DateTimeField(auto_now_add=True)
    referencia_transaccion = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Pago de {self.monto} para Pedido #{self.pedido.id}"

    def save(self, *args, **kwargs):
        # Al procesar el pago, marcamos el pedido como PAGADO
        self.pedido.estado = 'PAGADO'
        self.pedido.save()
        super().save(*args, **kwargs)