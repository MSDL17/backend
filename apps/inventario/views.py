from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, IsAdminUser
# --- SOLUCIÓN: Añadir las importaciones que faltaban ---
from django.db.models import Min, F, ExpressionWrapper, fields, Subquery, OuterRef, Case, When, Value, Q
from .models import Ingrediente, Plato, RecetaIngrediente
from .serializers import IngredienteSerializer, PlatoSerializer

class IngredienteViewSet(viewsets.ModelViewSet):
    queryset = Ingrediente.objects.all().order_by('nombre')
    serializer_class = IngredienteSerializer
    
    @property
    def paginator(self):
        if self.request.query_params.get('no_pagination') == 'true':
            return None
        return super().paginator
        
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()

class PlatoViewSet(viewsets.ModelViewSet):
    serializer_class = PlatoSerializer
    permission_classes = [IsAuthenticated]

    @property
    def paginator(self):
        if self.request.query_params.get('no_pagination') == 'true':
            return None
        return super().paginator

    def get_queryset(self):
        # Subconsulta para calcular cuántos platos se pueden hacer por cada ingrediente de la receta
        calculo_por_ingrediente = RecetaIngrediente.objects.filter(
            plato=OuterRef('pk')
        ).annotate(
            max_platos=ExpressionWrapper(
                F('ingrediente__cantidad_stock') / F('cantidad'),
                output_field=fields.IntegerField()
            )
        ).values('max_platos')

        # Anotación principal: Para cada plato, encontramos el MÍNIMO de platos posibles.
        queryset = Plato.objects.annotate(
            disponibilidad_preparacion=Case(
                When(categoria='BEBIDA', then=F('cantidad_stock')),
                default=Subquery(calculo_por_ingrediente.order_by('max_platos')[:1]),
                output_field=fields.IntegerField()
            )
        ).order_by('categoria', 'nombre')

        # Filtrado por categoría para las pestañas del admin
        categoria = self.request.query_params.get('categoria', None)
        if categoria is not None:
            queryset = queryset.filter(categoria=categoria)
            
        # Ocultar platos no disponibles para clientes y mesoneros
        user = self.request.user
        if not (user.is_authenticated and (user.is_staff or user.role in ['ADMIN'])):
            # Un plato no está disponible si su switch está apagado O si no se puede preparar.
            # `Q` permite hacer una consulta OR.
            queryset = queryset.filter(disponible=True).filter(
                Q(categoria='BEBIDA', cantidad_stock__gt=0) | 
                Q(disponibilidad_preparacion__gt=0)
            )

        return queryset

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            self.permission_classes = [IsAdminUser]
        else:
            self.permission_classes = [IsAuthenticated]
        return super().get_permissions()