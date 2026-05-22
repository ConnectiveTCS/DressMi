import uuid
from django.db import models
from apps.core.models import TimeStampedModel


class GeneratedPreview(TimeStampedModel):
    """An AI-generated outfit preview image."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETE = 'complete', 'Complete'
        FAILED = 'failed', 'Failed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='generated_previews',
        db_index=True,
    )
    outfit = models.ForeignKey(
        'outfits.OutfitSelection',
        on_delete=models.SET_NULL,
        null=True,
        related_name='previews',
    )
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    preview_key = models.CharField(max_length=500, blank=True)  # MinIO object key
    preview_url = models.URLField(max_length=1000, blank=True)  # Presigned URL cache
    is_saved = models.BooleanField(default=False, db_index=True)

    # BR7: Label must be shown in UI — store the disclaimer text reference
    AI_DISCLAIMER = "AI Preview — not a guaranteed real-world representation."

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Preview({self.user.email}, {self.status}, {self.id})"
