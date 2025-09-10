from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Count
from apps.pedidos.models import Pedido
from apps.mesas.models import Mesa
from apps.usuarios.models import Usuario
from apps.inventario.models import Ingrediente, models
from django.db.models.functions import TruncDate

class DashboardKPIView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        today = timezone.now().date()
        start_of_month = today.replace(day=1)

        # Ventas
        ventas_dia = Pedido.objects.filter(estado='PAGADO', fecha_actualizacion__date=today).aggregate(total=Sum('total'))['total'] or 0
        ventas_mes = Pedido.objects.filter(estado='PAGADO', fecha_actualizacion__date__gte=start_of_month).aggregate(total=Sum('total'))['total'] or 0

        # Pedidos
        pedidos_dia = Pedido.objects.filter(fecha_creacion__date=today).count()
        pedidos_mes = Pedido.objects.filter(fecha_creacion__date__gte=start_of_month).count()

        # Mesas y Mesoneros
        mesas_activas = Mesa.objects.filter(estado='OCUPADA').count()
        mesoneros_activos = Usuario.objects.filter(role='MESONERO', is_active=True).count() # Simplificación

        # Alertas de Stock
        alertas_stock = Ingrediente.objects.filter(cantidad_stock__lte=models.F('stock_minimo')).count()
        
        data = {
            "ventas_dia": f"${ventas_dia:,.2f}",
            "ventas_mes": f"${ventas_mes:,.2f}",
            "pedidos_dia": pedidos_dia,
            "pedidos_mes": pedidos_mes,
            "mesas_activas": mesas_activas,
            "mesoneros_activos": mesoneros_activos,
            "alertas_stock": alertas_stock,
        }
        return Response(data)
    
    # === NUEVA VISTA PARA EL GRÁFICO ===
class SalesByDayView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, *args, **kwargs):
        # 1. Definir el rango de fechas: hoy y los 6 días anteriores.
        end_date = timezone.now()
        start_date = end_date - timedelta(days=6)
        
        # 2. Consultar la base de datos para obtener las ventas agrupadas por día.
        sales_data = (
            Pedido.objects
            .filter(
                estado='PAGADO',
                fecha_actualizacion__date__range=[start_date.date(), end_date.date()]
            )
            .annotate(date=TruncDate('fecha_actualizacion')) # Agrupar por fecha
            .values('date')
            .annotate(ventas=Sum('total')) # Sumar el total de ventas por día
            .order_by('date')
        )
        
        # 3. Formatear los datos para que el frontend (Recharts) los entienda.
        # Crear un diccionario con los últimos 7 días inicializados en 0.
        sales_by_day = { (start_date + timedelta(days=i)).strftime('%A'): 0 for i in range(7) }
        
        # Llenar el diccionario con los datos de la consulta
        for entry in sales_data:
            day_name = entry['date'].strftime('%A')
            sales_by_day[day_name] = float(entry['ventas'])
            
        # Convertir el diccionario al formato de array que necesita el gráfico
        # Ejemplo: [{'name': 'Lunes', 'ventas': 150.75}, ...]
        
        # Mapeo de nombres de días en inglés a español
        dias_es = {
            'Monday': 'Lunes', 'Tuesday': 'Martes', 'Wednesday': 'Miércoles',
            'Thursday': 'Jueves', 'Friday': 'Viernes', 'Saturday': 'Sábado', 'Sunday': 'Domingo'
        }

        chart_data = [{'name': dias_es.get(day, day), 'ventas': sales} for day, sales in sales_by_day.items()]

        return Response(chart_data)