from rest_framework import generics, permissions
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import RegisterSerializer, UsuarioSerializer
from .models import Usuario
from rest_framework.response import Response
from rest_framework.views import APIView

class CustomTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            user = Usuario.objects.get(email=request.data['email'])
            user_data = UsuarioSerializer(user).data
            response.data['user'] = user_data
        return response

class RegisterView(generics.CreateAPIView):
    queryset = Usuario.objects.all()
    permission_classes = [IsAdminUser]
    #permission_classes = (AllowAny,) # Cualquiera puede registrarse, o cambiar a IsAdminUser
    serializer_class = RegisterSerializer

class UserDetailView(APIView):
    def get(self, request):
        serializer = UsuarioSerializer(request.user)
        return Response(serializer.data)

class UserListView(generics.ListAPIView):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        """
        Esta función se sobreescribe para permitir el filtrado por parámetros en la URL.
        """
        queryset = Usuario.objects.all().order_by('first_name')
        
        # Leemos el parámetro 'role' de la URL (ej. /auth/users/?role=MESONERO)
        role = self.request.query_params.get('role', None)
        if role is not None:
            # Si el parámetro 'role' existe, filtramos el queryset
            queryset = queryset.filter(role=role)
            
        return queryset
    
    @property
    def paginator(self):
        if self.request.query_params.get('no_pagination') == 'true':
            return None
        return super().paginator

class UserDetailAdminView(generics.RetrieveUpdateDestroyAPIView):
    """
    Vista para que el Admin pueda ver, editar y eliminar cualquier usuario.
    """
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAdminUser]