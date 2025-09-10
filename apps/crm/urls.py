from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EncuestaViewSet

router = DefaultRouter()
router.register(r'encuestas', EncuestaViewSet, basename='encuesta')

urlpatterns = [
    path('', include(router.urls)),
]