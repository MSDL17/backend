import json
from rest_framework import serializers
from .models import Ingrediente, Plato, RecetaIngrediente

# IngredienteSerializer y RecetaIngredienteSerializer no cambian
class IngredienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingrediente
        fields = '__all__'

class RecetaIngredienteSerializer(serializers.ModelSerializer):
    ingrediente_nombre = serializers.CharField(source='ingrediente.nombre', read_only=True)
    class Meta:
        model = RecetaIngrediente
        fields = ['ingrediente', 'ingrediente_nombre', 'cantidad']


class PlatoSerializer(serializers.ModelSerializer):
    # --- SOLUCIÓN CLAVE ---
    # Hacemos la receta de "solo lectura" a nivel del serializer principal.
    # Esto evita que DRF intente validarla automáticamente al recibir datos.
    # Seguirá apareciendo en la salida (GET) gracias a `source`.
    receta = RecetaIngredienteSerializer(source='recetaingrediente_set', many=True, read_only=True)
    disponibilidad_preparacion = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Plato
        # La lista de campos para la salida JSON se mantiene igual
        fields = ['id', 'nombre', 'descripcion', 'precio', 'imagen', 'disponible', 'categoria', 
                  'unidad_medida', 'cantidad_stock', 'stock_minimo', 'receta', 'disponibilidad_preparacion']

    def _get_receta_data(self, request_data):
        # Obtenemos la receta del string JSON enviado en el FormData
        receta_str = request_data.get('receta')
        if receta_str:
            try:
                return json.loads(receta_str)
            except json.JSONDecodeError:
                raise serializers.ValidationError({"receta": "Formato de receta inválido."})
        return []

    def _validate_and_create_receta(self, plato, receta_data):
        # Nuestra lógica de validación manual que creamos antes
        for i, item_data in enumerate(receta_data):
            ingrediente_id = item_data.get('ingrediente')
            cantidad = item_data.get('cantidad')

            if not all([ingrediente_id, cantidad]):
                raise serializers.ValidationError({"receta": f"El ingrediente en la posición {i+1} debe tener una cantidad válida."})
            try:
                float(cantidad)
            except (ValueError, TypeError):
                 raise serializers.ValidationError({"receta": f"La cantidad '{cantidad}' para el ingrediente en la posición {i+1} no es un número válido."})
            
            RecetaIngrediente.objects.create(plato=plato, ingrediente_id=ingrediente_id, cantidad=cantidad)
            
    def create(self, validated_data):
        # Obtenemos la receta del request original, NO de validated_data
        receta_data = self._get_receta_data(self.context['request'].data)
        
        plato = Plato.objects.create(**validated_data)
        self._validate_and_create_receta(plato, receta_data)
        return plato

    def update(self, instance, validated_data):
        # Obtenemos la receta del request original
        receta_data = self._get_receta_data(self.context['request'].data)
        
        # Actualizamos los campos simples del plato
        instance.nombre = validated_data.get('nombre', instance.nombre)
        instance.descripcion = validated_data.get('descripcion', instance.descripcion)
        instance.precio = validated_data.get('precio', instance.precio)
        instance.disponible = validated_data.get('disponible', instance.disponible)
        instance.categoria = validated_data.get('categoria', instance.categoria)
        instance.unidad_medida = validated_data.get('unidad_medida', instance.unidad_medida)
        instance.cantidad_stock = validated_data.get('cantidad_stock', instance.cantidad_stock)
        instance.stock_minimo = validated_data.get('stock_minimo', instance.stock_minimo)
        instance.imagen = validated_data.get('imagen', instance.imagen)
        instance.save()

        # Actualizamos la receta
        instance.recetaingrediente_set.all().delete()
        self._validate_and_create_receta(instance, receta_data)
        
        return instance