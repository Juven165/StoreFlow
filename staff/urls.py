from django.urls import path
from . import views

urlpatterns = [
    path('staff-dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('sales-overtime/', views.sales_overtime, name='sales_overtime'),
    path('sales/', views.sales, name='sales'),
    path('update-cart/', views.update_cart, name='update_cart'),
]