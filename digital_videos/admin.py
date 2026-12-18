from django.contrib import admin
from .models import VideoTemplate, VideoProject, GuestRSVP


@admin.register(VideoTemplate)
class VideoTemplateAdmin(admin.ModelAdmin):
    list_display = ['video_id', 'title', 'category', 'price', 'has_caricature', 'is_featured', 'is_active', 'created_at']
    list_filter = ['category', 'has_caricature', 'is_featured', 'is_active']
    list_editable = ['is_featured', 'is_active', 'price']
    search_fields = ['title', 'category', 'description']


@admin.register(VideoProject)
class VideoProjectAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'template', 'user', 'status', 'is_watermarked', 'created_at']
    list_filter = ['status', 'is_watermarked']
    search_fields = ['title', 'bride_name', 'groom_name']


@admin.register(GuestRSVP)
class GuestRSVPAdmin(admin.ModelAdmin):
    list_display = ['id', 'guest_name', 'attendance_status', 'party_size', 'phone', 'email', 'created_at']
    list_filter = ['attendance_status', 'created_at']
    search_fields = ['guest_name', 'phone', 'email', 'wishes_message']
    readonly_fields = ['created_at']
