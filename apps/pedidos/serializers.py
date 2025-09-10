from rest_framework import serializers
from .models import Pedido, PedidoItem
from apps.inventario.serializers import PlatoSerializer
from apps.mesas.serializers import MesaSerializer

class PedidoItemSerializer(serializers.ModelSerializer):
    plato = PlatoSerializer(read_only=True)
    plato_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = PedidoItem
        fields = ['id', 'plato', 'plato_id', 'cantidad', 'precio_unitario', 'subtotal', 'notas']
        read_only_fields = ['precio_unitario', 'subtotal']

class PedidoSerializer(serializers.ModelSerializer):
    items = PedidoItemSerializer(many=True)
    mesa = MesaSerializer(read_only=True)
    mesa_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Pedido
        fields = [
            'id', 'mesa', 'mesa_id', 'cliente', 'mesonero', 'estado',
            'fecha_creacion', 'total', 'notas_alergias', 'items'
        ]
        read_only_fields = ['total', 'cliente', 'mesonero', 'fecha_creacion']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        pedido = Pedido.objects.create(**validated_data)
        for item_data in items_data:
            PedidoItem.objects.create(pedido=pedido, **item_data)
        return pedido