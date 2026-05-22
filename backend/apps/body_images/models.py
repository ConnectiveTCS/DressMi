import uuid
from django.db import models
from apps.core.models import TimeStampedModel


class BodyImage(TimeStampedModel):
    """A full-body image uploaded by a user for AI try-on."""

    class ValidationStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        VALID = 'valid', 'Valid'
        INVALID = 'invalid', 'Invalid'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='body_images',
        db_index=True,
    )
    image_key = models.CharField(max_length=500)  # MinIO object key
    image_url = models.URLField(max_length=1000, blank=True)  # Cached presigned URL
    label = models.CharField(max_length=100, blank=True)  # Optional user label
    validation_status = models.CharField(
        max_length=10,
        choices=ValidationStatus.choices,
        default=ValidationStatus.PENDING,
        db_index=True,
    )
    validation_message = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"BodyImage({self.user.email}, {self.id})"
