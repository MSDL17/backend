from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Pedido
from .serializers import PedidoSerializer
from apps.usuarios.permissions import IsAdminRole, IsMesoneroRole, IsCocinaRole, IsCajaRole
from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend

class PedidoViewSet(viewsets.ModelViewSet):
    """
    API endpoint para la gestión completa de pedidos.
    """
    queryset = Pedido.objects.all().order_by('-fecha_creacion')
    serializer_class = PedidoSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['estado', 'mesonero', 'mesa', 'cliente', 'encuesta']

    def perform_create(self, serializer):
        # Cuando el que crea el pedido es un MESONERO, se le asigna automáticamente.
        # Si es un CLIENTE, el campo 'mesonero' quedará nulo, como debe ser.
        if self.request.user.role == 'MESONERO':
            serializer.save(mesonero=self.request.user)
        else:
            serializer.save(cliente=self.request.user) # Aseguramos que el cliente quede registrado también

    @property
    def paginator(self):
        if self.request.query_params.get('no_pagination') == 'true':
            return None
        return super().paginator

    @action(detail=True, methods=['post'], permission_classes=[IsMesoneroRole | IsAdminRole])
    def marcar_recibido(self, request, pk=None):
        pedido = self.get_object()
        pedido.estado = 'EN_COCINA'
        pedido.mesonero = request.user
        pedido.save()
        return Response({'status': 'Pedido enviado a cocina'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], permission_classes=[IsCocinaRole | IsAdminRole])
    def marcar_listo_para_entrega(self, request, pk=None):
        pedido = self.get_object()
        pedido.estado = 'LISTO_PARA_ENTREGA'
        pedido.save()
        return Response({'status': 'Pedido listo para entrega'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], permission_classes=[IsMesoneroRole | IsAdminRole | IsCajaRole])
    def marcar_entregado(self, request, pk=None):
        pedido = self.get_object()
        
        # Usamos una transacción para asegurar que todas las operaciones de base de datos
        # se completen con éxito, o ninguna lo haga.
        with transaction.atomic():
            # Cambiar el estado del pedido
            pedido.estado = 'ENTREGADO'
            pedido.save()

            # --- LÓGICA DE DESCUENTO DE INVENTARIO ---
            for item in pedido.items.all():
                plato = item.plato
                
                # Si el plato es de categoría BEBIDA (o cualquier otra que maneje stock por unidad)
                if plato.categoria == 'BEBIDA' and plato.cantidad_stock is not None:
                    plato.cantidad_stock -= item.cantidad
                    plato.save()
                
                # Si es un plato con receta, descontar ingredientes
                else:
                    for receta_item in plato.recetaingrediente_set.all():
                        ingrediente = receta_item.ingrediente
                        cantidad_a_descontar = receta_item.cantidad * item.cantidad
                        ingrediente.cantidad_stock -= cantidad_a_descontar
                        ingrediente.save()

        return Response({'status': 'Pedido entregado y stock descontado'}, status=status.HTTP_200_OK)