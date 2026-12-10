from django.urls import path
from invoices import views

app_name = 'invoices'

urlpatterns = [
    # Customer Routes
    path('my-invoices/', views.my_invoices_view, name='my_invoices'),
    path('my-invoices/<str:invoice_number>/', views.customer_invoice_detail_view, name='invoice_detail'),
    path('my-invoices/<str:invoice_number>/pdf/', views.download_invoice_pdf_view, name='download_pdf'),
    path('my-invoices/<str:invoice_number>/print/', views.print_invoice_view, name='print_invoice'),

    # Admin Route
    path('admin/invoices/', views.admin_invoices_view, name='admin_invoices'),
]
