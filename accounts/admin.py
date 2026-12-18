from django.contrib import admin
from .models import EmailOTP


@admin.register(EmailOTP)
class EmailOTPAdmin(admin.ModelAdmin):
    list_display = ['email', 'otp', 'is_verified', 'created_at', 'expires_at']
    list_filter = ['is_verified']
    search_fields = ['email']
    readonly_fields = ['created_at']
