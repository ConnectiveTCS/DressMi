import uuid
from django.conf import settings
from rest_framework import serializers

from .models import BodyImage


class BodyImageSerializer(serializers.ModelSerializer):
    presigned_url = serializers.SerializerMethodField()

    class Meta:
        model = BodyImage
        fields = [
            'id', 'label', 'validation_status', 'validation_message',
            'presigned_url', 'created_at',
        ]
        read_only_fields = [
            'id', 'validation_status', 'validation_message', 'presigned_url', 'created_at',
        ]

    def get_presigned_url(self, obj):
        return obj.image_url or None


class BodyImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField()
    label = serializers.CharField(max_length=100, required=False, allow_blank=True)

    def validate_image(self, value):
        allowed_types = getattr(settings, 'ALLOWED_IMAGE_MIME_TYPES', [
            'image/jpeg', 'image/png', 'image/webp'
        ])
        if value.content_type not in allowed_types:
            raise serializers.ValidationError('Unsupported image type.')
        max_mb = getattr(settings, 'MAX_BODY_IMAGE_SIZE_MB', 10)
        if value.size > max_mb * 1024 * 1024:
            raise serializers.ValidationError(f'Image must be under {max_mb}MB.')
        return value
