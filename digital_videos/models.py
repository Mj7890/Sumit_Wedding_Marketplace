from django.db import models
from django.contrib.auth.models import User


class VideoTemplate(models.Model):
    """Stores master video invitation templates."""
    video_id       = models.IntegerField(unique=True, verbose_name="Video Template ID")
    title          = models.CharField(max_length=250)
    category       = models.CharField(max_length=100)
    description    = models.TextField(blank=True)
    thumbnail_url  = models.URLField(max_length=500, blank=True)
    preview_url    = models.URLField(max_length=500, blank=True)
    price          = models.DecimalField(max_digits=8, decimal_places=2, default=399.00)
    has_caricature = models.BooleanField(default=False)
    raw_json       = models.JSONField(default=dict, blank=True)
    is_active      = models.BooleanField(default=True)
    is_featured    = models.BooleanField(default=False)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_featured', '-id']
        verbose_name = 'Video Template'
        verbose_name_plural = 'Video Templates'

    def __str__(self):
        return f"{self.title} (ID: {self.video_id})"

    @property
    def clips_count(self):
        clips = self.raw_json.get('clips', []) if isinstance(self.raw_json, dict) else []
        return len(clips)

    @property
    def total_duration(self):
        clips = self.raw_json.get('clips', []) if isinstance(self.raw_json, dict) else []
        return sum(c.get('clipDuration', 0) for c in clips)


class VideoProject(models.Model):
    """User-customized video invitation project / draft."""
    STATUS_CHOICES = [
        ('draft',      'Draft (Editing)'),
        ('processing', 'Rendering Video...'),
        ('completed',  'Render Completed'),
        ('failed',     'Render Failed'),
    ]

    user               = models.ForeignKey(User, on_delete=models.CASCADE, related_name='video_projects', null=True, blank=True)
    template           = models.ForeignKey(VideoTemplate, on_delete=models.CASCADE, related_name='projects')
    title              = models.CharField(max_length=250, default="My Wedding Video Invitation")
    bride_name         = models.CharField(max_length=150, blank=True)
    groom_name         = models.CharField(max_length=150, blank=True)
    wedding_date       = models.CharField(max_length=100, blank=True)
    venue              = models.CharField(max_length=250, blank=True)
    custom_clips_data  = models.JSONField(default=list, blank=True)
    bride_face_url     = models.URLField(max_length=500, blank=True)
    groom_face_url     = models.URLField(max_length=500, blank=True)
    status             = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    render_stage       = models.CharField(max_length=50, default='draft', blank=True)
    render_progress    = models.IntegerField(default=0)
    is_watermarked     = models.BooleanField(default=True)
    rendered_video_url = models.URLField(max_length=500, blank=True)
    created_at         = models.DateTimeField(auto_now_add=True)
    updated_at         = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Video Project #{self.pk} - {self.template.title}"


class GuestRSVP(models.Model):
    """
    RSVP response submitted by a guest for a couple's wedding itinerary.
    Can be associated with a specific VideoProject or standalone.
    """
    ATTENDANCE_CHOICES = [
        ('attending', 'Joyfully Accepts'),
        ('declined', 'Regretfully Declines'),
        ('tentative', 'Tentative / Unsure'),
    ]

    project            = models.ForeignKey(VideoProject, on_delete=models.CASCADE, null=True, blank=True, related_name='rsvps')
    guest_name         = models.CharField(max_length=150)
    phone              = models.CharField(max_length=30, blank=True)
    email              = models.EmailField(blank=True)
    attendance_status  = models.CharField(max_length=20, choices=ATTENDANCE_CHOICES, default='attending')
    party_size         = models.PositiveIntegerField(default=1)
    events_attending   = models.JSONField(default=list, blank=True)
    dietary_preference = models.CharField(max_length=50, blank=True)
    wishes_message     = models.TextField(blank=True)
    created_at         = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Guest RSVP'
        verbose_name_plural = 'Guest RSVPs'

    def __str__(self):
        return f"RSVP: {self.guest_name} ({self.get_attendance_status_display()}, {self.party_size} guests)"
