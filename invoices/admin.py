from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from invoices.models import Invoice


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'order', 'customer_name', 'total_amount', 'payment_status', 'created_at', 'invoice_actions')
    list_filter = ('payment_status', 'payment_method', 'created_at')
    search_fields = ('invoice_number', 'customer_name', 'customer_email', 'order__order_number')

    def invoice_actions(self, obj):
        pdf_url = reverse('invoices:download_pdf', kwargs={'invoice_number': obj.invoice_number})
        print_url = reverse('invoices:print_invoice', kwargs={'invoice_number': obj.invoice_number})
        return format_html(
            '<a class="button" href="{}" target="_blank" style="padding:4px 8px; background:#0d6efd; color:#fff; border-radius:4px; text-decoration:none; margin-right:5px;">PDF</a>'
            '<a class="button" href="{}" target="_blank" style="padding:4px 8px; background:#198754; color:#fff; border-radius:4px; text-decoration:none;">Print</a>',
            pdf_url, print_url
        )
    invoice_actions.short_description = 'Actions'
