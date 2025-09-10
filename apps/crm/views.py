from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import EncuestaSatisfaccion
from .serializers import EncuestaSatisfaccionSerializer

class EncuestaViewSet(viewsets.ModelViewSet):
    """
    Endpoint para encuestas de satisfacción.
    - Cliente puede crear.
    - Admin puede ver todas.
    """
    queryset = EncuestaSatisfaccion.objects.all().order_by('-fecha_creacion')
    serializer_class = EncuestaSatisfaccionSerializer

    @property
    def paginator(self):
        if self.request.query_params.get('no_pagination') == 'true':
            return None
        return super().paginator
        
    def get_permissions(self):
        if self.action == 'create':
            self.permission_classes = [IsAuthenticated]
        else:
            self.permission_classes = [IsAdminUser]
        return super().get_permissions()