import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

from apps.tryon.models import GeneratedPreview
from apps.outfits.models import OutfitSelection
from apps.wardrobe.models import ClothingItem

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email='test@example.com', username='testuser', password='pass123'
    )


@pytest.fixture
def other_user(db):
    return User.objects.create_user(
        email='other@example.com', username='otheruser', password='pass123'
    )


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestPreviewOwnership:
    """NFR2: Users can only access their own previews."""

    def test_list_returns_only_own_previews(self, auth_client, user, other_user):
        GeneratedPreview.objects.create(user=user, status='complete')
        GeneratedPreview.objects.create(user=other_user, status='complete')
        url = reverse('preview-list')
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data) == 1

    def test_cannot_access_other_users_preview(self, auth_client, other_user):
        preview = GeneratedPreview.objects.create(user=other_user, status='complete')
        url = reverse('preview-detail', kwargs={'pk': preview.id})
        response = auth_client.get(url)
        assert response.status_code == 404


@pytest.mark.django_db
class TestAIDisclaimer:
    """BR7: AI disclaimer always present in response."""

    def test_preview_includes_disclaimer(self, auth_client, user):
        GeneratedPreview.objects.create(user=user, status='complete')
        url = reverse('preview-list')
        response = auth_client.get(url)
        assert response.status_code == 200
        for item in response.data:
            assert 'ai_disclaimer' in item
            assert 'AI Preview' in item['ai_disclaimer']
