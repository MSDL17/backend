from rest_framework import serializers
from .models import EncuestaSatisfaccion

class EncuestaSatisfaccionSerializer(serializers.ModelSerializer):
    class Meta:
        model = EncuestaSatisfaccion
        fields = '__all__'