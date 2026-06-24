# users/models.py
import random
import string
from datetime import timedelta
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class CustomUser(AbstractUser):
    phone_number = models.CharField(max_length=15, unique=True, null=True, blank=True)

    def __str__(self):
        return self.username


class PasswordResetOTP(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='password_otps'
    )
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=10)

    @classmethod
    def generate_otp(cls, user):
        characters = string.ascii_uppercase + string.digits
        otp_code = ''.join(random.choice(characters) for _ in range(6))
        
        cls.objects.filter(user=user, is_verified=False).delete()
        return cls.objects.create(user=user, otp=otp_code)

    def __str__(self):
        return f"OTP for {self.user.username}: {self.otp}"