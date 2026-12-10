from django.urls import path
from orders import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout_view, name='checkout'),
    path('order-success/<str:order_number>/', views.order_success_view, name='order_success'),
    path('order/<str:order_number>/', views.order_detail_view, name='order_detail'),
    path('track/<str:order_number>/', views.order_tracking_view, name='order_tracking'),
    path('order/<str:order_number>/return/', views.order_return_view, name='order_return'),
    path('portal-admin/returns/', views.admin_returns_view, name='admin_returns'),
]
