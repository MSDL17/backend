from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from .models import Mesa
from .serializers import MesaSerializer
from apps.usuarios.permissions import IsMesoneroRole

class MesaViewSet(viewsets.ModelViewSet):
    """
    API endpoint para gestionar las mesas.
    Permite desactivar la paginación con el parámetro ?no_pagination=true
    """
    queryset = Mesa.objects.all().order_by('numero_mesa')
    serializer_class = MesaSerializer

    # --- SOLUCIÓN: LÓGICA PARA DESACTIVAR PAGINACIÓN ---
    @property
    def paginator(self):
        if self.request.query_params.get('no_pagination') == 'true':
            return None
        return super().paginator
    # --- FIN DE LA SOLUCIÓN ---

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()