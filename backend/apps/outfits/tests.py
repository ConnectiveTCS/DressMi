import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.body_images.models import BodyImage
from apps.wardrobe.models import ClothingItem
from apps.outfits.models import OutfitSelection

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email='test@example.com', username='testuser', password='pass123'
    )


@pytest.fixture
def top(user):
    return ClothingItem.objects.create(user=user, category='top', image_key='top.jpg')


@pytest.fixture
def bottom(user):
    return ClothingItem.objects.create(user=user, category='bottom', image_key='bot.jpg')


@pytest.fixture
def dress(user):
    return ClothingItem.objects.create(user=user, category='dress', image_key='dress.jpg')


@pytest.mark.django_db
class TestOutfitCombinationRules:
    """OCR1–OCR4 enforcement tests."""

    def test_ocr1_top_and_bottom_valid(self, user, top, bottom):
        """OCR1: top + bottom is valid."""
        outfit = OutfitSelection(user=user, top=top, bottom=bottom)
        outfit.full_clean()  # Should not raise

    def test_ocr2_dress_alone_valid(self, user, dress):
        """OCR2: dress alone is valid."""
        outfit = OutfitSelection(user=user, dress=dress)
        outfit.full_clean()  # Should not raise

    def test_ocr3_dress_with_top_invalid(self, user, top, dress):
        """OCR3: dress + top is invalid."""
        outfit = OutfitSelection(user=user, dress=dress, top=top)
        with pytest.raises(ValidationError):
            outfit.full_clean()

    def test_ocr3_dress_with_bottom_invalid(self, user, bottom, dress):
        """OCR3: dress + bottom is invalid."""
        outfit = OutfitSelection(user=user, dress=dress, bottom=bottom)
        with pytest.raises(ValidationError):
            outfit.full_clean()

    def test_ocr3_dress_with_top_and_bottom_invalid(self, user, top, bottom, dress):
        """OCR3: dress + top + bottom is invalid."""
        outfit = OutfitSelection(user=user, dress=dress, top=top, bottom=bottom)
        with pytest.raises(ValidationError):
            outfit.full_clean()

    def test_ocr4_top_only_invalid(self, user, top):
        """OCR4: top alone (no dress, no bottom) is invalid."""
        outfit = OutfitSelection(user=user, top=top)
        with pytest.raises(ValidationError):
            outfit.full_clean()

    def test_ocr4_bottom_only_invalid(self, user, bottom):
        """OCR4: bottom alone is invalid."""
        outfit = OutfitSelection(user=user, bottom=bottom)
        with pytest.raises(ValidationError):
            outfit.full_clean()

    def test_ocr4_empty_outfit_invalid(self, user):
        """OCR4: empty outfit is invalid."""
        outfit = OutfitSelection(user=user)
        with pytest.raises(ValidationError):
            outfit.full_clean()
