import uuid
from django.contrib.postgres.fields import ArrayField
from django.db import models
from apps.core.models import TimeStampedModel


class ClothingCategory(models.TextChoices):
    TOP = 'top', 'Top'
    BOTTOM = 'bottom', 'Bottom'
    DRESS = 'dress', 'Dress'


class ClothingColour(models.TextChoices):
    BLACK = 'black', 'Black'
    WHITE = 'white', 'White'
    BLUE = 'blue', 'Blue'
    RED = 'red', 'Red'
    BEIGE = 'beige', 'Beige'
    GREEN = 'green', 'Green'
    GREY = 'grey', 'Grey'
    PINK = 'pink', 'Pink'
    YELLOW = 'yellow', 'Yellow'
    ORANGE = 'orange', 'Orange'
    PURPLE = 'purple', 'Purple'
    BROWN = 'brown', 'Brown'
    NAVY = 'navy', 'Navy'
    MULTICOLOUR = 'multicolour', 'Multicolour'


class ClothingOccasion(models.TextChoices):
    CASUAL = 'casual', 'Casual'
    WORK = 'work', 'Work'
    FORMAL = 'formal', 'Formal'
    PARTY = 'party', 'Party'
    GYM = 'gym', 'Gym'
    TRAVEL = 'travel', 'Travel'


class ClothingSeason(models.TextChoices):
    SUMMER = 'summer', 'Summer'
    WINTER = 'winter', 'Winter'
    SPRING = 'spring', 'Spring'
    AUTUMN = 'autumn', 'Autumn'
    ALL_SEASON = 'all-season', 'All Season'


class ClothingItem(TimeStampedModel):
    """A clothing item in a user's digital wardrobe."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='clothing_items',
        db_index=True,
    )
    # MR1: category is required
    category = models.CharField(
        max_length=10,
        choices=ClothingCategory.choices,
        db_index=True,
    )
    # MR2: colour should be provided (MR7: predefined only)
    colour = models.CharField(
        max_length=15,
        choices=ClothingColour.choices,
        blank=True,
    )
    # MR3, MR5: occasions — multiple selections via ArrayField
    occasions = ArrayField(
        models.CharField(max_length=10, choices=ClothingOccasion.choices),
        default=list,
        blank=True,
    )
    # MR4, MR5: seasons — multiple selections via ArrayField
    seasons = ArrayField(
        models.CharField(max_length=15, choices=ClothingSeason.choices),
        default=list,
        blank=True,
    )
    image_key = models.CharField(max_length=500)  # MinIO object key
    image_url = models.URLField(max_length=1000, blank=True)  # Cached presigned URL
    thumbnail_key = models.CharField(max_length=500, blank=True)
    is_validated = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"ClothingItem({self.user.email}, {self.category}, {self.id})"
