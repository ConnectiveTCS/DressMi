import uuid
from django.core.exceptions import ValidationError
from django.db import models
from apps.core.models import TimeStampedModel


class OutfitSelection(TimeStampedModel):
    """
    A valid outfit selection: either top+bottom (OCR1) or dress alone (OCR2).
    Enforces OCR1–OCR4 at the model level.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='outfit_selections',
        db_index=True,
    )
    top = models.ForeignKey(
        'wardrobe.ClothingItem',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='outfit_as_top',
        limit_choices_to={'category': 'top'},
    )
    bottom = models.ForeignKey(
        'wardrobe.ClothingItem',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='outfit_as_bottom',
        limit_choices_to={'category': 'bottom'},
    )
    dress = models.ForeignKey(
        'wardrobe.ClothingItem',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='outfit_as_dress',
        limit_choices_to={'category': 'dress'},
    )
    body_image = models.ForeignKey(
        'body_images.BodyImage',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='outfit_selections',
    )

    class Meta:
        ordering = ['-created_at']

    def clean(self):
        """Enforce outfit combination rules OCR1–OCR4."""
        has_dress = self.dress is not None
        has_top = self.top is not None
        has_bottom = self.bottom is not None

        # OCR3: dress cannot be combined with top or bottom
        if has_dress and (has_top or has_bottom):
            raise ValidationError(
                "A dress cannot be combined with a top or bottom. (OCR3)"
            )

        # OCR4: must have dress OR (top + bottom)
        if not has_dress and not (has_top and has_bottom):
            raise ValidationError(
                "You must select either one dress, or one top and one bottom. (OCR4)"
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.dress:
            return f"Outfit(dress={self.dress.id})"
        return f"Outfit(top={self.top_id}, bottom={self.bottom_id})"
