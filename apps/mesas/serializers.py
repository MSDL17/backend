from rest_framework import serializers
from .models import Mesa
from apps.usuarios.serializers import UsuarioSerializer

class MesaSerializer(serializers.ModelSerializer):
    # Para mostrar los datos del mesonero en lugar de solo su ID
    mesonero_asignado = UsuarioSerializer(read_only=True)
    # Para poder asignar un mesonero usando solo su ID
    mesonero_asignado_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = Mesa
        fields = ['id', 'numero_mesa', 'capacidad', 'estado', 'mesonero_asignado', 'mesonero_asignado_id']
        read_only_fields = ['mesonero_asignado']

    def update(self, instance, validated_data):
        # Manejo especial para asignar el mesonero por ID
        mesonero_id = validated_data.pop('mesonero_asignado_id', None)
        if mesonero_id:
            instance.mesonero_asignado_id = mesonero_id
        return super().update(instance, validated_data)