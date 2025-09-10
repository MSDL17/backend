from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.usuarios.urls')),
    path('api/', include('apps.pedidos.urls')),
    path('api/', include('apps.inventario.urls')),
    path('api/', include('apps.mesas.urls')),
    path('api/', include('apps.caja.urls')),
    path('api/', include('apps.crm.urls')),
    path('api/admin/', include('apps.adminpanel.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)