from rest_framework import viewsets, mixins
from .models import Pago
from .serializers import PagoSerializer
from rest_framework.permissions import IsAuthenticated
from apps.usuarios.permissions import IsCajaRole, IsAdminRole

class PagoViewSet(mixins.CreateModelMixin,
                  mixins.RetrieveModelMixin,
                  mixins.ListModelMixin,
                  viewsets.GenericViewSet):
    """
    Endpoint para procesar y ver pagos.
    - Crear: Solo Caja o Admin.
    - Listar/Ver: Caja o Admin.
    """
    queryset = Pago.objects.all().order_by('-fecha_pago')
    serializer_class = PagoSerializer
    permission_classes = [IsAuthenticated, IsCajaRole | IsAdminRole]