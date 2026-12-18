from django.contrib import admin
from .models import Category, WeddingCard, Review, Customization


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(WeddingCard)
class WeddingCardAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'palette', 'price', 'is_featured', 'is_active', 'created_at']
    list_filter = ['palette', 'category', 'is_featured', 'is_active']
    list_editable = ['is_featured', 'is_active', 'price']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'card', 'rating', 'created_at']
    list_filter = ['rating']


@admin.register(Customization)
class CustomizationAdmin(admin.ModelAdmin):
    list_display = ['bride_name', 'groom_name', 'card', 'user', 'font_choice', 'card_style', 'created_at']
