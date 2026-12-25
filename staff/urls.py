from django.urls import path
from . import views

urlpatterns = [
    path('staff-dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('sales-overtime/', views.sales_overtime, name='sales_overtime'),
    path('sales/', views.sales, name='sales'),
    path('update-cart/', views.update_cart, name='update_cart'),
    path('inventory/', views.inventory, name='inventory'),
    path('add-product/', views.add_product, name='add_product'),
    path('stock-in/', views.stock_in, name='stock_in'),
    path('stock-out/', views.stock_out, name='stock_out'),
    path('adjustment/', views.adjustment, name='adjustment'),
]