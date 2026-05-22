import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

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


@pytest.fixture
def clothing_item(db, user):
    return ClothingItem.objects.create(
        user=user,
        category='top',
        colour='blue',
        image_key='clothing/test/top.jpg',
        is_validated=True,
    )


@pytest.mark.django_db
class TestClothingOwnership:
    """NFR2: User can only access their own clothing items."""

    def test_list_returns_only_own_items(self, auth_client, user, other_user):
        ClothingItem.objects.create(user=user, category='top', image_key='u1.jpg')
        ClothingItem.objects.create(user=other_user, category='top', image_key='u2.jpg')
        url = reverse('clothing-list')
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data) == 1

    def test_cannot_access_other_user_item(self, auth_client, other_user):
        item = ClothingItem.objects.create(
            user=other_user, category='top', image_key='other.jpg'
        )
        url = reverse('clothing-detail', kwargs={'pk': item.id})
        response = auth_client.get(url)
        assert response.status_code == 404


@pytest.mark.django_db
class TestClothingFiltering:
    def test_filter_by_category(self, auth_client, user):
        ClothingItem.objects.create(user=user, category='top', image_key='top.jpg')
        ClothingItem.objects.create(user=user, category='bottom', image_key='bot.jpg')
        url = reverse('clothing-list') + '?category=top'
        response = auth_client.get(url)
        assert response.status_code == 200
        assert all(item['category'] == 'top' for item in response.data)
