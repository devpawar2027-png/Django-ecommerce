import uuid
from django.db import models
from django.utils import timezone
from orders.models import Order


class Invoice(models.Model):
    invoice_number = models.CharField(max_length=50, unique=True, editable=False, db_index=True)
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='invoice')
    customer_name = models.CharField(max_length=150)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20)
    customer_address = models.TextField()
    gst_number = models.CharField(max_length=50, blank=True, null=True, help_text="Company / Store GSTIN")
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    gst_amount = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    delivery_charge = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_status = models.CharField(max_length=50, default='COMPLETED')
    payment_method = models.CharField(max_length=50, default='COD')
    pdf_file = models.FileField(upload_to='invoices/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'invoices'
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoices'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            date_str = timezone.now().strftime('%Y%m%d')
            self.invoice_number = f"INV-{date_str}-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Invoice #{self.invoice_number} ({self.customer_name})"
