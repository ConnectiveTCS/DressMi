import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from apps.core.models import TimeStampedModel


class GenerationUsage(TimeStampedModel):
    """Tracks monthly AI generation usage per user (BR11–BR13)."""

    user = models.OneToOneField(
        'users.User',
        on_delete=models.CASCADE,
        related_name='generation_usage',
    )
    generations_used = models.PositiveIntegerField(default=0)
    monthly_limit = models.PositiveIntegerField(
        default=settings.MONTHLY_GENERATION_LIMIT
    )
    reset_date = models.DateField()

    def save(self, *args, **kwargs):
        if not self.reset_date:
            self.reset_date = self._next_reset_date()
        super().save(*args, **kwargs)

    @staticmethod
    def _next_reset_date():
        today = timezone.now().date()
        return (today.replace(day=1) + relativedelta(months=1))

    @property
    def generations_remaining(self) -> int:
        return max(0, self.monthly_limit - self.generations_used)

    @property
    def is_limit_reached(self) -> bool:
        return self.generations_used >= self.monthly_limit

    def __str__(self):
        return f"Usage({self.user.email}, {self.generations_used}/{self.monthly_limit})"


class GenerationJob(TimeStampedModel):
    """Tracks a single background AI try-on generation job."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETE = 'complete', 'Complete'
        FAILED = 'failed', 'Failed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='generation_jobs',
        db_index=True,
    )
    outfit = models.ForeignKey(
        'outfits.OutfitSelection',
        on_delete=models.SET_NULL,
        null=True,
        related_name='generation_jobs',
    )
    preview = models.OneToOneField(
        'tryon.GeneratedPreview',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generation_job',
    )
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    fashn_prediction_id = models.CharField(max_length=200, blank=True)
    failure_reason = models.TextField(blank=True)
    # BR13: only True after confirmed successful generation
    counted_against_limit = models.BooleanField(default=False)
    # Finance tracking (section 14.4)
    cost_estimate = models.DecimalField(
        max_digits=8, decimal_places=4, null=True, blank=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"GenerationJob({self.user.email}, {self.status}, {self.id})"
