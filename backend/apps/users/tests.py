import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(
        email='test@example.com', username='testuser', password='testpass123'
    )


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
class TestRegisterView:
    def test_register_success(self, api_client):
        url = reverse('auth-register')
        data = {
            'email': 'new@example.com',
            'username': 'newuser',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
        }
        response = api_client.post(url, data)
        assert response.status_code == 201

    def test_register_password_mismatch(self, api_client):
        url = reverse('auth-register')
        data = {
            'email': 'new@example.com',
            'username': 'newuser',
            'password': 'securepass123',
            'password_confirm': 'different',
        }
        response = api_client.post(url, data)
        assert response.status_code == 400

    def test_register_duplicate_email(self, api_client, user):
        url = reverse('auth-register')
        data = {
            'email': 'test@example.com',
            'username': 'other',
            'password': 'securepass123',
            'password_confirm': 'securepass123',
        }
        response = api_client.post(url, data)
        assert response.status_code == 400


@pytest.mark.django_db
class TestMeView:
    def test_me_requires_auth(self, api_client):
        url = reverse('auth-me')
        response = api_client.get(url)
        assert response.status_code == 401

    def test_me_returns_user_data(self, auth_client, user):
        url = reverse('auth-me')
        response = auth_client.get(url)
        assert response.status_code == 200
        assert response.data['email'] == user.email

    def test_me_shows_generations_remaining(self, auth_client, user):
        from apps.generation.models import GenerationUsage
        GenerationUsage.objects.create(user=user, generations_used=5)
        url = reverse('auth-me')
        response = auth_client.get(url)
        assert response.data['generations_remaining'] == 25


@pytest.mark.django_db
class TestBodyImageConsent:
    def test_consent_records_timestamp(self, auth_client, user):
        url = reverse('auth-consent-body-image')
        response = auth_client.post(url)
        assert response.status_code == 200
        user.refresh_from_db()
        assert user.body_image_consent_at is not None
