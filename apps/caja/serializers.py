from rest_framework import serializers
from .models import Pago
from apps.pedidos.serializers import PedidoSerializer

class PagoSerializer(serializers.ModelSerializer):
    pedido = PedidoSerializer(read_only=True)
    pedido_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Pago
        fields = '__all__'

    def validate_pedido_id(self, value):
        # Validar que no se pueda pagar un pedido que ya está pagado
        if Pago.objects.filter(pedido_id=value).exists():
            raise serializers.ValidationError("Este pedido ya ha sido pagado.")
        return value