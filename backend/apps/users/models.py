from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel


class User(AbstractUser):
    """Custom user model for DressMi."""
    email = models.EmailField(unique=True)
    default_body_image = models.ForeignKey(
        'body_images.BodyImage',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+',
    )
    body_image_consent_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def give_body_image_consent(self):
        """Record the timestamp when user consents to body image storage (NFR12)."""
        self.body_image_consent_at = timezone.now()
        self.save(update_fields=['body_image_consent_at'])

    def has_body_image_consent(self) -> bool:
        return self.body_image_consent_at is not None

    def __str__(self):
        return self.email


class UserProfile(TimeStampedModel):
    """Extended profile information for a user."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"Profile({self.user.email})"
