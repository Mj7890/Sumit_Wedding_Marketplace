from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class WeddingCard(models.Model):
    PALETTE_CHOICES = [
        ('floral',    'Blush Floral'),
        ('botanical', 'Forest Botanical'),
        ('gold',      'Midnight Gold'),
        ('minimal',   'Soft Minimal'),
        ('classic',   'Classic Purple'),
        ('rustic',    'Earthy Rustic'),
    ]

    name        = models.CharField(max_length=200)
    slug        = models.SlugField(unique=True)
    category    = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='cards')
    description = models.TextField(blank=True)
    palette     = models.CharField(max_length=20, choices=PALETTE_CHOICES, default='floral')
    ornament    = models.CharField(max_length=10, default='❦')
    price       = models.DecimalField(max_digits=8, decimal_places=2)
    image       = models.ImageField(upload_to='card_images/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('card_detail', kwargs={'slug': self.slug})

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return 0


class Review(models.Model):
    card       = models.ForeignKey(WeddingCard, on_delete=models.CASCADE, related_name='reviews')
    user       = models.ForeignKey(User, on_delete=models.CASCADE)
    rating     = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('card', 'user')

    def __str__(self):
        return f'{self.user.username} – {self.card.name} ({self.rating}★)'


class Customization(models.Model):
    FONT_CHOICES = [
        ('cormorant', 'Cormorant Garamond'),
        ('jost',      'Jost'),
        ('georgia',   'Georgia'),
    ]
    STYLE_CHOICES = [
        ('portrait',  'Portrait'),
        ('landscape', 'Landscape'),
        ('square',    'Square'),
    ]

    user         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='customizations')
    card         = models.ForeignKey(WeddingCard, on_delete=models.CASCADE, related_name='customizations')
    bride_name   = models.CharField(max_length=100)
    groom_name   = models.CharField(max_length=100)
    wedding_date = models.CharField(max_length=100)
    venue        = models.CharField(max_length=200, blank=True)
    font_choice  = models.CharField(max_length=20, choices=FONT_CHOICES, default='cormorant')
    card_style   = models.CharField(max_length=20, choices=STYLE_CHOICES, default='portrait')
    palette      = models.CharField(max_length=20, default='floral')
    ornament     = models.CharField(max_length=10, default='❦')
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.bride_name} & {self.groom_name} – {self.card.name}'
