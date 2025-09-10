from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

class UsuarioManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('El email es obligatorio')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

class Usuario(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrador'
        CLIENTE = 'CLIENTE', 'Cliente'
        MESONERO = 'MESONERO', 'Mesonero'
        CAJA = 'CAJA', 'Caja'
        COCINA = 'COCINA', 'Cocina'

    # Removemos el username default y usamos email como identificador único
    username = None
    email = models.EmailField('email address', unique=True)
    role = models.CharField(max_length=50, choices=Roles.choices, default=Roles.CLIENTE)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = [] # email y password son requeridos por defecto

    objects = UsuarioManager()

    def __str__(self):
        return self.email