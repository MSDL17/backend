from django.urls import path
from .views import DashboardKPIView, SalesByDayView

urlpatterns = [
    path('dashboard-kpi/', DashboardKPIView.as_view(), name='dashboard-kpi'),
    path('sales-by-day/', SalesByDayView.as_view(), name='sales-by-day'),
]