from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IngredienteViewSet, PlatoViewSet

router = DefaultRouter()
router.register(r'inventario/ingredientes', IngredienteViewSet, basename='ingrediente')
router.register(r'inventario/platos', PlatoViewSet, basename='plato')

urlpatterns = [
    path('', include(router.urls)),
]