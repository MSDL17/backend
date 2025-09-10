from django.db import models
from django.conf import settings
from apps.mesas.models import Mesa
from apps.inventario.models import Plato

class Pedido(models.Model):
    class EstadoPedido(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente' # El cliente está eligiendo
        RECIBIDO = 'RECIBIDO', 'Recibido' # El mesonero ha tomado la orden
        EN_COCINA = 'EN_COCINA', 'En Cocina'
        LISTO_PARA_ENTREGA = 'LISTO_PARA_ENTREGA', 'Listo para Entrega'
        ENTREGADO = 'ENTREGADO', 'Entregado' # El mesonero ya lo llevó a la mesa
        PAGADO = 'PAGADO', 'Pagado'
        CANCELADO = 'CANCELADO', 'Cancelado'

    mesa = models.ForeignKey(Mesa, on_delete=models.PROTECT, related_name='pedidos')
    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='pedidos_cliente')
    mesonero = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='pedidos_mesonero')
    estado = models.CharField(max_length=20, choices=EstadoPedido.choices, default=EstadoPedido.PENDIENTE)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    notas_alergias = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Pedido #{self.id} - Mesa {self.mesa.numero_mesa} - {self.estado}"

    def calcular_total(self):
        total_calculado = sum(item.subtotal for item in self.items.all())
        self.total = total_calculado
        self.save()

class PedidoItem(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='items')
    plato = models.ForeignKey(Plato, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    notas = models.TextField(blank=True, null=True, help_text="Ej: Sin cebolla, extra queso")

    def save(self, *args, **kwargs):
        # Asignar el precio del plato al momento de crear el item
        if not self.precio_unitario:
            self.precio_unitario = self.plato.precio
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)
        # Recalcular el total del pedido padre
        self.pedido.calcular_total()

    def __str__(self):
        return f"{self.cantidad} x {self.plato.nombre} en Pedido #{self.pedido.id}"