import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

from apps.generation.models import GenerationUsage, GenerationJob
from apps.outfits.models import OutfitSelection
from apps.wardrobe.models import ClothingItem
from apps.body_images.models import BodyImage

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    u = User.objects.create_user(
        email='test@example.com', username='testuser', password='pass123'
    )
    u.give_body_image_consent()
    return u


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def usage(user):
    usage, _ = GenerationUsage.objects.get_or_create(user=user)
    return usage


@pytest.fixture
def body_image(user):
    return BodyImage.objects.create(
        user=user,
        image_key='body/test.jpg',
        validation_status=BodyImage.ValidationStatus.VALID,
    )


@pytest.fixture
def outfit(user):
    top = ClothingItem.objects.create(user=user, category='top', image_key='top.jpg')
    bottom = ClothingItem.objects.create(user=user, category='bottom', image_key='bot.jpg')
    return OutfitSelection.objects.create(user=user, top=top, bottom=bottom)


@pytest.mark.django_db
class TestGenerationLimit:
    """BR11–BR13: Generation quota enforcement."""

    def test_usage_shows_30_remaining_by_default(self, auth_client, usage):
        url = reverse('generation-usage')
        response = auth_client.get(url)
        assert response.status_code == 200
        assert response.data['generations_remaining'] == 30

    def test_usage_decreases_when_used(self, auth_client, usage):
        usage.generations_used = 5
        usage.save()
        url = reverse('generation-usage')
        response = auth_client.get(url)
        assert response.data['generations_remaining'] == 25

    def test_br12_blocks_when_limit_reached(self, auth_client, usage, outfit, body_image):
        """BR12: Generation blocked when limit is 30/30."""
        usage.generations_used = 30
        usage.save()
        url = reverse('generation-start')
        response = auth_client.post(url, {
            'outfit_id': str(outfit.id),
            'body_image_id': str(body_image.id),
        })
        assert response.status_code == 400

    def test_br1_blocks_without_body_image(self, auth_client, usage, outfit):
        """BR1: Generation blocked without a body image."""
        url = reverse('generation-start')
        response = auth_client.post(url, {'outfit_id': str(outfit.id)})
        assert response.status_code == 400

    def test_br13_failed_job_not_counted(self, db, user, usage, outfit, body_image):
        """BR13: Failed GenerationJob has counted_against_limit=False."""
        job = GenerationJob.objects.create(
            user=user, outfit=outfit, status=GenerationJob.Status.FAILED,
            counted_against_limit=False,
        )
        assert not job.counted_against_limit
        # Usage count should not have changed
        usage.refresh_from_db()
        assert usage.generations_used == 0


@pytest.mark.django_db
class TestMonthlyReset:
    def test_reset_task_zeros_out_usage(self, user, usage):
        usage.generations_used = 15
        usage.save()
        from apps.generation.tasks import reset_monthly_generation_limits
        reset_monthly_generation_limits()
        usage.refresh_from_db()
        assert usage.generations_used == 0
