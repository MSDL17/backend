from django.db import models

class Ingrediente(models.Model):
    class UnidadMedida(models.TextChoices):
        KILOGRAMOS = 'KG', 'Kilogramos'
        GRAMOS = 'GR', 'Gramos'
        LITROS = 'LT', 'Litros'
        MILILITROS = 'ML', 'Mililitros'
        UNIDADES = 'UN', 'Unidades'
    pass

    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    unidad_medida = models.CharField(max_length=2, choices=UnidadMedida.choices)
    cantidad_stock = models.DecimalField(max_digits=10, decimal_places=3, default=0.0)
    costo_por_unidad = models.DecimalField(max_digits=10, decimal_places=2)
    stock_minimo = models.DecimalField(max_digits=10, decimal_places=3, default=0.0, help_text="Alerta de stock bajo")
    imagen = models.ImageField(upload_to='ingredientes/', blank=True, null=True)

    def __str__(self):
        return f"{self.nombre} ({self.cantidad_stock} {self.get_unidad_medida_display()})"

    @property
    def alerta_stock_bajo(self):
        return self.cantidad_stock <= self.stock_minimo

class Plato(models.Model):
    class CategoriaPlato(models.TextChoices):
        ENTRADA = 'ENTRADA', 'Entrada'
        PLATO_PRINCIPAL = 'PLATO_PRINCIPAL', 'Plato Principal'
        BEBIDA = 'BEBIDA', 'Bebida'
        POSTRE = 'POSTRE', 'Postre'
        OTRO = 'OTRO', 'Otro'

    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True) # Permitir descripción en blanco
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    imagen = models.ImageField(upload_to='platos/', blank=True, null=True)
    disponible = models.BooleanField(default=True, help_text="Indica si el plato está disponible en el menú")
    categoria = models.CharField(max_length=20, choices=CategoriaPlato.choices, default=CategoriaPlato.PLATO_PRINCIPAL)
    ingredientes = models.ManyToManyField(Ingrediente, through='RecetaIngrediente', related_name='platos')

    # === NUEVOS CAMPOS DE INVENTARIO PARA PRODUCTOS UNITARIOS (EJ. BEBIDAS) ===
    unidad_medida = models.CharField(max_length=2, choices=Ingrediente.UnidadMedida.choices, default=Ingrediente.UnidadMedida.UNIDADES, blank=True, null=True)
    cantidad_stock = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Stock para productos vendidos por unidad, como bebidas.")
    stock_minimo = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Alerta de stock bajo para productos unitarios.")

    def __str__(self):
        return self.nombre

class RecetaIngrediente(models.Model):
    """
    Modelo intermedio que define la cantidad de un ingrediente necesario para un plato.
    """
    plato = models.ForeignKey(Plato, on_delete=models.CASCADE)
    ingrediente = models.ForeignKey(Ingrediente, on_delete=models.CASCADE)
    cantidad = models.DecimalField(max_digits=10, decimal_places=3)

    class Meta:
        unique_together = ('plato', 'ingrediente')

    def __str__(self):
        return f"{self.cantidad} de {self.ingrediente.nombre} para {self.plato.nombre}"