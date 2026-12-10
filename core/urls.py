from django.urls import path
from core import views

app_name = 'core'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('blogs/', views.blog_list_view, name='blog_list'),
    path('blogs/<slug:slug>/', views.blog_detail_view, name='blog_detail'),

    # Admin Panel routes
    path('portal-admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('portal-admin/settings/', views.admin_website_settings_view, name='admin_settings'),
]
