import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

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
def other_user(db):
    return User.objects.create_user(
        email='other@example.com', username='otheruser', password='pass123'
    )


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestBodyImageOwnership:
    """NFR2: User can only access their own body images."""

    def test_list_returns_only_own_images(self, auth_client, user, other_user):
        BodyImage.objects.create(
            user=user, image_key='user/img1.jpg',
            validation_status=BodyImage.ValidationStatus.VALID,
        )
        BodyImage.objects.create(
            user=other_user, image_key='other/img1.jpg',
            validation_status=BodyImage.ValidationStatus.VALID,
        )
        url = reverse('body-image-list')
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data) == 1

    def test_cannot_access_other_users_image(self, auth_client, other_user):
        img = BodyImage.objects.create(
            user=other_user, image_key='other/img1.jpg',
            validation_status=BodyImage.ValidationStatus.VALID,
        )
        url = reverse('body-image-detail', kwargs={'pk': img.id})
        response = auth_client.get(url)
        assert response.status_code == 404


@pytest.mark.django_db
class TestBodyImageConsent:
    """NFR12: Must have consent before uploading."""

    def test_upload_requires_consent(self, api_client, db):
        u = User.objects.create_user(
            email='noconsent@example.com', username='noconsent', password='pass123'
        )
        api_client.force_authenticate(user=u)
        url = reverse('body-image-list')
        import io
        from PIL import Image
        img = io.BytesIO()
        Image.new('RGB', (400, 600), color=(100, 100, 100)).save(img, format='JPEG')
        img.seek(0)
        response = api_client.post(url, {'image': img}, format='multipart')
        assert response.status_code == 400
