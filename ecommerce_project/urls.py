from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
import invoices.views
import orders.views

urlpatterns = [
    # Explicit Admin Invoices Route as requested: /admin/invoices
    path('admin/invoices/', invoices.views.admin_invoices_view, name='admin_invoices_direct'),

    # Admin Returns Route
    path('portal-admin/returns/', orders.views.admin_returns_view, name='admin_returns_direct'),

    # Django Admin site
    path('admin/', admin.site.urls),

    # App URLs
    path('accounts/', include('accounts.urls')),
    path('', include('store.urls')),
    path('orders/', include('orders.urls')),
    path('', include('invoices.urls')),
    path('', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
