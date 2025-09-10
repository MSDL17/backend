import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from faker import Faker

# Importar todos los modelos necesarios
from apps.usuarios.models import Usuario
from apps.inventario.models import Ingrediente, Plato, RecetaIngrediente
from apps.mesas.models import Mesa
from apps.pedidos.models import Pedido, PedidoItem
from apps.caja.models import Pago
from apps.crm.models import EncuestaSatisfaccion

# --- CONFIGURACIÓN DE LA SIMULACIÓN ---
NUM_CLIENTES = 20
NUM_MESONEROS = 5
NUM_CHEFS = 3
NUM_CAJEROS = 2
NUM_MESAS = 15
NUM_PEDIDOS = 100
# -----------------------------------------

class Command(BaseCommand):
    help = 'Genera datos de simulación para todo el sistema ERP/CRM.'

    def handle(self, *args, **kwargs):
        self.stdout.write("Iniciando la simulación de datos...")
        self.faker = Faker('es_ES')  # Usar datos en español

        # Limpiar datos antiguos para evitar duplicados
        self.stdout.write("Limpiando base de datos...")
        EncuestaSatisfaccion.objects.all().delete()
        Pago.objects.all().delete()
        PedidoItem.objects.all().delete()
        Pedido.objects.all().delete()
        Mesa.objects.all().delete()
        RecetaIngrediente.objects.all().delete()
        Plato.objects.all().delete()
        Ingrediente.objects.all().delete()
        # No borramos al superusuario
        Usuario.objects.filter(is_superuser=False).delete()

        # Crear datos en una secuencia lógica
        self.crear_usuarios()
        self.crear_inventario_y_platos()
        self.crear_mesas()
        self.crear_pedidos_y_flujo()

        self.stdout.write(self.style.SUCCESS('¡Simulación de datos completada exitosamente!'))

    def crear_usuarios(self):
        self.stdout.write("Creando usuarios...")
        # Superusuario (ya debería existir, pero lo creamos si no)
        if not Usuario.objects.filter(email='admin@example.com').exists():
            Usuario.objects.create_superuser('admin@example.com', 'admin123', first_name='Admin', last_name='Principal', role='ADMIN')
        
        for i in range(NUM_CLIENTES): Usuario.objects.create_user(f'cliente{i+1}@example.com', 'cliente123', first_name=self.faker.first_name(), last_name=self.faker.last_name(), role='CLIENTE')
        for i in range(NUM_MESONEROS): Usuario.objects.create_user(f'mesonero{i+1}@example.com', 'mesonero123', first_name=self.faker.first_name(), last_name=self.faker.last_name(), role='MESONERO')
        for i in range(NUM_CHEFS): Usuario.objects.create_user(f'chef{i+1}@example.com', 'chef123', first_name=self.faker.first_name(), last_name=self.faker.last_name(), role='COCINA')
        for i in range(NUM_CAJEROS): Usuario.objects.create_user(f'cajero{i+1}@example.com', 'caja123', first_name=self.faker.first_name(), last_name=self.faker.last_name(), role='CAJA')
        
        # Guardar usuarios en listas para usarlos después
        self.clientes = list(Usuario.objects.filter(role='CLIENTE'))
        self.mesoneros = list(Usuario.objects.filter(role='MESONERO'))

    def crear_inventario_y_platos(self):
        self.stdout.write("Creando inventario y menú...")
        # Ingredientes
        ingredientes_data = [
            {'nombre': 'Harina de Trigo', 'unidad_medida': 'KG', 'costo_por_unidad': 1.50, 'stock_minimo': 10},
            {'nombre': 'Salsa de Tomate', 'unidad_medida': 'LT', 'costo_por_unidad': 2.00, 'stock_minimo': 5},
            {'nombre': 'Queso Mozzarella', 'unidad_medida': 'KG', 'costo_por_unidad': 8.00, 'stock_minimo': 8},
            {'nombre': 'Pepperoni', 'unidad_medida': 'KG', 'costo_por_unidad': 12.00, 'stock_minimo': 3},
            {'nombre': 'Carne Molida', 'unidad_medida': 'KG', 'costo_por_unidad': 7.50, 'stock_minimo': 10},
            {'nombre': 'Pan de Hamburguesa', 'unidad_medida': 'UN', 'costo_por_unidad': 0.50, 'stock_minimo': 20},
            {'nombre': 'Lechuga', 'unidad_medida': 'UN', 'costo_por_unidad': 0.80, 'stock_minimo': 10},
            {'nombre': 'Tomate', 'unidad_medida': 'KG', 'costo_por_unidad': 1.20, 'stock_minimo': 5},
        ]
        for data in ingredientes_data:
            Ingrediente.objects.create(cantidad_stock=random.uniform(20, 100), **data)
        
        self.ingredientes = list(Ingrediente.objects.all())

        # Platos con recetas
        pizza = Plato.objects.create(nombre='Pizza de Pepperoni', descripcion='Clásica y deliciosa', precio=12.50)
        RecetaIngrediente.objects.create(plato=pizza, ingrediente=Ingrediente.objects.get(nombre='Harina de Trigo'), cantidad=0.25)
        RecetaIngrediente.objects.create(plato=pizza, ingrediente=Ingrediente.objects.get(nombre='Salsa de Tomate'), cantidad=0.1)
        RecetaIngrediente.objects.create(plato=pizza, ingrediente=Ingrediente.objects.get(nombre='Queso Mozzarella'), cantidad=0.15)
        RecetaIngrediente.objects.create(plato=pizza, ingrediente=Ingrediente.objects.get(nombre='Pepperoni'), cantidad=0.1)

        hamburguesa = Plato.objects.create(nombre='Hamburguesa Clásica', descripcion='Carne jugosa con vegetales frescos', precio=8.00)
        RecetaIngrediente.objects.create(plato=hamburguesa, ingrediente=Ingrediente.objects.get(nombre='Carne Molida'), cantidad=0.2)
        RecetaIngrediente.objects.create(plato=hamburguesa, ingrediente=Ingrediente.objects.get(nombre='Pan de Hamburguesa'), cantidad=1)
        RecetaIngrediente.objects.create(plato=hamburguesa, ingrediente=Ingrediente.objects.get(nombre='Lechuga'), cantidad=0.05)
        RecetaIngrediente.objects.create(plato=hamburguesa, ingrediente=Ingrediente.objects.get(nombre='Tomate'), cantidad=0.1)
        
        self.platos = list(Plato.objects.all())

    def crear_mesas(self):
        self.stdout.write("Creando mesas...")
        for i in range(NUM_MESAS):
            Mesa.objects.create(
                numero_mesa=i + 1,
                capacidad=random.choice([2, 4, 6]),
                mesonero_asignado=random.choice(self.mesoneros)
            )
        self.mesas = list(Mesa.objects.all())

    def crear_pedidos_y_flujo(self):
        self.stdout.write(f"Creando {NUM_PEDIDOS} pedidos con estados aleatorios...")
        # Ponderación de estados para que sea más realista
        estados_posibles = ['ENTREGADO'] * 15 + ['PAGADO'] * 75 + ['EN_COCINA'] * 5 + ['LISTO_PARA_ENTREGA'] * 3 + ['CANCELADO'] * 2

        for i in range(NUM_PEDIDOS):
            mesa = random.choice(self.mesas)
            estado = random.choice(estados_posibles)
            
            # Fechas aleatorias en el último mes
            now = timezone.now()
            fecha_creacion = now - timedelta(days=random.randint(0, 30), hours=random.randint(1, 23))

            pedido = Pedido.objects.create(
                mesa=mesa,
                cliente=random.choice(self.clientes),
                mesonero=mesa.mesonero_asignado,
                estado=estado,
                notas_alergias=self.faker.sentence() if random.random() < 0.1 else ""
            )
            # Forzar la fecha de creación
            Pedido.objects.filter(pk=pedido.pk).update(fecha_creacion=fecha_creacion, fecha_actualizacion=fecha_creacion + timedelta(minutes=random.randint(15, 60)))
            
            # Añadir items al pedido
            num_items = random.randint(1, 4)
            for _ in range(num_items):
                plato = random.choice(self.platos)
                PedidoItem.objects.create(
                    pedido=pedido,
                    plato=plato,
                    cantidad=random.randint(1, 3),
                    notas=self.faker.sentence() if random.random() < 0.2 else ""
                )
            
            # Si el pedido está Pagado, crear un Pago
            if estado == 'PAGADO':
                pago_obj = Pago.objects.create(
                    pedido=pedido,
                    monto=pedido.total,
                    metodo_pago=random.choice(['EFECTIVO', 'TARJETA_CREDITO'])
                )
                # Forzar fecha de pago
                Pago.objects.filter(pk=pago_obj.pk).update(fecha_pago=pedido.fecha_actualizacion + timedelta(minutes=random.randint(5, 15)))

            # Si el pedido fue completado, hay una probabilidad de que dejen una encuesta
            if estado in ['ENTREGADO', 'PAGADO'] and random.random() < 0.6:
                EncuestaSatisfaccion.objects.create(
                    pedido=pedido,
                    calificacion_comida=random.randint(3, 5),
                    calificacion_servicio=random.randint(2, 5),
                    comentarios=self.faker.paragraph() if random.random() < 0.5 else ""
                )