import secrets
import string
from datetime import timedelta
from django.db import models
from django.utils import timezone


class EmailOTP(models.Model):
    """Stores OTP codes for email verification during registration."""
    email = models.EmailField(unique=True)
    otp = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=10)
        super().save(*args, **kwargs)

    def is_expired(self):
        return timezone.now() > self.expires_at

    @classmethod
    def generate_otp(cls, email):
        otp_code = ''.join(secrets.choice(string.digits) for _ in range(6))
        cls.objects.update_or_create(
            email=email,
            defaults={
                'otp': otp_code,
                'is_verified': False,
                'expires_at': timezone.now() + timedelta(minutes=10),
            }
        )
        return otp_code

    def __str__(self):
        return f'{self.email} — {self.otp} ({"verified" if self.is_verified else "pending"})'
