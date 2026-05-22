from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'username', 'password', 'password_confirm']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    generations_remaining = serializers.SerializerMethodField()
    has_body_image_consent = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'body_image_consent_at',
            'has_body_image_consent', 'generations_remaining',
        ]
        read_only_fields = ['id', 'email', 'body_image_consent_at']

    def get_generations_remaining(self, obj):
        try:
            return obj.generation_usage.generations_remaining
        except Exception:
            return 30  # default before GenerationUsage is created

    def get_has_body_image_consent(self, obj):
        return obj.has_body_image_consent()
