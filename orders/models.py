from django.db import models
from django.contrib.auth.models import User


class CartItem(models.Model):
    user           = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
    card           = models.ForeignKey('cards.WeddingCard', on_delete=models.CASCADE)
    customization  = models.ForeignKey('cards.Customization', on_delete=models.SET_NULL, null=True, blank=True)
    is_design_only = models.BooleanField(default=False)
    quantity       = models.PositiveIntegerField(default=1)
    added_at       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} – {self.card.name}'

    @property
    def subtotal(self):
        if self.is_design_only:
            return self.card.price
        return self.card.price * self.quantity


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending',    'Pending'),
        ('confirmed',  'Confirmed'),
        ('processing', 'Processing'),
        ('delivered',  'Delivered'),
        ('cancelled',  'Cancelled'),
    ]

    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total      = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Order #{self.pk} – {self.user.username}'


class OrderItem(models.Model):
    order          = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    card           = models.ForeignKey('cards.WeddingCard', on_delete=models.CASCADE)
    customization  = models.ForeignKey('cards.Customization', on_delete=models.SET_NULL, null=True, blank=True)
    is_design_only = models.BooleanField(default=False)
    quantity       = models.PositiveIntegerField(default=1)
    price          = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f'{self.card.name} (Design Only)' if self.is_design_only else f'{self.card.name} x{self.quantity}'

    @property
    def subtotal(self):
        if self.is_design_only:
            return self.price
        return self.price * self.quantity


class PrinterCardOrder(models.Model):
    """Stores filled Dhananjay Printer card form data submitted by users."""

    CARD_TYPE_CHOICES = [
        ('bride', 'लड़की का कार्ड (Bride)'),
        ('groom', 'लड़के का कार्ड (Groom)'),
    ]
    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('confirmed', 'Confirmed'),
        ('printed',   'Printed'),
        ('delivered', 'Delivered'),
    ]

    user      = models.ForeignKey(User, on_delete=models.CASCADE, related_name='printer_orders', null=True, blank=True)
    card_type = models.CharField(max_length=10, choices=CARD_TYPE_CHOICES)
    status    = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Primary person (bride/groom)
    primary_name        = models.CharField(max_length=150, verbose_name='लड़की/लड़के का नाम')
    primary_father_name = models.CharField(max_length=150, verbose_name='पिता का नाम')
    primary_dada_name   = models.CharField(max_length=150, blank=True, verbose_name='दादा का नाम')
    primary_address     = models.TextField(verbose_name='पता')

    # Secondary person (groom/bride)
    secondary_name        = models.CharField(max_length=150, verbose_name='लड़के/लड़की का नाम')
    secondary_father_name = models.CharField(max_length=150, verbose_name='पिता का नाम')
    secondary_address     = models.TextField(verbose_name='पता')

    # Engagement
    sagaai_date       = models.CharField(max_length=100, blank=True, verbose_name='सगाई की तारीख')
    sagaai_time       = models.CharField(max_length=50,  blank=True, verbose_name='सगाई का समय')
    sagaai_preetibhoj = models.CharField(max_length=100, blank=True, verbose_name='सगाई प्रीतिभोज')

    # Wedding
    shaadi_date = models.CharField(max_length=100, blank=True, verbose_name='शादी की तारीख')

    # Bride-specific
    barat_swagat      = models.CharField(max_length=100, blank=True, verbose_name='बारात स्वागत')
    shaadi_preetibhoj = models.CharField(max_length=100, blank=True, verbose_name='शादी प्रीतिभोज')
    vivah_sthal       = models.TextField(blank=True, verbose_name='विवाह स्थल')

    # Groom-specific
    ghudchadi_time       = models.CharField(max_length=100, blank=True, verbose_name='घुड़चढ़ी का समय')
    barat_prasthan       = models.CharField(max_length=100, blank=True, verbose_name='बारात प्रस्थान')
    barat_destination    = models.TextField(blank=True, verbose_name='बारात कहाँ जाएगी')
    reception_date       = models.CharField(max_length=100, blank=True, verbose_name='रिशेप्शन की तारीख')
    reception_preetibhoj = models.CharField(max_length=100, blank=True, verbose_name='रिशेप्शन प्रीतिभोज')
    reception_sthal      = models.CharField(max_length=150, blank=True, verbose_name='रिशेप्शन स्थल')

    # Common
    extra_info        = models.TextField(blank=True, verbose_name='अतिरिक्त जानकारी')
    bal_aakanksha     = models.CharField(max_length=200, blank=True, verbose_name='बाल आकांक्षा')
    phone             = models.CharField(max_length=20, blank=True, verbose_name='फोन नं.')
    darshanaabhilashi = models.CharField(max_length=150, blank=True, verbose_name='दर्शनाभिलाषी')
    vineet            = models.CharField(max_length=150, blank=True, verbose_name='विनीत')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Printer Card Order'
        verbose_name_plural = 'Printer Card Orders'

    def __str__(self):
        return f'{self.get_card_type_display()} – {self.primary_name} & {self.secondary_name}'
