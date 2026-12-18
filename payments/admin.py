from django.contrib import admin
from .models import PaymentTransaction


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'purpose', 'amount', 'currency', 'gateway', 'status', 'created_at']
    list_filter = ['purpose', 'gateway', 'status', 'created_at']
    search_fields = ['user__username', 'gateway_order_id', 'gateway_payment_id']
    readonly_fields = ['created_at', 'updated_at']
