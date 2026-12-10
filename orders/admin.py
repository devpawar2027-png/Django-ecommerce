from django.contrib import admin
from orders.models import Order, OrderItem, Payment, Return


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'product_name', 'price', 'quantity', 'total_price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'full_name', 'email', 'phone', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('order_number', 'full_name', 'email', 'phone')
    inlines = [OrderItemInline]
    list_editable = ('status',)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product_name', 'price', 'quantity', 'total_price')
    search_fields = ('product_name', 'order__order_number')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'payment_method', 'amount', 'status', 'transaction_id', 'payment_date')
    list_filter = ('payment_method', 'status', 'payment_date')
    search_fields = ('transaction_id', 'order__order_number', 'upi_id')


@admin.register(Return)
class ReturnAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'user', 'refund_requested', 'refund_amount', 'status', 'created_at')
    list_filter = ('status', 'refund_requested', 'created_at')
    search_fields = ('order__order_number', 'user__username', 'reason')
    list_editable = ('status',)
