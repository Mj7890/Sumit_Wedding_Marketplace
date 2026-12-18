from django.db import models
from django.contrib.auth.models import User


class PaymentTransaction(models.Model):
    """
    Tracks payments for physical card orders (orders.Order) and
    HD unwatermarked digital video exports (digital_videos.VideoProject).
    """
    PURPOSE_CHOICES = [
        ('card_order', 'Wedding Card Order'),
        ('video_hd_unlock', 'Digital Video HD Unlock'),
    ]
    GATEWAY_CHOICES = [
        ('razorpay', 'Razorpay'),
        ('upi', 'UPI Direct'),
        ('cod', 'Cash on Delivery'),
        ('demo', 'Instant Demo Checkout'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('initiated', 'Initiated'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payment_transactions')
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
    )
    video_project = models.ForeignKey(
        'digital_videos.VideoProject',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
    )
    purpose = models.CharField(max_length=30, choices=PURPOSE_CHOICES, default='card_order')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    gateway = models.CharField(max_length=20, choices=GATEWAY_CHOICES, default='demo')
    gateway_order_id = models.CharField(max_length=120, blank=True)
    gateway_payment_id = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Payment Transaction'
        verbose_name_plural = 'Payment Transactions'

    def __str__(self):
        return f"Payment #{self.pk} ({self.get_purpose_display()}) — {self.currency} {self.amount} [{self.status}]"
